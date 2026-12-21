"""EV6 HDA II (Wind) host glue for the card: readiness probe, takeover owner, gate attach and restore.

The state machine is opendbc's ev6_startup.Ev6Startup. This module binds it to the card: CAN timestamps, the UDS transport
on bus 1, panda admission, the owner-to-CarController gate and the engagement block through CarState.accFaulted.
Every entry point is a no-op for cars that are not Wind long (is_wind_long).
"""
import signal
import time
from collections.abc import Callable, Sequence

import openpilot.cereal.messaging as messaging
from opendbc.can.parser import MAX_BAD_COUNTER
from opendbc.car import structs, uds
from opendbc.car.can_definitions import CanData
from opendbc.car.hyundai.ev6_long_gate import OwnerGateAdapter
from opendbc.car.hyundai.ev6_long_lead import WindRadarLead
from opendbc.car.hyundai.ev6_long_profile import is_wind_long
from opendbc.car.hyundai.ev6_startup import (CLAIMED_BUS0, CLAIMED_BUS1, Ev6Startup, Phase, Ready, cruise_observer,
                                             ready_from_0x035, ready_observer)
from opendbc.car.hyundai.hyundaicanfd import CanBus, hkg_can_fd_checksum
from openpilot.common.swaglog import cloudlog

GearShifter = structs.CarState.GearShifter
SafetyModel = structs.CarParams.SafetyModel

SECOND_NS = 1_000_000_000
PROBE_WINDOW_NS = SECOND_NS // 2  # mode choice: 0x035 / 0x175 must be verified within this window
PANDA_MAX_AGE_NS = 300_000_000
PANDA_MAX_AGE_S = 0.3
RADAR_LEAD_MAX_AGE_NS = 150_000_000  # radarState leadOne, same budget as the car controller's other inputs
UDS_TIMEOUT_S = 0.15  # per query; opendbc's startup budget is 0.15 s per request
FAULT_RESTORE_BUDGET_NS = 5 * SECOND_NS  # after a fault, restore is polled for at most this long, then abandoned
SHUTDOWN_RESTORE_BUDGET_NS = SECOND_NS  # card exit: restore is polled for at most this long
ECU_SCC_ADDRESS = 0x1A0  # SCC_CONTROL, the stock ADAS ECU frame that proves the ECU is talking again
ECU_SCC_LENGTH = 32
BUS = 1


def boottime_ns() -> int:
  """Same clock as the CAN and pandaStates logMonoTime stamps (CLOCK_BOOTTIME in pandad)."""
  return time.clock_gettime_ns(time.CLOCK_BOOTTIME)


def probe_long_readiness(can_recv: Callable, clock: Callable[[], int] = boottime_ns,
                         window_ns: int = PROBE_WINDOW_NS) -> Ready:
  """Mode choice for Wind: PENDING only when READY is clear and factory cruise is available.

  CAN has no stamps at this point, so each drained packet is stamped with its receipt time. Anything not verified inside
  the window is UNKNOWN, which the caller maps to the stock-SCC CarParams.
  """
  ready_obs, cruise_obs = ready_observer(), cruise_observer()
  start = clock()
  while True:
    packets = can_recv(wait_for_one=True)
    now = clock()
    # Distinct, increasing stamps inside (now - len, now]: the observers need strictly increasing stamps per frame
    base = now - len(packets)
    stamped = [(base + index + 1, frames) for index, frames in enumerate(packets)]
    ready_obs.update(stamped, now)
    cruise_obs.update(stamped, now)
    state, reason = ready_from_0x035(ready_obs, cruise_obs, now, start)
    if state is not Ready.UNKNOWN or now - start >= window_ns:
      break
  cloudlog.event("ev6_long_mode_probe", ready=state.value, reason=reason)
  return state


def stock_cp_required(CP, can_recv: Callable, clock: Callable[[], int] = boottime_ns) -> bool:
  """True when a Wind long CarParams must be replaced by the stock-SCC CarParams (0x7891). Non-Wind cars: False."""
  if not is_wind_long(CP):
    return False
  return probe_long_readiness(can_recv, clock) is not Ready.PENDING


def _fresh_pandas(sm, clock: Callable[[], int]) -> list | None:
  if not (sm.seen['pandaStates'] and sm.valid['pandaStates'] and sm.alive['pandaStates']):
    return None
  now = clock()
  stamp = int(sm.logMonoTime['pandaStates'])
  if not (0 < stamp <= now and now - stamp <= PANDA_MAX_AGE_NS):
    return None
  if time.monotonic() - sm.recv_time['pandaStates'] > PANDA_MAX_AGE_S:
    return None
  return list(sm['pandaStates'])


def diagnostic_admission(sm, CP, params, clock: Callable[[], int] = boottime_ns) -> bool:
  """UDS may be sent: onroad, ControlsReady still False, and every panda in the diagnostic ELM327 mode (param 1).

  In that mode the panda passes 0x730 requests (opendbc's startup budget). The long safety only passes the tester-present
  payload on 0x730, so this admission is false once the car's long safety is active.
  """
  if params.get_bool('IsOffroad') or params.get_bool('ControlsReady'):
    return False
  pandas = _fresh_pandas(sm, clock)
  if pandas is None or len(pandas) != len(CP.safetyConfigs):
    return False
  return all(ps.safetyModel == SafetyModel.elm327 and ps.safetyParam == 1 and not ps.controlsAllowed and
             not ps.safetyRxChecksInvalid and len(ps.faults) == 0 and bool(ps.ignitionLine or ps.ignitionCan)
             for ps in pandas)


def panda_matches_long(sm, CP, clock: Callable[[], int] = boottime_ns) -> bool:
  """native_ok for the gate: fresh pandaStates report the long CP's safetyModel, safetyParam and alternativeExperience."""
  pandas = _fresh_pandas(sm, clock)
  return pandas is not None and len(pandas) == len(CP.safetyConfigs) and all(
    ps.safetyModel == cfg.safetyModel and ps.safetyParam == cfg.safetyParam and
    ps.alternativeExperience == CP.alternativeExperience and not ps.safetyRxChecksInvalid
    for ps, cfg in zip(pandas, CP.safetyConfigs, strict=True))


def long_restore_admission(sm, CP, clock: Callable[[], int] = boottime_ns) -> bool:
  """Restore after OWNED: the long safety is armed and controls are not allowed (the panda passes the restore steps only then)."""
  pandas = _fresh_pandas(sm, clock)
  return panda_matches_long(sm, CP, clock) and not any(ps.controlsAllowed for ps in pandas)


def restore_admission(sm, CP, params, clock: Callable[[], int] = boottime_ns) -> bool:
  """Stock restore may be sent before the long safety (diagnostic admission) or after it (long_restore_admission)."""
  return diagnostic_admission(sm, CP, params, clock) or long_restore_admission(sm, CP, clock)


def _sub_frames(sub) -> list[tuple[int, bytes, int]]:
  frames = []
  for event in messaging.drain_sock(sub, wait_for_one=True):
    frames.extend((msg.address, msg.dat, msg.src) for msg in event.can)
  return frames


def uds_transport(can_send: Callable, can_recv: Callable, bus: int) -> Callable[[int, bytes], bytes | None]:
  """Blocking UDS request on `bus`. Returns the full response payload (SID included), or None on timeout.

  can_recv is a dedicated subscriber, so the card's own CAN parsing is never drained by a query.
  """
  def query(tx_addr: int, request: bytes) -> bytes | None:
    client = uds.CanClient(lambda addr, dat, src: can_send([CanData(addr, bytes(dat), src)]), can_recv,
                           tx_addr, uds.get_rx_addr_for_tx_addr(tx_addr), bus)
    msg = uds.IsoTpMessage(client, timeout=UDS_TIMEOUT_S)
    msg.send(request)
    try:
      response, _ = msg.recv(timeout=UDS_TIMEOUT_S)
    except uds.MessageTimeoutError:
      return None
    return response
  return query


def install_exit_handler() -> None:
  """SIGTERM raises SystemExit so the card's finally block runs the bounded restore."""
  def _exit(signum, frame):
    raise SystemExit(0)
  signal.signal(signal.SIGTERM, _exit)


class Ev6Takeover:
  def __init__(self, CI, CP, can_send: Callable, uds_query: Callable[[int, bytes], bytes | None], sm, params,
               clock: Callable[[], int] = boottime_ns, drain: Callable[[], list] | None = None):
    self.CI, self.CP, self.sm, self.params, self.clock = CI, CP, sm, params, clock
    self.can_send = can_send
    # Card exit has no CAN list of its own: the restore wait reads this dedicated subscriber instead.
    self.drain = drain
    self.owner = Ev6Startup(uds_query, lambda: diagnostic_admission(sm, CP, params, clock), Ready.PENDING, clock=clock,
                            restore_admission=lambda: restore_admission(sm, CP, params, clock))
    self.ready_obs, self.cruise_obs = ready_observer(), cruise_observer()
    self.attached = False
    self.lead_sm = messaging.SubMaster(['radarState'])
    self.radar_lead = WindRadarLead()
    self.restore_done = False
    self.fault_ns: int | None = None
    self.last_ecu_scc_ns = 0
    # Admission needs ControlsReady False. pandad switches to the car safety only after it turns True (at OWNED).
    params.put_bool('ControlsReady', False, block=True)

  @classmethod
  def create(cls, CI, CP, can_callbacks, sm, params) -> 'Ev6Takeover | None':
    if not is_wind_long(CP):
      return None
    if CanBus(CP).ECAN != BUS:
      raise RuntimeError(f'EV6 Wind requires ECAN on bus {BUS}, got {CanBus(CP).ECAN}')
    can_send = can_callbacks[1]
    uds_sub = messaging.sub_sock('can', timeout=10)
    query = uds_transport(can_send, lambda: _sub_frames(uds_sub), BUS)
    return cls(CI, CP, can_send, query, sm, params, drain=lambda: _sub_frames(uds_sub))

  def step(self, can_list: Sequence, CS, controls_ready: bool) -> None:
    """Once per card tick. can_list: (stamp, [(address, data, bus), ...]) from this tick's CAN. CS: this tick's CarState."""
    now = self.clock()
    self._observe(can_list, now)
    self._update_radar_lead(now)
    self._drive(can_list, CS, controls_ready, now)
    if self.owner.phase is Phase.OWNED and not self.attached:
      self.CI.CC.long_gate = OwnerGateAdapter(self.owner, self._native_ok)
      self.attached = True
      self.params.put_bool('ControlsReady', True, block=True)
    self._restore_after_fault(now)
    self._block_engagement(CS)

  def shutdown(self, budget_ns: int = SHUTDOWN_RESTORE_BUDGET_NS) -> bool:
    """Card exit: restore for at most budget_ns, then close. Returns whether the stock ECU restore is verified."""
    deadline = self.clock() + budget_ns
    while not self.restore_done:
      now = self.clock()
      # The card loop has stopped, so nothing else refreshes pandaStates for the restore admission.
      self.sm.update(0)
      if self.drain is not None:
        self._observe([(now, self.drain())], now)
      result = self.owner.restore(now, self._ecu_scc_since)
      if result in ('restored', 'failed'):
        self.restore_done = True
        break
      if now >= deadline:
        self._abandon('restore not verified within the exit budget')
        break
      time.sleep(0.02)
    try:
      self.owner.close()
    except RuntimeError as e:
      cloudlog.error(f'ev6_restore_unverified: {e}')
      return False
    cloudlog.event('ev6_shutdown', phase=self.owner.phase.value, fault=self.owner.fault)
    return True

  def _update_radar_lead(self, now: int) -> None:
    """Primary radar lead for the car and cluster: present, radar-matched and fresh on the boot clock."""
    self.lead_sm.update(0)
    cc = self.CI.CC
    if cc is not None and hasattr(cc, 'wind_lead') and cc.wind_lead is None:
      cc.wind_lead = self.radar_lead
    lead = self.lead_sm['radarState'].leadOne
    stamp = int(self.lead_sm.logMonoTime['radarState'])
    fresh = bool(self.lead_sm.seen['radarState'] and self.lead_sm.alive['radarState'] and self.lead_sm.valid['radarState'])
    valid = fresh and bool(lead.present) and bool(lead.radar) and 0 <= now - stamp <= RADAR_LEAD_MAX_AGE_NS
    self.radar_lead.set_radar(valid, float(lead.dRel), float(lead.vRel))

  def _observe(self, can_list: Sequence, now: int) -> None:
    self.ready_obs.update(can_list, now)
    self.cruise_obs.update(can_list, now)
    for stamp, frames in can_list:
      if type(stamp) is not int or stamp > now:
        continue
      for address, data, bus in frames:
        if address == ECU_SCC_ADDRESS and bus == BUS and len(data) == ECU_SCC_LENGTH and \
           int.from_bytes(data[:2], 'little') == hkg_can_fd_checksum(address, None, bytearray(data)):
          self.last_ecu_scc_ns = stamp
    cc = self.CI.CC
    if getattr(cc, 'wind_lateral', None) is not None:
      cc.wind_lateral.recovery.observe(can_list, cc.frame)

  def _drive(self, can_list: Sequence, CS, controls_ready: bool, now: int) -> None:
    phase = self.owner.phase
    if phase is Phase.PENDING:
      ready, _reason = ready_from_0x035(self.ready_obs, self.cruise_obs, now, 0)
      if ready is Ready.UNKNOWN:
        # Unverified this tick (a counter skip, or a slow tick while card starts): wait, with no ECU traffic.
        # Only a fresh READY (terminal) or a fresh not-READY with cruise available reaches the owner.
        return
      sources = controls_ready and self._sources_current(0, now)
      self.owner.attempt_takeover(now, park=CS.gearShifter == GearShifter.park, standstill=CS.standstill,
                                  brake_pressed=CS.brakePressed, acc_faulted=CS.accFaulted, ready=ready,
                                  sources_current=sources)
    elif phase is Phase.QUIET:
      floor = self.owner.ack_floor_ns
      sources = controls_ready and self._sources_current(floor, now)
      packets = [(stamp, frames) for stamp, frames in can_list if type(stamp) is int and stamp > floor]
      self.owner.confirm_quiet(now, packets, sources_current=sources)
    elif phase is Phase.OWNED:
      self.owner.maintain(now, self._send)

  def _restore_after_fault(self, now: int) -> None:
    if self.owner.phase is not Phase.ABORT or self.restore_done:
      return
    if self.fault_ns is None:
      self.fault_ns = now
      cloudlog.event('ev6_takeover_abort', reason=self.owner.fault)
    if now - self.fault_ns > FAULT_RESTORE_BUDGET_NS:
      self._abandon('restore not verified within the fault budget')
      return
    if self.owner.restore(now, self._ecu_scc_since) in ('restored', 'failed'):
      self.restore_done = True

  def _abandon(self, reason: str) -> None:
    """Stop polling for a restore. Sends nothing: no ECU traffic, so the outcome is the ECU's own session timeout."""
    self.restore_done = True
    self.owner.fault = self.owner.fault or reason
    cloudlog.event('ev6_restore_abandoned', reason=reason)

  def _block_engagement(self, CS) -> None:
    # Openpilot may not engage until the takeover is OWNED. accFaulted is the existing NO_ENTRY/IMMEDIATE_DISABLE event.
    if self.owner.phase is not Phase.OWNED:
      CS.accFaulted = True

  def _sources_current(self, floor: int, now: int) -> bool:
    """Every tracked, non-claimed parser message is fresh with a stamp in (floor, now] and a healthy counter."""
    for parser in self.CI.can_parsers.values():
      for address, state in parser.message_states.items():
        if state.ignore_alive or address in CLAIMED_BUS1 or address in CLAIMED_BUS0:
          continue
        if not state.timestamps:
          return False
        stamp = state.timestamps[-1]
        if not (floor < stamp <= now and now - stamp <= state.timeout_threshold and state.counter_fail < MAX_BAD_COUNTER):
          return False
    return True

  def _ecu_scc_since(self, since_ns: int) -> bool:
    return self.last_ecu_scc_ns > since_ns

  def _send(self, frames: list) -> None:
    self.can_send([CanData(address, bytes(data), bus) for address, data, bus in frames])

  def _native_ok(self) -> bool:
    return panda_matches_long(self.sm, self.CP, self.clock)
