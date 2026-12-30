"""Notes the moments worth training and testing on: disengagements, overrides, hard brakes, bookmarks, and
manual driving the model disagreed with.

Each event is one JSON line in EVENTS_NAME next to the recordings (/data/media/0). It names the segment and
the logMonoTime of the message that triggered it, so the exact moment can be found in the segment's rlog.
The SSD copier mirrors the file to the drive and keeps segments near events when it has to prune.

Detection runs at 10 Hz on the latest message of each high-rate service. That is coarse on purpose: the
event only has to point at the right moment; the rlog has every message for precise labeling.
"""
from __future__ import annotations

from collections.abc import Callable
import json
import os
from pathlib import Path
import signal
import threading
import time
import uuid
from dataclasses import dataclass, field

EVENTS_NAME = 'starpilot-events.jsonl'
ROTATE_BYTES = 5 * 1024 * 1024
RATE_HZ = 10.0

OVERRIDE_S = 0.5             # an override this long while engaged is an event
OVERRIDE_MIN_SPEED = 5.0     # m/s; parking-lot wheel turns are not interesting
HARD_BRAKE = -3.0            # m/s^2
HARD_BRAKE_S = 0.3
DISAGREE_LAT_ACCEL = 1.5     # m/s^2 between the model's and the driver's curvature at speed
DISAGREE_MIN_SPEED = 9.0     # m/s
DISAGREE_S = 1.0
FAULT_WINDOW_S = 1.0         # disabling events this recent explain a disengagement
COOLDOWN_S = {'steer_override': 5.0, 'gas_override': 5.0, 'hard_brake': 10.0, 'disagree': 30.0}


@dataclass
class Sample:
  """What the detector needs from one 10 Hz tick. Times are seconds on the monotonic clock."""
  t: float
  mono_ns: int = 0               # logMonoTime of the carState message, to find the moment in the rlog
  enabled: bool = False
  experimental: bool = False
  personality: str = ''
  v_ego: float = 0.0
  a_ego: float = 0.0
  brake: bool = False
  gas: bool = False
  steer: bool = False
  cancel: bool = False           # cruise cancel button seen since the last tick
  curvature: float = 0.0         # driven, from the vehicle model
  model_curvature: float | None = None
  lead: bool = False
  lead_distance: float | None = None  # m
  bookmark: bool = False
  events: list[tuple[str, str]] = field(default_factory=list)  # (event name, 'user' | 'soft' | 'immediate') seen since the last tick


class Detector:
  def __init__(self):
    self.prev_enabled = False
    self.engaged_since: float | None = None
    self.held: dict[str, float] = {}    # condition -> when it became true
    self.fired: dict[str, float] = {}   # kind -> last time it fired
    self.recent: list[tuple[float, str, str]] = []

  def _hold(self, name: str, active: bool, t: float, duration: float) -> bool:
    """True once when active has held for duration."""
    if not active:
      self.held.pop(name, None)
      return False
    start = self.held.setdefault(name, t)
    if t - start < duration:
      return False
    self.held[name] = float('inf')  # fire once per episode
    return True

  def _cooled(self, kind: str, t: float) -> bool:
    if t - self.fired.get(kind, float('-inf')) < COOLDOWN_S.get(kind, 0.0):
      return False
    self.fired[kind] = t
    return True

  def _event(self, s: Sample, kind: str, **extra) -> dict:
    return {'type': kind, 'mono_ns': s.mono_ns, 'v_ego': round(s.v_ego, 2), 'a_ego': round(s.a_ego, 2),
            'engaged': s.enabled or kind == 'disengage', 'experimental': s.experimental,
            'personality': s.personality, 'lead': s.lead,
            'lead_distance': None if s.lead_distance is None else round(s.lead_distance, 1), **extra}

  def _cause(self, s: Sample) -> str:
    faults = [n for t, n, kind in self.recent if kind in ('immediate', 'soft') and s.t - t <= FAULT_WINDOW_S]
    if faults:
      return 'fault:' + ','.join(sorted(set(faults)))
    if s.brake:
      return 'brake'
    if s.cancel:
      return 'cancel'
    if s.gas:
      return 'gas'
    user = [n for t, n, kind in self.recent if kind == 'user' and s.t - t <= FAULT_WINDOW_S]
    return 'user:' + ','.join(sorted(set(user))) if user else 'unknown'

  def update(self, s: Sample) -> list[dict]:
    out = []
    self.recent = [r for r in self.recent if s.t - r[0] <= FAULT_WINDOW_S] + [(s.t, n, k) for n, k in s.events]

    if s.enabled and not self.prev_enabled:
      self.engaged_since = s.t
    if self.prev_enabled and not s.enabled:
      engaged_s = s.t - self.engaged_since if self.engaged_since is not None else None
      out.append(self._event(s, 'disengage', cause=self._cause(s),
                             engaged_s=None if engaged_s is None else round(engaged_s, 1)))
      self.engaged_since = None
    self.prev_enabled = s.enabled

    moving = s.v_ego >= OVERRIDE_MIN_SPEED
    if self._hold('steer', s.enabled and s.steer and moving, s.t, OVERRIDE_S) and self._cooled('steer_override', s.t):
      out.append(self._event(s, 'steer_override'))
    if self._hold('gas', s.enabled and s.gas and moving, s.t, OVERRIDE_S) and self._cooled('gas_override', s.t):
      out.append(self._event(s, 'gas_override'))
    if self._hold('brake', s.a_ego <= HARD_BRAKE, s.t, HARD_BRAKE_S) and self._cooled('hard_brake', s.t):
      out.append(self._event(s, 'hard_brake', driver_brake=s.brake))

    gap = None
    if s.model_curvature is not None:
      gap = abs(s.model_curvature - s.curvature) * s.v_ego ** 2
    manual_disagree = not s.enabled and s.v_ego >= DISAGREE_MIN_SPEED and gap is not None and gap >= DISAGREE_LAT_ACCEL
    if self._hold('disagree', manual_disagree, s.t, DISAGREE_S) and self._cooled('disagree', s.t):
      assert gap is not None
      out.append(self._event(s, 'disagree', lat_accel_gap=round(gap, 2),
                             model_curvature=s.model_curvature, curvature=s.curvature))

    if s.bookmark:
      out.append(self._event(s, 'bookmark'))
    return out


class Journal:
  """Appends events to the jsonl file, tagged with the segment being recorded."""

  def __init__(self, log_root: Path, route: Callable[[], str | None],
               clock: Callable[[], float] = time.time):  # noqa: TID251  wall time of day, for people and file names
    self.log_root = log_root
    self.path = log_root.parent / EVENTS_NAME
    self.route = route
    self.clock = clock

  def segment(self) -> str | None:
    route = self.route()
    if not route:
      return None
    best = -1
    try:
      for entry in os.scandir(self.log_root):
        head, _, num = entry.name.rpartition('--')
        if head == route and num.isdigit():
          best = max(best, int(num))
    except FileNotFoundError:
      return None
    return f'{route}--{best}' if best >= 0 else None

  def write(self, events: list[dict]) -> None:
    if not events:
      return
    segment = self.segment()
    route = segment.rpartition('--')[0] if segment else self.route()
    try:
      if self.path.exists() and self.path.stat().st_size > ROTATE_BYTES:
        os.replace(self.path, self.path.with_name(EVENTS_NAME + '.1'))
      with open(self.path, 'a') as f:
        for event in events:
          f.write(json.dumps({'id': uuid.uuid4().hex, 'wall_time': round(self.clock(), 3), 'route': route,
                              'segment': segment, **event}, sort_keys=True) + '\n')
        f.flush()
        os.fsync(f.fileno())
    except OSError as e:
      _log('write failed', error=str(e))


def disable_kind(event) -> str:
  return 'immediate' if event.immediateDisable else 'soft' if event.softDisable else 'user' if event.userDisable else ''


def build_sample(msgs: dict, t: float, events: list[tuple[str, str]], cancel: bool, bookmark: bool) -> Sample:
  """One Sample from the latest message of each service (carState and selfdriveState are required)."""
  cs, ss = msgs['carState'], msgs['selfdriveState'].selfdriveState
  model, radar, controls = msgs.get('modelV2'), msgs.get('radarState'), msgs.get('controlsState')
  return Sample(
    t=t, mono_ns=cs.logMonoTime, enabled=ss.enabled, experimental=True,  # 1.0: Autospeed is always on
    personality=str(ss.personality), v_ego=cs.carState.vEgo, a_ego=cs.carState.aEgo,
    brake=cs.carState.brakePressed, gas=cs.carState.gasPressed, steer=cs.carState.steeringPressed, cancel=cancel,
    curvature=controls.controlsState.curvature if controls is not None else 0.0,
    model_curvature=model.modelV2.action.desiredCurvature if model is not None and controls is not None else None,
    lead=bool(radar is not None and radar.radarState.leadOne.present),
    lead_distance=radar.radarState.leadOne.dRel if radar is not None and radar.radarState.leadOne.present else None,
    bookmark=bookmark, events=events,
  )


def is_cancel(button) -> bool:
  return str(button.type) == 'cancel' and bool(button.pressed)


def is_star(button) -> bool:
  """The EV6 star button, which the car port reports as altButton2 (opendbc carstate WIND_STAR_BUTTON).

  It is read from carState here, not republished: msgq allows one publisher per service, the UI already owns
  bookmarkButton, and a second publisher makes the first one's next send raise and take its process down.
  """
  return str(button.type) == 'altButton2' and bool(button.pressed)


def _log(what: str, **kwargs) -> None:
  try:
    from openpilot.common.swaglog import cloudlog
    cloudlog.event('eventmarker', what=what, **kwargs)
  except Exception:
    pass


def main() -> None:
  import openpilot.cereal.messaging as messaging
  from openpilot.common.hardware.hw import Paths
  from openpilot.common.params import Params

  stop = threading.Event()
  signal.signal(signal.SIGTERM, lambda *_: stop.set())
  signal.signal(signal.SIGINT, lambda *_: stop.set())

  latest = {name: messaging.sub_sock(name, conflate=True)
            for name in ('carState', 'selfdriveState', 'controlsState', 'modelV2', 'radarState')}
  every = {name: messaging.sub_sock(name) for name in ('onroadEvents', 'userBookmark', 'bookmarkButton', 'carState')}
  msgs: dict = {}
  params = Params()
  route_cache: dict[str, object] = {'value': None, 'read': 0.0}

  def route() -> str | None:
    now = time.monotonic()
    if route_cache['value'] is None or now - float(route_cache['read']) > 5:  # type: ignore[arg-type]
      value = params.get('CurrentRoute')
      route_cache['value'] = value.decode() if isinstance(value, bytes) else value
      route_cache['read'] = now
    return route_cache['value']  # type: ignore[return-value]

  detector = Detector()
  journal = Journal(Path(Paths.log_root()), route)

  while not stop.wait(1.0 / RATE_HZ):
    for name, sock in latest.items():
      msg = messaging.recv_one_or_none(sock)
      if msg is not None:
        msgs[name] = msg
    if 'carState' not in msgs or 'selfdriveState' not in msgs:
      for sock in every.values():
        messaging.drain_sock(sock)
      continue

    events, cancel = [], False
    for msg in messaging.drain_sock(every['onroadEvents']):
      for e in msg.onroadEvents:
        kind = disable_kind(e)
        if kind:
          events.append((str(e.name), kind))
    bookmarks = messaging.drain_sock(every['userBookmark']) + messaging.drain_sock(every['bookmarkButton'])
    bookmark = bool(bookmarks)
    for msg in messaging.drain_sock(every['carState']):
      cancel |= any(is_cancel(b) for b in msg.carState.buttonEvents)
      bookmark |= any(is_star(b) for b in msg.carState.buttonEvents)

    sample = build_sample(msgs, time.monotonic(), events, cancel, bookmark)
    journal.write(detector.update(sample))


if __name__ == '__main__':
  main()
