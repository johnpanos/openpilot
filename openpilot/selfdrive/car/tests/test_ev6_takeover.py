import time
import unittest
from collections import deque
from types import SimpleNamespace

from opendbc.car import structs
from opendbc.car.can_definitions import CanData
from opendbc.car.hyundai.ev6_long_gate import may_emit
from opendbc.car.hyundai.ev6_startup import Phase, Ready, SESSION_EXTENDED, COMM_DISABLE, COMM_ENABLE, SESSION_DEFAULT, HANDOFF_NS
from opendbc.car.hyundai.hyundaicanfd import hkg_can_fd_checksum
from opendbc.car.hyundai.values import CAR
from openpilot.selfdrive.car import ev6_takeover as ev6

GearShifter = structs.CarState.GearShifter
SafetyModel = structs.CarParams.SafetyModel
WIND_PARAM, STOCK_PARAM = 0x7895, 0x7891
MS = 1_000_000


def make_cp(long: bool = True, fingerprint=CAR.KIA_EV6_2025):
  CP = structs.CarParams()
  CP.carFingerprint = fingerprint
  CP.openpilotLongitudinalControl = long
  cfg = structs.CarParams.SafetyConfig()
  cfg.safetyModel = SafetyModel.hyundaiCanfd
  cfg.safetyParam = WIND_PARAM if long else STOCK_PARAM
  CP.safetyConfigs = [cfg]
  CP.alternativeExperience = 0
  return CP


def hkg_frame(address: int, length: int, counter: int, set_bits: dict[int, int] | None = None) -> bytes:
  data = bytearray(length)
  data[2] = counter & 0xFF
  for index, value in (set_bits or {}).items():
    data[index] = value
  checksum = hkg_can_fd_checksum(address, None, bytearray(data))
  data[0:2] = checksum.to_bytes(2, 'little')
  return bytes(data)


class FakeClock:
  def __init__(self, now: int = 10 * 1_000 * MS, step: int = 0):
    self.now, self.step = now, step

  def __call__(self) -> int:
    value = self.now
    self.now += self.step
    return value


class FakeParams:
  def __init__(self, **values):
    self.values = {'IsOffroad': False, **values}

  def get_bool(self, key):
    return bool(self.values.get(key, False))

  def put_bool(self, key, value, block=False):
    self.values[key] = bool(value)


class FakeSM:
  def __init__(self, clock: FakeClock, pandas):
    self.clock = clock
    self.pandas = pandas
    self.seen = {'pandaStates': True}
    self.valid = {'pandaStates': True}
    self.alive = {'pandaStates': True}
    self.logMonoTime = {'pandaStates': 0}
    self.recv_time = {'pandaStates': 0.0}

  def refresh(self):
    self.logMonoTime['pandaStates'] = self.clock.now
    self.recv_time['pandaStates'] = time.monotonic()

  def update(self, timeout):
    self.refresh()

  def __getitem__(self, key):
    assert key == 'pandaStates'
    return self.pandas


def panda(safety_model=SafetyModel.elm327, param=1, controls_allowed=False, faults=(), ignition=True):
  return SimpleNamespace(safetyModel=safety_model, safetyParam=param, controlsAllowed=controls_allowed,
                         safetyRxChecksInvalid=False, faults=list(faults), ignitionLine=ignition, ignitionCan=False,
                         alternativeExperience=0)


class FakeMsgState:
  def __init__(self, ignore_alive=False):
    self.ignore_alive = ignore_alive
    self.timestamps = deque(maxlen=500)
    self.timeout_threshold = 200 * MS
    self.counter_fail = 0


class FakeRecovery:
  def __init__(self):
    self.calls = []

  def observe(self, packets, frame):
    self.calls.append((list(packets), frame))


class FakeCI:
  def __init__(self):
    self.parser_states = {0x2B0: FakeMsgState(), 0x1F0: FakeMsgState(ignore_alive=True)}
    self.can_parsers = {'pt': SimpleNamespace(message_states=self.parser_states)}
    self.CC = SimpleNamespace(frame=0, long_gate=None, wind_lateral=SimpleNamespace(recovery=FakeRecovery()))

  def feed(self, now: int):
    self.parser_states[0x2B0].timestamps.append(now)


class FakeUds:
  def __init__(self, answers=None):
    self.answers = {
      SESSION_EXTENDED: b'\x50\x03\x00\x32\x01\xf4',
      COMM_DISABLE: b'\x68\x03',
      COMM_ENABLE: b'\x68\x00',
      SESSION_DEFAULT: b'\x50\x01\x00\x32\x01\xf4',
    }
    self.answers.update(answers or {})
    self.requests = []

  def __call__(self, tx_addr, request):
    assert tx_addr == 0x730
    self.requests.append(bytes(request))
    return self.answers.get(bytes(request))


class Rig:
  """A Wind owner with fakes; drives one card tick at a time, like Car.step()."""

  def __init__(self, cp=None, step_ns: int = 0, uds: FakeUds | None = None, pandas=None, drain=None, **params):
    self.clock = FakeClock(step=step_ns)
    self.cp = cp or make_cp()
    self.ci = FakeCI()
    self.sm = FakeSM(self.clock, pandas if pandas is not None else [panda()])
    self.params = FakeParams(**params)
    self.uds = uds or FakeUds()
    self.sent = []
    self.owner = ev6.Ev6Takeover(self.ci, self.cp, self.sent.append, self.uds, self.sm, self.params, clock=self.clock,
                                 drain=drain)
    self.ready_counter = 0
    self.ecu_counter = 0

  def can(self, now: int, *, ready_bit: bool = False, blocked: bool = False, extra=()):
    """Two 0x35 and two 0x175 frames at now-5ms and now (counter advances), plus any extra CanData frames."""
    frames = []
    for offset in (5 * MS, 0):  # stamps must not overlap the previous 10 ms tick
      self.ready_counter += 1
      frames.append((now - offset, [CanData(0x35, hkg_frame(0x35, 32, self.ready_counter, {3: 0x40 if ready_bit else 0}), 1)]))
      frames.append((now - offset, [CanData(0x175, hkg_frame(0x175, 24, self.ready_counter, {8: 0x0C if blocked else 0}), 1)]))
    frames.append((now, list(extra)))
    return frames

  def tick(self, *, park=True, standstill=True, brake=False, acc_faulted=False, controls_ready=True, ready_bit=False,
           blocked=False, extra=(), advance_ns: int = 10 * MS):
    self.clock.now += advance_ns  # one card tick is 10 ms; CAN stamps must advance
    now = self.clock.now
    self.sm.refresh()
    self.ci.feed(now)
    can_list = self.can(now, ready_bit=ready_bit, blocked=blocked, extra=extra)
    CS = SimpleNamespace(gearShifter=GearShifter.park if park else GearShifter.drive, standstill=standstill,
                         brakePressed=brake, accFaulted=acc_faulted)
    self.owner.step(can_list, CS, controls_ready)
    self.last_cs = CS
    return CS


def ecu_scc_frame(now: int) -> CanData:
  return CanData(0x1A0, hkg_frame(0x1A0, 32, 7), 1)


def claimed_frame() -> CanData:
  return CanData(0x1A0, hkg_frame(0x1A0, 32, 9), 1)


class TestModeChoice(unittest.TestCase):
  def _probe(self, frames_per_call, *, start=10 * 1_000 * MS):
    clock = FakeClock(now=start, step=1 * MS)
    calls = []

    def can_recv(wait_for_one=False):
      calls.append(wait_for_one)
      return frames_per_call(clock.now)
    return ev6.probe_long_readiness(can_recv, clock, window_ns=200 * MS), calls

  def test_clear_ready_and_cruise_available_is_pending(self):
    state, _ = self._probe(lambda now: [[CanData(0x35, hkg_frame(0x35, 32, n), 1),
                                         CanData(0x175, hkg_frame(0x175, 24, n), 1)] for n in range(2)] +
                           [[CanData(0x35, hkg_frame(0x35, 32, 2), 1), CanData(0x175, hkg_frame(0x175, 24, 2), 1)]])
    self.assertIs(state, Ready.PENDING)

  def test_ready_set_is_stock(self):
    state, _ = self._probe(lambda now: [[CanData(0x35, hkg_frame(0x35, 32, n, {3: 0x40}), 1),
                                         CanData(0x175, hkg_frame(0x175, 24, n), 1)] for n in range(1, 4)])
    self.assertIs(state, Ready.STOCK)

  def test_no_frames_is_unknown(self):
    state, _ = self._probe(lambda now: [])
    self.assertIs(state, Ready.UNKNOWN)

  def test_blocked_factory_cruise_is_unknown(self):
    state, _ = self._probe(lambda now: [[CanData(0x35, hkg_frame(0x35, 32, n), 1),
                                         CanData(0x175, hkg_frame(0x175, 24, n, {8: 0x0C}), 1)] for n in range(1, 4)])
    self.assertIs(state, Ready.UNKNOWN)

  def test_stock_cp_required_only_for_wind(self):
    never = lambda wait_for_one=False: self.fail('non-Wind car must not read CAN')  # noqa: E731
    self.assertFalse(ev6.stock_cp_required(make_cp(long=False), never))
    self.assertFalse(ev6.stock_cp_required(make_cp(fingerprint=CAR.HYUNDAI_SONATA), never))

  def test_stock_cp_required_for_wind_follows_the_probe(self):
    clock = FakeClock(step=1 * MS)
    ready_frames = [[CanData(0x35, hkg_frame(0x35, 32, n, {3: 0x40}), 1),
                     CanData(0x175, hkg_frame(0x175, 24, n), 1)] for n in range(1, 4)]
    self.assertTrue(ev6.stock_cp_required(make_cp(), lambda wait_for_one=False: ready_frames, clock))
    pending = [[CanData(0x35, hkg_frame(0x35, 32, n), 1), CanData(0x175, hkg_frame(0x175, 24, n), 1)] for n in range(1, 4)]
    self.assertFalse(ev6.stock_cp_required(make_cp(), lambda wait_for_one=False: pending, FakeClock(step=1 * MS)))


class TestAdmission(unittest.TestCase):
  def _admitted(self, pandas=None, **params):
    clock = FakeClock()
    sm = FakeSM(clock, pandas if pandas is not None else [panda()])
    sm.refresh()
    return ev6.diagnostic_admission(sm, make_cp(), FakeParams(**params), clock)

  def test_elm327_diagnostic_mode_is_admitted(self):
    self.assertTrue(self._admitted())

  def test_each_refusal(self):
    self.assertFalse(self._admitted(IsOffroad=True))
    self.assertFalse(self._admitted(ControlsReady=True))
    self.assertFalse(self._admitted(pandas=[panda(SafetyModel.hyundaiCanfd, WIND_PARAM)]))
    self.assertFalse(self._admitted(pandas=[panda(param=0)]))
    self.assertFalse(self._admitted(pandas=[panda(controls_allowed=True)]))
    self.assertFalse(self._admitted(pandas=[panda(faults=[1])]))
    self.assertFalse(self._admitted(pandas=[panda(ignition=False)]))
    self.assertFalse(self._admitted(pandas=[]))

  def test_stale_panda_is_refused(self):
    clock = FakeClock()
    sm = FakeSM(clock, [panda()])
    sm.refresh()
    sm.recv_time['pandaStates'] = time.monotonic() - 1.0
    self.assertFalse(ev6.diagnostic_admission(sm, make_cp(), FakeParams(), clock))


class FakeRadarSM:
  def __init__(self, clock, *, present=True, radar=True, d_rel=42.0, v_rel=-1.0, age_ns=10 * MS):
    self.clock, self.age_ns = clock, age_ns
    self.lead = SimpleNamespace(present=present, radar=radar, dRel=d_rel, vRel=v_rel)
    self.seen = self.alive = self.valid = {'radarState': True}
    self.logMonoTime = {'radarState': 0}

  def update(self, timeout=0):
    self.logMonoTime['radarState'] = self.clock.now - self.age_ns

  def __getitem__(self, key):
    return SimpleNamespace(leadOne=self.lead)


class TestRadarLead(unittest.TestCase):
  def _rig(self, **lead):
    rig = Rig()
    rig.ci.CC.wind_lead = None
    rig.owner.lead_sm = FakeRadarSM(rig.clock, **lead)
    return rig

  def test_fresh_radar_lead_is_attached_and_visible(self):
    rig = self._rig()
    rig.tick()
    self.assertIs(rig.ci.CC.wind_lead, rig.owner.radar_lead)
    lead = rig.ci.CC.wind_lead.current()
    self.assertTrue(lead.visible)
    self.assertEqual((lead.distance, lead.relative_speed), (42.0, -1.0))

  def test_vision_only_stale_or_absent_lead_is_not_shown(self):
    for kwargs in ({'radar': False}, {'present': False}, {'age_ns': 500 * MS}):
      with self.subTest(**kwargs):
        rig = self._rig(**kwargs)
        rig.tick()
        self.assertFalse(rig.ci.CC.wind_lead.current().visible)


class TestOwnerLifecycle(unittest.TestCase):
  def _owned(self, rig: Rig):
    rig.tick()  # PENDING: attempt_takeover sends 10 03 and 28 03 01
    self.assertIs(rig.owner.owner.phase, Phase.QUIET)
    rig.tick(advance_ns=250 * MS)  # quiet window (200 ms) elapsed with sources fresh after the ack
    self.assertIs(rig.owner.owner.phase, Phase.OWNED)

  def test_takeover_sequence_and_owned(self):
    rig = Rig()
    rig.tick()
    self.assertEqual(rig.uds.requests, [SESSION_EXTENDED, COMM_DISABLE])
    self.assertIs(rig.owner.owner.phase, Phase.QUIET)
    self.assertEqual(rig.params.values.get('ControlsReady'), False)
    rig.tick(advance_ns=250 * MS)
    self.assertIs(rig.owner.owner.phase, Phase.OWNED)
    self.assertEqual(rig.params.values.get('ControlsReady'), True)

  def test_no_ecu_traffic_until_parked_and_sources_fresh(self):
    rig = Rig()
    rig.tick(park=False)
    rig.tick(standstill=False)
    rig.tick(brake=True)
    rig.tick(controls_ready=False)
    self.assertEqual(rig.uds.requests, [])
    self.assertIs(rig.owner.owner.phase, Phase.PENDING)

  def test_no_attempt_before_a_verified_ready_pair(self):
    rig = Rig()
    CS = SimpleNamespace(gearShifter=GearShifter.park, standstill=True, brakePressed=False, accFaulted=False)
    rig.owner.step([], CS, True)  # no CAN yet: UNKNOWN and never verified, so no terminal abort and no ECU traffic
    self.assertIs(rig.owner.owner.phase, Phase.PENDING)
    self.assertEqual(rig.uds.requests, [])

  def test_transient_unknown_ready_waits_instead_of_aborting(self):
    # On the car (2026-12-20 13:10) one unverified 0x035/0x175 tick after a verified one aborted the takeover for the
    # whole drive. An unverified tick must wait with no ECU traffic; the next fresh not-READY tick takes over.
    rig = Rig()
    rig.tick(controls_ready=False)  # verified not-READY pair, still waiting for controls
    self.assertIs(rig.owner.owner.phase, Phase.PENDING)
    CS = SimpleNamespace(gearShifter=GearShifter.park, standstill=True, brakePressed=False, accFaulted=False)
    rig.clock.now += 300 * MS  # a slow tick: the last 0x035 sample is now too old
    rig.sm.refresh()
    rig.owner.step([], CS, True)
    self.assertIs(rig.owner.owner.phase, Phase.PENDING, rig.owner.owner.fault)
    self.assertEqual(rig.uds.requests, [])
    rig.tick()
    self.assertIs(rig.owner.owner.phase, Phase.QUIET)
    self.assertEqual(rig.uds.requests, [SESSION_EXTENDED, COMM_DISABLE])

  def test_ready_before_takeover_aborts_without_ecu_traffic(self):
    rig = Rig()
    rig.tick(ready_bit=True)
    self.assertIs(rig.owner.owner.phase, Phase.ABORT)
    self.assertEqual(rig.uds.requests, [])
    self.assertIn('ready stock', rig.owner.owner.fault or '')

  def test_claimed_source_after_ack_aborts_and_restores(self):
    rig = Rig()
    rig.tick()
    rig.tick(advance_ns=50 * MS, extra=[claimed_frame()])
    self.assertIs(rig.owner.owner.phase, Phase.ABORT)
    # restore: 10 03, 28 00 01, 10 01 (takeover was attempted), then a valid 0x1A0 stamped after the restore floor
    self.assertEqual(rig.uds.requests[-3:], [SESSION_EXTENDED, COMM_ENABLE, SESSION_DEFAULT])
    rig.tick(advance_ns=10 * MS)
    rig.tick(advance_ns=10 * MS, extra=[ecu_scc_frame(0)])
    rig.tick(advance_ns=10 * MS, extra=[ecu_scc_frame(0)])
    self.assertTrue(rig.owner.restore_done)
    self.assertIs(rig.owner.owner.phase, Phase.RESTORED)

  def test_ecu_frames_sent_during_the_uds_exchange_do_not_abort(self):
    # On the car (route 0000007c) 10 03 + 28 03 01 took ~100 ms; the ECU's last frames arrived inside that exchange,
    # stamped after the tick began but before the ack. They are pre-ack and must not abort the quiet window.
    rig = Rig()
    exchange_ns = 50 * MS
    uds = rig.uds
    def slow(tx_addr, request):
      rig.clock.now += exchange_ns
      return uds(tx_addr, request)
    rig.owner.owner.uds = slow
    rig.tick()  # attempt at T; both requests together take 100 ms, so the ack is at T + 100 ms
    self.assertIs(rig.owner.owner.phase, Phase.QUIET)
    tick_start = rig.clock.now - 2 * exchange_ns
    self.assertEqual(rig.owner.owner.ack_floor_ns, rig.clock.now)
    now = rig.clock.now + 10 * MS
    rig.clock.now = now
    rig.sm.refresh()
    in_flight = (tick_start + 60 * MS, [claimed_frame()])  # sent before the ack, delivered with the next tick's CAN
    CS = SimpleNamespace(gearShifter=GearShifter.park, standstill=True, brakePressed=False, accFaulted=False)
    rig.owner.step([in_flight] + rig.can(now), CS, True)
    self.assertIs(rig.owner.owner.phase, Phase.QUIET, rig.owner.owner.fault)
    rig.tick(advance_ns=250 * MS)
    self.assertIs(rig.owner.owner.phase, Phase.OWNED)

  def test_ecu_frame_after_the_ack_still_aborts(self):
    rig = Rig()
    rig.tick()
    rig.tick(advance_ns=50 * MS, extra=[claimed_frame()])  # stamped after the ack
    self.assertIs(rig.owner.owner.phase, Phase.ABORT)

  def test_maintain_sends_tester_present_once_per_second(self):
    rig = Rig()
    self._owned(rig)
    rig.owner.owner.handed_off = True  # the 1.0 s handoff deadline is not the subject of this test
    rig.sent.clear()
    for _ in range(3):
      rig.tick(advance_ns=100 * MS)
    self.assertEqual(len(rig.sent), 1)  # first tester at OWNED, then at most once per 1.0 s
    rig.tick(advance_ns=1_000 * MS)
    self.assertEqual(len(rig.sent), 2)
    tester = rig.sent[-1][0]
    self.assertEqual(tester.address, 0x730)
    self.assertEqual(tester.src, 1)

  def test_engagement_is_blocked_until_owned(self):
    rig = Rig()
    CS = rig.tick()
    self.assertTrue(CS.accFaulted)
    CS = rig.tick(advance_ns=250 * MS)
    self.assertIs(rig.owner.owner.phase, Phase.OWNED)
    self.assertFalse(CS.accFaulted)

  def test_fault_latches_and_keeps_engagement_blocked(self):
    rig = Rig()
    self._owned(rig)
    rig.owner.owner.fault = None
    rig.owner.owner._fail('test fault')
    CS = rig.tick(advance_ns=10 * MS)
    self.assertIs(rig.owner.owner.phase, Phase.ABORT)
    self.assertTrue(CS.accFaulted)

  def test_gate_attached_only_when_owned_and_native_ok(self):
    rig = Rig()
    rig.tick()
    self.assertIsNone(rig.ci.CC.long_gate)
    rig.tick(advance_ns=250 * MS)
    gate = rig.ci.CC.long_gate
    self.assertIsNotNone(gate)
    # the panda moves to the long safety only after ControlsReady (set at OWNED)
    rig.sm.pandas = [panda(SafetyModel.hyundaiCanfd, WIND_PARAM)]
    rig.sm.refresh()
    now = rig.clock.now
    self.assertTrue(may_emit(gate, now, True))
    self.assertFalse(may_emit(gate, now, False))  # sources must be current

  def test_native_ok_requires_the_long_safety_config(self):
    rig = Rig()
    self._owned(rig)
    gate = rig.ci.CC.long_gate
    now = rig.clock.now
    rig.sm.pandas = [panda(SafetyModel.hyundaiCanfd, STOCK_PARAM)]
    rig.sm.refresh()
    self.assertFalse(may_emit(gate, now, True))
    rig.sm.pandas = [panda(SafetyModel.hyundaiCanfd, WIND_PARAM)]
    rig.sm.refresh()
    self.assertTrue(may_emit(gate, rig.clock.now, True))

  def test_recovery_echo_is_fed_each_tick(self):
    rig = Rig()
    rig.tick()
    self.assertEqual(len(rig.ci.CC.wind_lateral.recovery.calls), 1)
    _, frame = rig.ci.CC.wind_lateral.recovery.calls[-1]
    self.assertEqual(frame, rig.ci.CC.frame)

  def test_handoff_deadline_is_bounded_while_owned(self):
    rig = Rig()
    self._owned(rig)
    rig.tick(advance_ns=HANDOFF_NS)
    # no neutral 0x1A0 set was emitted: maintain() fails the owner after the 1.0 s handoff window
    self.assertIs(rig.owner.owner.phase, Phase.ABORT)


class TestRestore(unittest.TestCase):
  def test_shutdown_after_owned_without_admission_is_bounded_and_unverified(self):
    rig = Rig(step_ns=10 * MS, drain=list)
    rig.tick()
    rig.tick(advance_ns=250 * MS)
    rig.params.put_bool('ControlsReady', True)  # what pandad sees once the long safety is armed
    before = list(rig.uds.requests)
    ok = rig.owner.shutdown(budget_ns=100 * MS)
    self.assertFalse(ok)
    self.assertEqual(rig.uds.requests, before)  # no UDS while not admitted
    self.assertTrue(rig.owner.restore_done)

  def test_shutdown_before_takeover_is_immediate(self):
    rig = Rig(step_ns=10 * MS)
    self.assertTrue(rig.owner.shutdown(budget_ns=100 * MS))
    self.assertEqual(rig.uds.requests, [])

  def test_shutdown_restores_a_failed_takeover_when_admitted(self):
    # The ECU's valid 0x1A0 reaches shutdown only through the dedicated drain (there is no card CAN list at exit).
    rig = Rig(step_ns=10 * MS, drain=lambda: [ecu_scc_frame(0)])
    rig.tick()  # QUIET: 10 03 and 28 03 01 acknowledged
    self.assertIs(rig.owner.owner.phase, Phase.QUIET)
    rig.owner.owner._fail('forced abort for the restore test')
    ok = rig.owner.shutdown(budget_ns=500 * MS)
    self.assertTrue(ok)
    self.assertEqual(rig.uds.requests[-3:], [SESSION_EXTENDED, COMM_ENABLE, SESSION_DEFAULT])
    self.assertIs(rig.owner.owner.phase, Phase.RESTORED)

  def test_shutdown_after_owned_restores_through_the_long_safety_when_controls_are_off(self):
    # Card exit while OWNED: pandad keeps the long safety armed, which passes the stock restore steps with controls off.
    rig = Rig(step_ns=10 * MS, drain=lambda: [ecu_scc_frame(0)])
    rig.tick()
    rig.tick(advance_ns=250 * MS)
    self.assertIs(rig.owner.owner.phase, Phase.OWNED)
    rig.sm.pandas = [panda(SafetyModel.hyundaiCanfd, WIND_PARAM)]
    rig.params.put_bool('ControlsReady', True)
    self.assertTrue(rig.owner.shutdown(budget_ns=500 * MS))
    self.assertEqual(rig.uds.requests[-3:], [SESSION_EXTENDED, COMM_ENABLE, SESSION_DEFAULT])
    self.assertIs(rig.owner.owner.phase, Phase.RESTORED)

  def test_shutdown_after_owned_with_controls_allowed_sends_nothing(self):
    rig = Rig(step_ns=10 * MS, drain=lambda: [ecu_scc_frame(0)])
    rig.tick()
    rig.tick(advance_ns=250 * MS)
    rig.sm.pandas = [panda(SafetyModel.hyundaiCanfd, WIND_PARAM, controls_allowed=True)]
    before = list(rig.uds.requests)
    self.assertFalse(rig.owner.shutdown(budget_ns=100 * MS))
    self.assertEqual(rig.uds.requests, before)

  def test_shutdown_after_pandad_closed_the_relay_sends_nothing(self):
    # Ignition off: pandad switches to NO_OUTPUT in the same tick the ignition line drops, before card exits. The panda
    # then refuses every TX, so the restore must not even be attempted, and the exit stays inside its budget.
    rig = Rig(step_ns=10 * MS, drain=lambda: [ecu_scc_frame(0)])
    rig.tick()
    rig.tick(advance_ns=250 * MS)
    self.assertIs(rig.owner.owner.phase, Phase.OWNED)
    rig.sm.pandas = [panda(SafetyModel.noOutput, 0, ignition=False)]
    before = list(rig.uds.requests)
    self.assertFalse(rig.owner.shutdown(budget_ns=100 * MS))
    self.assertEqual(rig.uds.requests, before)

  def test_fault_restore_is_abandoned_after_the_budget(self):
    rig = Rig(step_ns=0)
    rig.tick()
    rig.tick(advance_ns=50 * MS, extra=[claimed_frame()])
    self.assertIs(rig.owner.owner.phase, Phase.ABORT)
    rig.params.put_bool('ControlsReady', True)  # never admitted again
    for _ in range(3):
      rig.tick(advance_ns=2 * ev6.SECOND_NS)
    self.assertTrue(rig.owner.restore_done)
    self.assertIs(rig.owner.owner.phase, Phase.ABORT)


class TestUdsAdapter(unittest.TestCase):
  def test_single_frame_response_returns_full_payload_with_sid(self):
    sent = []
    replied = []

    def can_send(frames):
      sent.extend(frames)

    def can_recv():
      # the reply only appears after the request went out (the query drains stale frames before sending)
      if sent and not replied:
        replied.append(True)
        return [(0x738, b'\x02\x50\x03\x00\x00\x00\x00\x00', 1)]
      return []
    query = ev6.uds_transport(can_send, can_recv, 1)
    self.assertEqual(query(0x730, SESSION_EXTENDED), b'\x50\x03')
    self.assertEqual(sent[0].address, 0x730)
    self.assertEqual(sent[0].src, 1)
    self.assertEqual(bytes(sent[0].dat)[:3], b'\x02\x10\x03')

  def test_timeout_returns_none(self):
    query = ev6.uds_transport(lambda frames: None, list, 1)
    self.assertIsNone(query(0x730, SESSION_EXTENDED))


class TestTakeoverConstruction(unittest.TestCase):
  def test_non_wind_cars_get_no_owner(self):
    self.assertIsNone(ev6.Ev6Takeover.create(None, make_cp(long=False), (None, None), None, None))
    self.assertIsNone(ev6.Ev6Takeover.create(None, make_cp(fingerprint=CAR.HYUNDAI_SONATA), (None, None), None, None))

  def test_constructor_takes_ecu_control_only_through_the_owner_and_sets_controls_ready_false(self):
    params = FakeParams(ControlsReady=True)
    clock = FakeClock()
    ev6.Ev6Takeover(FakeCI(), make_cp(), lambda frames: None, FakeUds(), FakeSM(clock, [panda()]), params, clock=clock)
    self.assertFalse(params.get_bool('ControlsReady'))

  def test_block_engagement_sets_the_fault_before_owned(self):
    rig = Rig()
    CS = SimpleNamespace(accFaulted=False, gearShifter=GearShifter.park, standstill=True, brakePressed=False)
    rig.owner._block_engagement(CS)
    self.assertTrue(CS.accFaulted)


if __name__ == '__main__':
  unittest.main()
