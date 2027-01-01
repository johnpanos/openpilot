"""One list of the EV6 experiments. Each is a saved setting, off by default, shown under settings > experiments.

A switch can change while the car is on, as long as openpilot is not engaged. card and plannerd follow the settings, but
take a new one only between two control steps without engagement (LiveSwitches), so nothing changes under an engaged drive.
Each says what it really uses: to the screen through a file in memory, and to the recording as an "ev6_experiments" line in
logMessage, at the start, at every change and twice a minute. initData has the settings of the start only. Bug fixes don't
belong here, and neither does anything that needs a different panda limit.

To add one: a line here, a key in params_keys.h, and the code that asks enabled().

Experiments that can't run together go in one Choice. The comma's page and the phone then show one setting with an Off, and
enabled() never says yes to two of them, wherever the settings came from.
"""
import json
import os
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

from openpilot.common.realtime import drop_realtime
from openpilot.common.swaglog import cloudlog
from opendbc.car.hyundai.ev6_experiments import SteeringExperiments


@dataclass(frozen=True)
class Experiment:
  key: str
  title: str
  description: str


# Uses the setting of the removed "stronger steering", so a comma that already has it needs no compile
WHEEL_CORRECTION = Experiment("EV6StrongSteering", "wheel sensor steering",
                              "Above 22 mph, checks the wheel's own angle sensor and slowly corrects the steering to match the driving model. " +
                              "Replaces the fixed boost. Pauses when it feels a hand. Never driven.")
# Uses the setting of the removed speed limit cap, for the same reason
HANDS_OFF_STRENGTH = Experiment("EV6SpeedLimit", "hands-off strength",
                                "Above 22 mph, slowly raises steering strength to 95% while no hand is on the wheel. " +
                                "With a hand on, the strength is as before. Never driven below 45 mph.")
COMMAND_CAP = Experiment("EV6CommandCap", "steering speed cap",
                         "Moves the wheel at most 220 degrees a second, in even steps. Aims to stop the brief steering dropouts in tight turns. Never driven.")
TORQUE_FILTER = Experiment("EV6TorqueFilter", "steering shake filter",
                           "Keeps sensor shake from weakening the steering below 45 mph. A light touch may take longer to register. Never driven.")
STEADY_STOPS = Experiment("EV6SteadyStops", "steadier stops",
                          "Brakes evenly to a stop the driving model has planned, with no car ahead. Never driven.")
LIMIT_START = Experiment("EV6LimitStart", "start at the speed limit",
                         "Engaging starts at the last speed limit the car's camera read, up to half a mile back. It can be faster than you " +
                         "are driving. The screen shows it first. Once engaged it does nothing. Resume keeps your earlier speed. Never driven.")
STAR_LIMIT = Experiment("EV6StarLimit", "star button sets the limit",
                        "While engaged, press the star button to set your speed to the last speed limit the car's camera read, up to half a mile " +
                        "back. It can speed the car up. With no limit seen, nothing changes. The button still bookmarks. Never driven.")

EXPERIMENTS = (COMMAND_CAP, TORQUE_FILTER, WHEEL_CORRECTION, HANDS_OFF_STRENGTH, STEADY_STOPS, LIMIT_START, STAR_LIMIT)


@dataclass(frozen=True)
class Choice:
  """Experiments of which at most one can be on, because the code or the car can't do two. Not for 'untested together'."""
  key: str     # its name for the phone; not a saved setting
  title: str
  description: str
  options: tuple[Experiment, ...]


# None of today's experiments excludes another: MAINTAINING.md has every pair
CHOICES: tuple[Choice, ...] = ()

# The raw steering test (ev6_raw_test.py) can't run with these: they send the same messages, or replace controlsd
RAW_TEST_RIVALS = (('JoystickDebugMode', 'joystick mode'), ('LateralManeuverMode', 'lateral maneuvers'),
                   ('LongitudinalManeuverMode', 'longitudinal maneuvers'))


def rivals(experiment: Experiment) -> tuple[Experiment, ...]:
  return tuple(o for c in CHOICES if experiment in c.options for o in c.options if o != experiment)


def enabled(experiment: Experiment, params) -> bool:
  """What a drive may use. If two that exclude each other are both saved as on, neither is: that is the driven behavior."""
  return params.get_bool(experiment.key) and not any(params.get_bool(r.key) for r in rivals(experiment))


def set_experiment(experiment: Experiment, on: bool, params) -> None:
  """Rivals go off first. A reader, or a power cut, in between finds the driven behavior and never two at once."""
  if on:
    for r in rivals(experiment):
      params.put_bool(r.key, False, block=True)
  params.put_bool(experiment.key, on, block=True)


def chosen(choice: Choice, params) -> int:
  """0 for off, else the option's place. Off when two are saved as on."""
  return next((i for i, e in enumerate(choice.options, 1) if enabled(e, params)), 0)


def choose(choice: Choice, option: int, params) -> None:
  if option:
    set_experiment(choice.options[option - 1], True, params)
  else:
    for e in choice.options:
      params.put_bool(e.key, False, block=True)


def raw_test_rival(params) -> str | None:
  return next((name for key, name in RAW_TEST_RIVALS if params.get_bool(key)), None)


def read_steering(params) -> SteeringExperiments:
  return SteeringExperiments(command_cap=enabled(COMMAND_CAP, params), wheel_correction=enabled(WHEEL_CORRECTION, params),
                             hands_off_strength=enabled(HANDS_OFF_STRENGTH, params), torque_filter=enabled(TORQUE_FILTER, params))


def steering_keys(on: SteeringExperiments) -> dict[str, bool]:
  return {COMMAND_CAP.key: on.command_cap, TORQUE_FILTER.key: on.torque_filter, WHEEL_CORRECTION.key: on.wheel_correction,
          HANDS_OFF_STRENGTH.key: on.hands_off_strength}


@dataclass(frozen=True)
class CardExperiments:
  """Everything card uses, so all of it changes in one step."""
  steering: SteeringExperiments = field(default_factory=SteeringExperiments)
  limit_start: bool = False
  star_limit: bool = False


def read_card(params) -> CardExperiments:
  return CardExperiments(read_steering(params), enabled(LIMIT_START, params), enabled(STAR_LIMIT, params))


def card_keys(on: CardExperiments) -> dict[str, bool]:
  return steering_keys(on.steering) | {LIMIT_START.key: on.limit_start, STAR_LIMIT.key: on.star_limit}


def apply_steering(CI, params) -> SteeringExperiments | None:
  """Gives the car port its steering experiments. Does nothing on a car or profile without the EV6 long steering."""
  return set_steering(CI, read_steering(params)) if getattr(CI.CC, 'wind_lateral', None) is not None else None


def set_steering(CI, on: SteeringExperiments) -> SteeringExperiments:
  CI.CC.wind_lateral.experiments = on
  return on


ACTIVE_DIR = Path('/dev/shm/ev6_experiments')
READ_S, SAY_S, LOG_S = 0.1, 1.0, 30.0
STALE_S = 5.0  # a process that has said nothing for this long is not running


class LiveSwitches[T]:
  """One driving process's experiments. A thread follows the settings and reports; the control loop only compares two values."""

  def __init__(self, process: str, active: T, read: Callable[[], T], keys: Callable[[T], dict[str, bool]], directory: Path = ACTIVE_DIR,
               clock: Callable[[], float] = time.monotonic, start_kph: Callable[[], float | None] = lambda: None):
    self.active = active  # only the control loop changes it
    self._wanted = active
    self._process, self._read, self._keys, self._clock = process, read, keys, clock
    self._path = directory / f'{process}.json'
    self._said: dict[str, bool] | None = None
    self._start_kph, self._said_start = start_kph, None
    self._say_at = self._log_at = float('-inf')

  def step(self, engaged: bool) -> bool:
    """Called by the control loop before each step. True when self.active is new; never while engaged."""
    wanted = self._wanted
    if engaged or wanted == self.active:
      return False
    self.active = wanted
    return True

  def follow(self) -> None:
    self._wanted = self._read()
    now, keys = self._clock(), self._keys(self.active)
    new, start = keys != self._said, self._start_kph()
    if new or start != self._said_start or now - self._say_at >= SAY_S:
      self._say_at = now
      try:
        self._path.parent.mkdir(exist_ok=True)
        part = self._path.with_suffix('.part')
        part.write_text(json.dumps({'t': now, 'active': keys, 'start_kph': start}))
        os.replace(part, self._path)
      except OSError:
        cloudlog.exception("ev6_experiments: the screen can't be told")
    if new or now - self._log_at >= LOG_S:
      self._log_at = now
      cloudlog.event("ev6_experiments", process=self._process, active=keys, changed=new and self._said is not None)
    self._said, self._said_start = keys, start

  def _run(self) -> None:
    drop_realtime()
    while True:
      try:
        self.follow()
      except Exception:
        cloudlog.exception("ev6_experiments")
      time.sleep(READ_S)

  def start(self) -> None:
    threading.Thread(target=self._run, name='ev6_experiments', daemon=True).start()


def read_active(directory: Path = ACTIVE_DIR, clock: Callable[[], float] = time.monotonic) -> dict[str, bool]:
  """What the driving processes really use now. Empty with the car off; without an experiment that this drive can't use."""
  active: dict[str, bool] = {}
  for process in ('card', 'plannerd'):
    try:
      said = json.loads((directory / f'{process}.json').read_text())
      if 0.0 <= clock() - said['t'] < STALE_S:
        active |= said['active']
    except (OSError, ValueError, KeyError, TypeError):
      pass
  return active


def read_start_kph(directory: Path = ACTIVE_DIR, clock: Callable[[], float] = time.monotonic) -> float | None:
  """The speed that engaging would start at now, from card itself, or None for the usual one."""
  try:
    said = json.loads((directory / 'card.json').read_text())
    return float(said['start_kph']) if said['active'].get(LIMIT_START.key) and 0.0 <= clock() - said['t'] < STALE_S else None
  except (OSError, ValueError, KeyError, TypeError, AttributeError):
    return None
