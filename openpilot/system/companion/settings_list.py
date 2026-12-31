"""Every setting the phone may see, in one list: its name, type, limits, help and lock rule.

The phone draws its pages from this list and asks for changes; the comma decides here, again, on every write. A key that
is not in the list is refused, never written. A new EV6 experiment appears by itself. A setting added to the comma's own
pages has to be added here too, or to NOT_SHARED: test_settings_list.py fails until it is.
"""
from __future__ import annotations

import threading
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol

from openpilot.selfdrive.car import ev6_experiments
from openpilot.system.companion.state import CommaState

ANY_TIME, NOT_ENGAGED, PARKED, COMMA_ONLY = 'any_time', 'not_engaged', 'parked', 'comma_only'
TOGGLE, CHOICE, NUMBER, ACTION, READONLY = 'toggle', 'choice', 'number', 'action', 'readonly'

SECTIONS = (('driving', 'Driving'), ('experiments', 'Experiments'), ('device', 'Device'), ('jetlink', 'Jetlink'),
            ('network', 'Network'), ('software', 'Software'), ('developer', 'Developer'))

KPH_TO_MPH = 0.621371192
SPEED_MIN_KPH, SPEED_MAX_KPH, SPEED_STEP = 40, 145, 5  # selfdrive/car/cruise.py; a test holds them equal

# On the comma's pages, and left there on purpose.
NOT_SHARED = {
  'GithubSshKeys': 'the keys themselves; the account name is shown',
  'DongleId': 'an identifier, nothing to set',
  'HardwareSerial': 'an identifier, nothing to set',
  'IsDriverViewEnabled': 'the live cabin camera, on the comma only',
}


class Store(Protocol):
  """The part of openpilot's Params used here."""
  def get(self, key: str) -> Any: ...
  def get_bool(self, key: str) -> bool: ...
  def put(self, key: str, value: Any, block: bool = False) -> None: ...
  def put_bool(self, key: str, value: bool, block: bool = False) -> None: ...
  def remove(self, key: str) -> None: ...


@dataclass(frozen=True)
class Setting:
  key: str
  section: str
  title: str
  help: str
  type: str
  lock: str
  options: tuple[tuple[int, str], ...] = ()
  restart: bool = False              # openpilot restarts its drive processes to pick it up
  confirm: str = ''                  # shown before turning it on, or before an action runs
  lock_key: str = ''                 # another setting that pins this one
  visible: Callable[[CommaState], bool] = lambda s: True
  read: Callable[[Store, CommaState], Any] | None = None
  run: Callable[[Store], None] | None = None
  write: Callable[[Store, Any], None] | None = None  # for a setting that is more than one saved key


def _toggle(key: str, section: str, title: str, help_: str, lock: str = ANY_TIME, **kw) -> Setting:
  return Setting(key, section, title, help_, TOGGLE, lock, **kw)


def _reset_calibration(p: Store) -> None:
  for key in ('CalibrationParams', 'LiveTorqueParameters', 'LiveParametersV2', 'LiveDelay'):
    p.remove(key)
  p.put_bool('OnroadCycleRequested', True, block=True)


def _version(name: str) -> Callable[[Store, CommaState], str]:
  return lambda p, s: s.versions.get(name, '')


def _model(name: str) -> Callable[[Store, CommaState], str]:
  return lambda p, s: str((s.model or {}).get(name) or ('unavailable' if name == 'phase' else ''))


def _not_release(s: CommaState) -> bool:
  return not s.release


def _experiments() -> tuple[Setting, ...]:
  """A switch each, except those that exclude each other: they are one choice, by the comma's own rules."""
  def choice(c: ev6_experiments.Choice) -> Setting:
    return Setting(c.key, 'experiments', c.title[:1].upper() + c.title[1:], c.description + ' Only one can be on.', CHOICE, NOT_ENGAGED,
                   options=((0, 'Off'), *((i, e.title[:1].upper() + e.title[1:]) for i, e in enumerate(c.options, 1))),
                   read=lambda p, s: ev6_experiments.chosen(c, p), write=lambda p, v: ev6_experiments.choose(c, v, p))
  grouped = [e for c in ev6_experiments.CHOICES for e in c.options]
  return (*(choice(c) for c in ev6_experiments.CHOICES),
          *(_toggle(e.key, 'experiments', e.title[:1].upper() + e.title[1:], e.description, NOT_ENGAGED)
            for e in ev6_experiments.EXPERIMENTS if e not in grouped))


def settings() -> tuple[Setting, ...]:
  return (
    Setting('LongitudinalPersonality', 'driving', 'Driving personality',
            'Standard is recommended. Aggressive follows closer, with firmer gas and braking. Relaxed follows at the same ' +
            'distance as Standard, with gentler acceleration.', CHOICE, ANY_TIME,
            options=((0, 'Aggressive'), (1, 'Standard'), (2, 'Relaxed')), visible=lambda s: s.longitudinal),
    Setting('InitialCruiseSpeedKph', 'driving', 'Initial max speed',
            'Max speed when engaging openpilot. If you are already driving faster, your current speed is used. Resume ' +
            'restores the previous max speed.', NUMBER, ANY_TIME, visible=lambda s: s.longitudinal and not s.pcm_cruise),
    _toggle('AlwaysOnDM', 'driving', 'Always-on driver monitor', 'Monitor the driver even when openpilot is not engaged.',
            lock_key='AlwaysOnDMLock'),
    _toggle('IsLdwEnabled', 'driving', 'Lane departure warnings',
            'Warn when you drift across a detected lane line. Only above 31 mph (50 km/h), with no turn signal.'),
    _toggle('OpenpilotEnabledToggle', 'driving', 'Enable openpilot',
            "Enable to use openpilot driver assistance. Disable to use your car's stock driver assistance.", NOT_ENGAGED,
            restart=True),

    *_experiments(),

    _toggle('IsMetric', 'device', 'Use metric units', 'Show speeds in km/h instead of mph.'),
    _toggle('RecordFront', 'device', 'Record and upload cabin camera',
            'Upload cabin camera data to help improve driver monitoring.', NOT_ENGAGED, restart=True, lock_key='RecordFrontLock'),
    _toggle('RecordAudio', 'device', 'Record and upload mic audio',
            'Record microphone audio while driving. Audio is included in dashcam videos in comma connect.', NOT_ENGAGED,
            restart=True),
    Setting('ResetCalibration', 'device', 'Reset calibration',
            'openpilot calibrates continuously; resetting is rarely needed. Resetting clears learned calibration.', ACTION,
            NOT_ENGAGED, confirm='Reset the learned calibration?', run=_reset_calibration),
    Setting('DoReboot', 'device', 'Reboot', 'Restart the comma.', ACTION, NOT_ENGAGED, confirm='Reboot the comma?',
            run=lambda p: p.put_bool('DoReboot', True, block=True)),
    Setting('DoShutdown', 'device', 'Power off', 'Turn the comma off. The phone cannot turn it on again.', ACTION, PARKED,
            confirm='Power off the comma? The phone cannot turn it on again.',
            run=lambda p: p.put_bool('DoShutdown', True, block=True)),

    Setting('JetlinkLink', 'jetlink', 'Jetlink',
            'Run the large driving model on a phone or a Jetson over the USB-C port. Takes effect on the next drive.', CHOICE,
            PARKED, options=((0, 'Off'), (1, 'USB'), (2, 'iPhone'))),
    Setting('JetlinkPhase', 'jetlink', 'Status', '', READONLY, COMMA_ONLY, read=_model('phase')),
    Setting('JetlinkModel', 'jetlink', 'Big model', 'The model is chosen on the Jetson or in its app.', READONLY, COMMA_ONLY,
            read=_model('name')),

    Setting('NetworkType', 'network', 'Connection', 'Networks are chosen on the comma.', READONLY, COMMA_ONLY,
            read=lambda p, s: {'wifi': 'Wi-Fi', 'none': 'None'}.get(s.network, s.network)),
    Setting('NetworkMetered', 'network', 'Metered', "On a phone's hotspot, the comma's own uploads use the phone's data plan.",
            READONLY, COMMA_ONLY, read=lambda p, s: 'Yes' if s.metered else 'No'),

    Setting('Version', 'software', 'Version', '', READONLY, COMMA_ONLY, read=_version('version')),
    Setting('GitBranch', 'software', 'Branch', 'Changed on the comma.', READONLY, COMMA_ONLY, read=_version('branch')),
    Setting('GitCommit', 'software', 'Commit', '', READONLY, COMMA_ONLY, read=_version('commit')),

    _toggle('AlphaLongitudinalEnabled', 'developer', 'Alpha longitudinal',
            'Use alpha openpilot longitudinal control instead of stock ACC.', NOT_ENGAGED, restart=True,
            confirm='Alpha longitudinal control may disable Automatic Emergency Braking (AEB). On this car, openpilot defaults ' +
                    "to the car's own cruise control. Switch to openpilot longitudinal control?",
            visible=lambda s: s.alpha_long_available and not s.release),
    _toggle('NavigationEnabled', 'developer', 'Navigation (alpha)',
            'Turn-by-turn navigation with a route map. Set a destination from comma connect.', visible=_not_release),
    _toggle('AdbEnabled', 'developer', 'ADB', 'Gives access to the comma over USB or the network.', COMMA_ONLY),
    _toggle('SshEnabled', 'developer', 'SSH', 'Gives access to the comma over the network.', COMMA_ONLY),
    Setting('GithubUsername', 'developer', 'SSH keys', "The GitHub account whose keys can sign in.", READONLY, COMMA_ONLY,
            read=lambda p, s: p.get('GithubUsername') or 'Not set'),
    _toggle('JoystickDebugMode', 'developer', 'Joystick debug mode', 'Moves the car from a joystick.', COMMA_ONLY, visible=_not_release),
    _toggle('LongitudinalManeuverMode', 'developer', 'Longitudinal maneuver mode', 'Runs gas and brake tests.', COMMA_ONLY,
            visible=_not_release),
    _toggle('LateralManeuverMode', 'developer', 'Lateral maneuver mode', 'Runs steering tests.', COMMA_ONLY, visible=_not_release),
    _toggle('ShowDebugInfo', 'developer', 'UI debug mode', 'Show touch locations and the UI frame rate.', COMMA_ONLY),
  )


class Refused(Exception):
  """A write the comma does not accept. code is stable, message is for people."""

  def __init__(self, status: int, code: str, message: str):
    super().__init__(message)
    self.status, self.code, self.message = status, code, message


LOCK_TEXT = {NOT_ENGAGED: 'Disengage openpilot to change this', PARKED: 'Change this with the car off',
             COMMA_ONLY: 'Change this on the comma'}


class Settings:
  def __init__(self, params: Store, changed_path: Path | None = None):
    self.params = params
    self.changed_path = changed_path  # touched after a write, so pages open on the comma read it again
    self._write_lock = threading.Lock()

  def _find(self, key: str, state: CommaState) -> Setting | None:
    return next((s for s in settings() if s.key == key and s.visible(state)), None)

  def _speed(self) -> tuple[float, str]:
    return (1.0, 'km/h') if self.params.get_bool('IsMetric') else (KPH_TO_MPH, 'mph')

  def _limits(self) -> tuple[int, int, int]:
    scale, _ = self._speed()
    low = round(SPEED_MIN_KPH * scale)
    return low, low + (round(SPEED_MAX_KPH * scale) - low) // SPEED_STEP * SPEED_STEP, SPEED_STEP

  def value(self, s: Setting, state: CommaState) -> Any:
    if s.read is not None:
      return s.read(self.params, state)
    if s.type == TOGGLE:
      return self.params.get_bool(s.key)
    if s.type == ACTION:
      return None
    raw = self.params.get(s.key)
    if s.type == NUMBER:
      low, high, step = self._limits()
      shown = (raw if raw is not None else SPEED_MIN_KPH) * self._speed()[0]
      return max(low, min(high, low + round((shown - low) / step) * step))
    default = {'LongitudinalPersonality': 1}.get(s.key, 0)
    return raw if raw is not None else default

  def locked(self, s: Setting, state: CommaState) -> str | None:
    """Why it can't be changed now, or None."""
    if s.lock == COMMA_ONLY:
      return LOCK_TEXT[COMMA_ONLY]
    if s.lock_key and self.params.get_bool(s.lock_key):
      return 'Locked on this comma'
    if (s.lock == PARKED and state.started) or (s.lock == NOT_ENGAGED and state.started and state.engaged):
      return LOCK_TEXT[s.lock]
    return None

  def row(self, s: Setting, state: CommaState) -> dict[str, Any]:
    reason = self.locked(s, state)
    row: dict[str, Any] = {'key': s.key, 'section': s.section, 'title': s.title, 'help': s.help, 'type': s.type,
                           'value': self.value(s, state), 'lock': s.lock, 'locked_reason': reason}
    if s.options:
      row['options'] = [{'value': v, 'label': label} for v, label in s.options]
    if s.type == NUMBER:
      row['min'], row['max'], row['step'] = self._limits()
      row['unit'] = self._speed()[1]
    if s.confirm:
      row['confirm'] = s.confirm
    if s.restart and state.started:
      row['note'] = 'Restarts openpilot'
    return row

  def rows(self, state: CommaState) -> dict[str, Any]:
    rows = [self.row(s, state) for s in settings() if s.visible(state)]
    used = {r['section'] for r in rows}
    return {'sections': [{'id': i, 'title': t} for i, t in SECTIONS if i in used], 'rows': rows}

  def _check_type(self, s: Setting, value: Any) -> None:
    if s.type == TOGGLE:
      ok = isinstance(value, bool)
    elif s.type == ACTION:
      ok = value is True
    elif isinstance(value, bool) or not isinstance(value, int):
      ok = False
    elif s.type == CHOICE:
      ok = value in [v for v, _ in s.options]
    else:
      low, high, step = self._limits()
      ok = low <= value <= high and (value - low) % step == 0
    if not ok:
      raise Refused(400, 'bad_value', 'The comma does not accept that value')

  def write(self, key: str, value: Any, seen: Any, get_state: Callable[[], CommaState]) -> dict[str, Any]:
    """Checks everything again with the state of this moment, writes, and returns the row as it is now."""
    with self._write_lock:
      state = get_state()
      s = self._find(key, state)
      if s is None:
        raise Refused(404, 'unknown_setting', 'This comma has no such setting')
      if s.type == READONLY:
        raise Refused(423, 'locked', LOCK_TEXT[COMMA_ONLY])
      reason = self.locked(s, state)
      if reason is not None:
        raise Refused(423, 'locked', reason)
      self._check_type(s, value)
      current = self.value(s, state)
      if s.type != ACTION and (seen != current or type(seen) is not type(current)):
        raise Refused(409, 'changed', 'This was changed on the comma in the meantime')
      if s.type == ACTION:
        assert s.run is not None
        s.run(self.params)
      elif value != current:
        if s.write is not None:
          s.write(self.params, value)
        elif s.type == TOGGLE:
          self.params.put_bool(key, value, block=True)
        elif s.type == NUMBER:
          self.params.put(key, round(value / self._speed()[0]), block=True)
        else:
          self.params.put(key, value, block=True)
        if s.restart:
          self.params.put_bool('OnroadCycleRequested', True, block=True)
      if self.changed_path is not None:
        try:
          self.changed_path.touch()
        except OSError:
          pass
      return self.row(s, get_state())
