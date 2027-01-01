"""openpilot's side of the EV6 raw steering test (opendbc's ev6_raw_steering.py): which test, room in the lane, screen, recording.

A test is chosen with the car on and openpilot not engaged. The choice lives in memory: card clears it when it starts and
stops, so a restart or a new drive is always without a test. Nothing is attached to the steering until one is chosen.

While one is chosen, every control step of a run is written to the recording in customReservedRawData0, next to what openpilot
always records: sendcan (what we asked for), the panda's echo of it on bus 129 (what went out) and the steering motor's answer.
"""
import json
import os
from pathlib import Path

import openpilot.cereal.messaging as messaging
from opendbc.car import structs
from opendbc.car.hyundai.ev6_raw_steering import RawSteering
from openpilot.common.params import Params
from openpilot.common.swaglog import cloudlog
from openpilot.selfdrive.car.ev6_experiments import raw_test_rival

START_BUTTON = structs.CarState.ButtonEvent.Type.altButton2  # the star button on the wheel
CHOICE = Path('/dev/shm/ev6_raw_steering')
SUITES = {'lot-strength': 'lot 1: strength', 'lot-size': 'lot 2: angle', 'lot-rate': 'lot 3: turning speed', 'lot-slow': 'lot 4: 6 mph',
          'lot-fast': 'lot 5: 15 mph', 'road-20': 'road 20 mph', 'road-30': 'road 30 mph', 'road-36': 'road 36 mph', 'road-46': 'road 46 mph',
          'road-56': 'road 56 mph', 'small-30': 'small angles 30 mph', 'small-46': 'small angles 46 mph',
          'full-30': 'full strength 30 mph', 'full-46': 'full strength 46 mph'}

HALF_WIDTH = 0.95     # m, half the EV6
ROOM_TO_START = 0.60  # m from the car's side to each line; a road test moves 0.45
ROOM_TO_GO_ON = 0.15
LINE_PROB = 0.5
MODEL_AGE = 30        # control steps without a model output


def choose(name: str | None) -> None:
  try:
    if name is None:
      CHOICE.unlink(missing_ok=True)
    else:
      part = CHOICE.with_suffix('.part')
      part.write_text(name)
      os.replace(part, CHOICE)
  except OSError:
    cloudlog.exception("ev6_raw_test: choice not saved")


def chosen() -> str | None:
  try:
    name = CHOICE.read_text()
  except (OSError, UnicodeDecodeError):
    return None
  return name if name in SUITES else None


def lane_room(model) -> float:
  """Meters from the car's side to the nearer lane line, or -1 when either line isn't seen well."""
  if len(model.laneLines) < 4 or len(model.laneLineProbs) < 4 or min(model.laneLineProbs[1], model.laneLineProbs[2]) < LINE_PROB:
    return -1.0
  left, right = model.laneLines[1].y, model.laneLines[2].y
  return min(-left[0], right[0]) - HALF_WIDTH if len(left) and len(right) else -1.0


class RawTestHost:
  def __init__(self, CI, params):
    self.lateral = CI.CC.wind_lateral
    self.params = params
    self.raw: RawSteering | None = None
    self.sm = self.pm = None
    self.frame = 0
    self.broken = False
    self.model_age = MODEL_AGE

  @classmethod
  def create(cls, CI) -> 'RawTestHost | None':
    choose(None)
    return cls(CI, Params()) if getattr(CI.CC, 'wind_lateral', None) is not None else None

  def before(self, CS, engaged: bool) -> None:
    self._guard(self._before, CS, engaged)

  def after(self) -> None:
    self._guard(self._after)

  def _guard(self, part, *args) -> None:
    """A mistake in here must never take the steering process down: the test goes away and openpilot's own steering stays."""
    if self.broken:
      return
    try:
      part(*args)
    except Exception:
      cloudlog.exception("ev6_raw_test: test removed")
      self.broken = True
      self.lateral.raw = None

  def _before(self, CS, engaged: bool) -> None:
    """Before the control step: take a new choice, the button, and the room in the lane."""
    self.frame += 1
    if self.frame % 50 == 0 and not engaged:
      self._take(chosen())
    if self.raw is None or self.raw.suite is None:
      return
    if any(b.type == START_BUTTON and b.pressed for b in CS.buttonEvents):
      self.raw.press()
    self.raw.blinker = bool(CS.leftBlinker or CS.rightBlinker)
    self.sm.update(0)
    self.model_age = 0 if self.sm.updated['modelV2'] else self.model_age + 1
    if self.model_age == 0:
      room = lane_room(self.sm['modelV2'])
      self.raw.lane_ready = room >= ROOM_TO_START
      # a line that fades during a run is not a reason to stop; one that comes close is
      self.raw.lane_clear = room >= ROOM_TO_GO_ON or room == -1.0
    elif self.model_age >= MODEL_AGE:
      self.raw.lane_ready = self.raw.lane_clear = False

  def _after(self) -> None:
    """After the control step: write down what it did, and tell the driver."""
    if self.raw is None or self.pm is None:
      return
    if self.raw.record:
      data = json.dumps(self.raw.record, separators=(',', ':')).encode()
      msg = messaging.new_message('customReservedRawData0', len(data), valid=True)
      msg.customReservedRawData0 = data
      self.pm.send('customReservedRawData0', msg)
    if self.frame % 5 == 0:
      alert = messaging.new_message('alertDebug', valid=True)
      alert.alertDebug.alertText1, alert.alertDebug.alertText2 = self.text()
      self.pm.send('alertDebug', alert)
      # never valid, so openpilot's own steering ignores it. selfdrived shows alertDebug because it exists
      self.pm.send('lateralManeuverPlan', messaging.new_message('lateralManeuverPlan'))

  @property
  def has_button(self) -> bool:
    return self.raw is not None and self.raw.suite is not None

  def _take(self, name: str | None) -> None:
    if name is not None and raw_test_rival(self.params) is not None:
      choose(None)
      name = None
    if name == (self.raw.suite_name if self.raw is not None else None):
      return
    if self.raw is None:
      self.raw = RawSteering(self.lateral.VM, self.lateral.params)
      self.sm = messaging.SubMaster(['modelV2'])
      self.pm = messaging.PubMaster(['customReservedRawData0', 'alertDebug', 'lateralManeuverPlan'])
    self.raw.arm(name)
    self.lateral.raw = self.raw if name is not None else None
    cloudlog.event("ev6_raw_test", suite=name)

  def text(self) -> tuple[str, str]:
    raw = self.raw
    assert raw is not None
    if raw.suite is None:
      return 'Steering test off', ''
    if raw.locked is not None:
      return 'Steering test ended', raw.locked
    if raw.test is None:
      return 'Steering test finished', SUITES[raw.suite_name or '']
    count = f'{raw.total - len(raw.queue) + 1} of {raw.total}'
    if raw.running:
      return f'Active {count}', raw.test.name
    if raw.ready_frames:
      return f'Hands light, starting {count}', raw.test.name
    result = f'Last: {raw.last_result}. ' if raw.last_result else ''
    if raw.waiting_for:
      return f'{count}: {raw.waiting_for}', result + raw.test.name
    if not raw.wanted:
      return f'{count}: press the star button', result + raw.test.name
    return f'{count}: wait', raw.test.name
