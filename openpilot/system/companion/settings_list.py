"""Every setting the phone may see, in one list: its name, type, limits, help and lock rule.

The phone draws its pages from this list and asks for changes; the comma decides here, again, on every write. A key that
is not in the list is refused, never written.

The app has no list of its own, so what is here is what it shows: pages, order, icons, words, groups and locks. Everything
the comma's own pages can change belongs here, under the same conditions as on the comma. New EV6 experiments and plain
switches on the comma's pages (BigParamControl) appear by themselves. Anything else added to those pages has to be added
here too, or to NOT_SHARED: test_settings_list.py fails until it is.
"""
from __future__ import annotations

import ast
import functools
import re
import subprocess
import threading
import urllib.error
import urllib.request
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol

from openpilot.selfdrive.car import ev6_experiments
from openpilot.system.companion.state import CommaState

ANY_TIME, NOT_ENGAGED, PARKED, COMMA_ONLY = 'any_time', 'not_engaged', 'parked', 'comma_only'
TOGGLE, CHOICE, NUMBER, TEXT, ACTION, READONLY = 'toggle', 'choice', 'number', 'text', 'action', 'readonly'

# In the app's order: what is changed most comes first. The icon is a name the app knows, or a plain one.
SECTIONS = (('experiments', 'Experiments', 'flask'), ('driving', 'Driving', 'car'), ('tests', 'Test modes', 'controller'),
            ('device', 'Device', 'tune'), ('network', 'Network', 'wifi'), ('jetlink', 'Jetlink', 'chip'),
            ('software', 'Software', 'update'), ('developer', 'Developer', 'code'))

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
  options: tuple[tuple, ...] | Callable[[Store], tuple[tuple, ...]] = ()  # (value, label) or (value, label, help)
  restart: bool = False              # openpilot restarts its drive processes to pick it up
  confirm: str = ''                  # shown before turning it on, or before an action runs
  lock_key: str = ''                 # another setting that pins this one
  visible: Callable[[CommaState], bool] = lambda s: True
  read: Callable[[Store, CommaState], Any] | None = None
  run: Callable[..., None] | None = None  # an action; with a text to go with it when it has input
  write: Callable[[Store, Any], None] | None = None  # for a setting that is more than one saved key
  input: dict[str, Any] | None = None  # for TEXT, or an ACTION that needs some: label, secret, min, max
  refuse: Callable[[Any, CommaState], str | None] = lambda value, s: None  # why this value can't be had now
  heading: str = ''                    # starts a group with this title
  home: Callable[[Store], str] | None = None  # said on the app's first page while it holds

  def choices(self, p: Store) -> tuple[tuple, ...]:
    return self.options(p) if callable(self.options) else self.options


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
                   options=((0, 'Off', 'None of these'), *((i, e.title[:1].upper() + e.title[1:], e.description) for i, e in enumerate(c.options, 1))),
                   read=lambda p, s: ev6_experiments.chosen(c, p), write=lambda p, v: ev6_experiments.choose(c, v, p))
  grouped = [e for c in ev6_experiments.CHOICES for e in c.options]
  return (*(choice(c) for c in ev6_experiments.CHOICES),
          *(_toggle(e.key, 'experiments', e.title[:1].upper() + e.title[1:], e.description, NOT_ENGAGED)
            for e in ev6_experiments.EXPERIMENTS if e not in grouped))


# At most one: joystickd and the maneuver daemons each replace the controls
TEST_MODES = (('JoystickDebugMode', 'Joystick', 'Steer, gas and brake from a controller plugged into the comma.'),
              ('LongitudinalManeuverMode', 'Gas and brake maneuvers', 'Runs a set list of speed-ups and stops.'),
              ('LateralManeuverMode', 'Steering maneuvers', 'Runs a set list of steering moves.'))


def _test_mode(p: Store) -> int:
  return next((i for i, (key, _, _) in enumerate(TEST_MODES, 1) if p.get_bool(key)), 0)


def _no_test_mode(value: Any, s: CommaState) -> str | None:
  """The comma's own page has the same condition."""
  needs_gas = value and TEST_MODES[value - 1][0] == 'LongitudinalManeuverMode' and not s.longitudinal
  return 'openpilot has to control gas and brakes for this test' if needs_gas else None


def _set_test_mode(p: Store, value: int) -> None:
  # the others off first, so two are never on
  for i, (key, _, _) in enumerate(TEST_MODES, 1):
    if i != value:
      p.put_bool(key, False, block=True)
  if value:
    p.put_bool(TEST_MODES[value - 1][0], True, block=True)


def _ssh_keys(p: Store, name: str) -> None:
  """As the comma's page: the public keys of a GitHub account may sign in. Empty takes them away."""
  if not name:
    p.remove('GithubUsername')
    p.remove('GithubSshKeys')
    return
  if not re.fullmatch(r'[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})', name):
    raise Refused(400, 'bad_value', 'That is not a GitHub account name')
  try:
    with urllib.request.urlopen(f'https://github.com/{name}.keys', timeout=8) as r:
      keys = r.read(100_000).decode().strip()
  except (urllib.error.URLError, TimeoutError, UnicodeDecodeError) as e:
    raise Refused(424, 'no_keys', f"No SSH keys found for '{name}'") from e
  if not keys:
    raise Refused(424, 'no_keys', f"No SSH keys found for '{name}'")
  p.put('GithubUsername', name, block=True)
  p.put('GithubSshKeys', keys, block=True)


def _apn(p: Store, apn: str) -> None:
  if apn.strip():
    p.put('GsmApn', apn.strip(), block=True)
  else:
    p.remove('GsmApn')


def _updater(sig: str) -> Callable[[Store], None]:
  """The comma's own buttons signal the updater in this way."""
  return lambda p: subprocess.Popen(['pkill', f'-{sig}', '-f', 'openpilot.system.updated.updated']) and None


def _update_state(p: Store, s: CommaState) -> str:
  state = p.get('UpdaterState') or ''
  if state and state != 'idle':
    return str(state)[:1].upper() + str(state)[1:]
  if int(p.get('UpdateFailedCount') or 0) > 0:
    return 'The last try failed'
  if p.get_bool('UpdateAvailable'):
    return f"Ready to install: {p.get('UpdaterNewDescription') or 'a new version'}"
  return 'Ready to download' if p.get_bool('UpdaterFetchAvailable') else 'Up to date'


def _branches(p: Store) -> tuple[tuple[str, str], ...]:
  names = [b for b in str(p.get('UpdaterAvailableBranches') or '').split(',') if b]
  now = p.get('UpdaterTargetBranch') or ''
  return tuple((b, b) for b in dict.fromkeys(([now] if now else []) + names))


def _set_branch(p: Store, branch: str) -> None:
  p.put('UpdaterTargetBranch', branch, block=True)
  _updater('SIGUSR1')(p)  # looks at it at once, as on the comma


PAGES = Path(__file__).parents[2] / 'selfdrive/ui/mici/layouts/settings'
PAGE_SECTION = {'driving': 'driving', 'experiments': 'experiments', 'jetlink': 'jetlink', 'developer': 'developer', 'device_layout': 'device',
                'network_layout': 'network', 'software': 'software'}


@functools.cache
def switches_on_pages() -> tuple[tuple[str, str, str, str], ...]:
  """(section, key, title, description) of every plain switch on the comma's own pages, read from their source."""
  found = []
  for page in sorted(PAGES.rglob('*.py')):
    if page.stem not in PAGE_SECTION:
      continue
    try:
      tree = ast.parse(page.read_text())
    except (OSError, SyntaxError):
      continue
    for call in ast.walk(tree):
      if not isinstance(call, ast.Call) or getattr(call.func, 'id', '') not in ('BigParamControl', 'BigCircleParamControl'):
        continue
      words = {k.arg: k.value for k in call.keywords}
      try:
        title = ast.literal_eval(words['title'] if 'title' in words else call.args[0])
        key = ast.literal_eval(call.args[1])
        about = ast.literal_eval(words['description']) if 'description' in words else ''
      except (ValueError, IndexError):
        continue
      if isinstance(title, str) and isinstance(key, str) and isinstance(about, str):
        found.append((PAGE_SECTION[page.stem], key, title.replace('\n', ' '), about))
  return tuple(found)


def settings() -> tuple[Setting, ...]:
  listed = _listed()
  known = {s.key for s in listed} | set(NOT_SHARED)
  # The careful lock: nobody has said here yet when it may change.
  return listed + tuple(_toggle(key, section, title[:1].upper() + title[1:], about, NOT_ENGAGED)
                        for section, key, title, about in switches_on_pages() if key not in known)


def _listed() -> tuple[Setting, ...]:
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
    Setting('DoUninstall', 'device', 'Uninstall openpilot', 'Removes openpilot, and this link with it.', ACTION, PARKED,
            confirm='Uninstall openpilot? The phone can no longer reach the comma afterwards.',
            run=lambda p: p.put_bool('DoUninstall', True, block=True)),
    Setting('DoShutdown', 'device', 'Power off', 'Turn the comma off. The phone cannot turn it on again.', ACTION, PARKED,
            confirm='Power off the comma? The phone cannot turn it on again.',
            run=lambda p: p.put_bool('DoShutdown', True, block=True)),

    Setting('JetlinkLink', 'jetlink', 'Jetlink',
            'Run the large driving model on a phone or a Jetson over the USB-C port. Takes effect on the next drive.', CHOICE,
            PARKED, options=((0, 'Off'), (1, 'USB'), (2, 'iPhone'))),
    Setting('JetlinkPhase', 'jetlink', 'Status', '', READONLY, COMMA_ONLY, read=_model('phase')),
    Setting('JetlinkModel', 'jetlink', 'Big model', 'The model is chosen on the Jetson or in its app.', READONLY, COMMA_ONLY,
            read=_model('name')),

    Setting('NetworkType', 'network', 'Connection', '', READONLY, COMMA_ONLY,
            read=lambda p, s: {'wifi': 'Wi-Fi', 'none': 'None'}.get(s.network, s.network)),
    Setting('NetworkMetered', 'network', 'Metered', "On a phone's hotspot, the comma's own uploads use the phone's data plan.",
            READONLY, COMMA_ONLY, read=lambda p, s: 'Yes' if s.metered else 'No'),
    _toggle('GsmRoaming', 'network', 'Roaming', 'Allow cellular data roaming.', heading='Cellular'),
    Setting('GsmApn', 'network', 'APN', 'The access point name your carrier needs. Empty is automatic.', TEXT, ANY_TIME,
            read=lambda p, s: p.get('GsmApn') or '', write=_apn, input={'label': 'APN', 'max': 100}),
    _toggle('GsmMetered', 'network', 'Cellular metered', 'Prevent large uploads over the cellular connection.'),

    Setting('Version', 'software', 'Version', '', READONLY, COMMA_ONLY, read=_version('version')),
    Setting('GitBranch', 'software', 'Branch', '', READONLY, COMMA_ONLY, read=_version('branch')),
    Setting('GitCommit', 'software', 'Commit', '', READONLY, COMMA_ONLY, read=_version('commit')),
    Setting('UpdateState', 'software', 'Update', '', READONLY, COMMA_ONLY, read=_update_state, heading='Updates'),
    Setting('CheckForUpdate', 'software', 'Check for update', '', ACTION, PARKED, confirm='Look for an update now?', run=_updater('SIGUSR1')),
    Setting('DownloadUpdate', 'software', 'Download update', '', ACTION, PARKED, confirm='Download the update now? Use Wi-Fi.', run=_updater('SIGHUP')),
    Setting('InstallUpdate', 'software', 'Install update', 'Restarts the comma. Without a downloaded update it only restarts.', ACTION, PARKED,
            confirm='Restart the comma and install the update?', run=lambda p: p.put_bool('DoReboot', True, block=True)),
    Setting('UpdaterTargetBranch', 'software', 'Target branch', 'The software the next update brings.', CHOICE, PARKED, options=_branches,
            read=lambda p, s: p.get('UpdaterTargetBranch') or '', write=_set_branch, visible=_not_release),

    _toggle('AlphaLongitudinalEnabled', 'developer', 'Alpha longitudinal',
            'Use alpha openpilot longitudinal control instead of stock ACC.', NOT_ENGAGED, restart=True,
            confirm='Alpha longitudinal control may disable Automatic Emergency Braking (AEB). On this car, openpilot defaults ' +
                    "to the car's own cruise control. Switch to openpilot longitudinal control?",
            visible=lambda s: s.alpha_long_available and not s.release),
    _toggle('NavigationEnabled', 'developer', 'Navigation (alpha)',
            'Turn-by-turn navigation with a route map. Set a destination from comma connect.', visible=_not_release),
    _toggle('AdbEnabled', 'developer', 'ADB', 'Gives access to the comma over USB or the network.', PARKED,
            confirm='Use ADB only on a network you trust. Turn it on?'),
    _toggle('SshEnabled', 'developer', 'SSH', 'Lets the accounts below sign in to the comma over the network.',
            confirm='Turn on SSH?'),
    Setting('GithubUsername', 'developer', 'SSH keys', 'The GitHub account whose keys can sign in. Only enter your own.', TEXT, ANY_TIME,
            read=lambda p, s: p.get('GithubUsername') or '', write=_ssh_keys, input={'label': 'GitHub account', 'max': 39}),
    _toggle('ShowDebugInfo', 'developer', 'UI debug mode', 'Show touch locations and the UI frame rate.'),

    Setting('TestMode', 'tests', 'Test', 'Only one at a time. It ends by itself after the drive, or when the comma restarts.', CHOICE, PARKED,
            options=((0, 'Off', 'openpilot drives as usual'), *((i, title, about) for i, (_, title, about) in enumerate(TEST_MODES, 1))),
            read=lambda p, s: _test_mode(p), write=_set_test_mode, refuse=_no_test_mode, visible=_not_release,
            confirm='The car then moves by the test, not by openpilot. Use an empty, closed place, and stay ready to take over.',
            home=lambda p: f'{TEST_MODES[_test_mode(p) - 1][1]} is on. Turn it off before a normal drive' if _test_mode(p) else ''),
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

  def lead(self, section: str, state: CommaState) -> dict[str, str] | None:
    """The state of a page in a few large words."""
    if section == 'tests':
      mode = _test_mode(self.params)
      if not mode:
        return {'title': 'Off', 'text': 'openpilot drives as usual.'}
      return {'title': TEST_MODES[mode - 1][1], 'text': 'This runs now.' if state.started else 'This runs the next time the car is on.', 'tone': 'warn'}
    return None

  def row(self, s: Setting, state: CommaState) -> dict[str, Any]:
    reason = self.locked(s, state)
    row: dict[str, Any] = {'key': s.key, 'section': s.section, 'title': s.title, 'help': s.help, 'type': s.type,
                           'value': self.value(s, state), 'lock': s.lock, 'locked_reason': reason}
    if s.type == CHOICE:
      row['options'] = [{'value': o[0], 'label': o[1], 'help': o[2] if len(o) > 2 else ''} for o in s.choices(self.params)]
    if s.input is not None:
      row['input'] = s.input
    if s.heading:
      row['heading'] = s.heading
    if s.home is not None and (said := s.home(self.params)):
      row['home'] = said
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
    sections = [{'id': i, 'title': t, 'icon': icon, 'lead': self.lead(i, state)} for i, t, icon in SECTIONS if i in used]
    return {'sections': sections, 'rows': rows}

  def _check_type(self, s: Setting, value: Any) -> None:
    if s.type == TOGGLE:
      ok = isinstance(value, bool)
    elif s.type == TEXT or (s.type == ACTION and s.input is not None):
      limits = s.input or {}
      ok = isinstance(value, str) and value.isprintable() and limits.get('min', 0) <= len(value) <= limits.get('max', 200)
    elif s.type == ACTION:
      ok = value is True
    elif s.type == CHOICE:
      ok = any(type(value) is type(o[0]) and value == o[0] for o in s.choices(self.params))
    elif isinstance(value, bool) or not isinstance(value, int):
      ok = False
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
      if (why := s.refuse(value, state)) is not None:
        raise Refused(423, 'locked', why)
      current = self.value(s, state)
      if s.type != ACTION and (seen != current or type(seen) is not type(current)):
        raise Refused(409, 'changed', 'This was changed on the comma in the meantime')
      if s.type == ACTION:
        assert s.run is not None
        s.run(self.params, value) if s.input is not None else s.run(self.params)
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
