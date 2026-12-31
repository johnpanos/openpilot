"""The phone link: only paired phones get in, locks hold whatever the phone thinks, copies resume and stop for a drive."""
import dataclasses
import hashlib
import json
import os
import random
import socket
import ssl
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest.mock import patch

from openpilot.selfdrive.car import ev6_experiments
from openpilot.system.companion import settings_list
from openpilot.system.companion.companiond import Daemon
from openpilot.system.companion.drives import is_copied
from openpilot.system.companion.pairing import MAX_WRONG_CODES, PAIRING_S
from openpilot.system.companion.screen import read_status, request
from openpilot.system.companion.sim import PARKED, FileParams, make_drives
from openpilot.system.companion.state import CommaState, StateHolder, hold_reason
from openpilot.system.companion.tests.client import Phone

PARKED_STATE = CommaState(**PARKED)
DRIVING = dataclasses.replace(PARKED_STATE, started=True)
ENGAGED = dataclasses.replace(DRIVING, engaged=True)


class CompanionCase(unittest.TestCase):
  SCALE = 0.002

  def setUp(self):
    self._tmp = tempfile.TemporaryDirectory()
    self.addCleanup(self._tmp.cleanup)
    self.dir = Path(self._tmp.name)
    self.root = self.dir / 'realdata'
    self.root.mkdir()
    make_drives(self.root, 2, 2, self.SCALE)
    self.params = FileParams(self.dir / 'params')
    self.daemon = Daemon(self.params, self.root, self.dir / 'starpilot-events.jsonl', self.dir / 'keys', self.dir / 'runtime',
                         host='127.0.0.1', port=0, find_gateway=lambda: None, find_addresses=lambda: ['127.0.0.1'])
    self.addCleanup(self.daemon.close)
    self.daemon.step(PARKED_STATE)

  def open_pairing(self) -> str:
    request('pair', self.dir / 'runtime')
    self.daemon.step(PARKED_STATE)
    return read_status(self.dir / 'runtime')['pairing']['qr']

  def phone(self, name: str = 'phone', pair: bool = True) -> Phone:
    phone = Phone(self.dir / name, self.daemon.port)
    if pair:
      self.assertEqual(phone.pair(self.open_pairing())[0], 200)
    return phone

  def segments(self) -> list[str]:
    return sorted(p.name for p in self.root.iterdir())


class TestPairing(CompanionCase):
  def test_code_works_once(self):
    qr = self.open_pairing()
    first, second = self.phone('one', pair=False), self.phone('two', pair=False)
    self.assertEqual(first.pair(qr)[0], 200)
    self.assertEqual(second.pair(qr), (403, {'error': 'bad_code', 'message': 'That code is wrong or expired. Show a new one on the comma'}))
    self.assertEqual(first.call('GET', '/v1/status')[0], 200)
    self.assertRefusedByTls(second)

  def assertRefusedByTls(self, phone: Phone):
    with self.assertRaises((ssl.SSLError, ConnectionError)):
      phone.call('GET', '/v1/status')

  def test_wrong_codes_close_pairing(self):
    qr = self.open_pairing()
    phone = self.phone(pair=False)
    for _ in range(MAX_WRONG_CODES):
      self.assertEqual(phone.pair(qr, code='wrong')[0], 403)
    self.assertEqual(phone.pair(qr)[0], 403)

  def test_expired_code(self):
    qr = self.open_pairing()
    pairing = self.daemon.service.pairing
    pairing.clock = lambda: time.monotonic() + PAIRING_S + 1
    self.assertEqual(self.phone(pair=False).pair(qr)[0], 403)

  def test_no_code_open(self):
    phone = self.phone()
    self.assertEqual(phone.call('POST', '/v1/pair', {'code': '', 'name': 'x', 'certificate': ''})[0], 403)

  def test_not_while_driving(self):
    request('pair', self.dir / 'runtime')
    self.daemon.step(DRIVING)
    self.assertIsNone(read_status(self.dir / 'runtime')['pairing'])
    qr = self.open_pairing()
    self.daemon.step(DRIVING)
    self.assertEqual(self.phone(pair=False).pair(qr)[1]['error'], 'driving')

  def test_bad_certificate(self):
    qr = self.open_pairing()
    phone = self.phone(pair=False)
    code = qr.split(';c=')[1].split(';')[0]
    self.assertEqual(phone.call('POST', '/v1/pair', {'code': code, 'name': 'x', 'certificate': 'nonsense'}, with_certificate=False)[0], 400)

  def test_strangers(self):
    stranger = self.phone(pair=False)
    for method, path in (('GET', '/v1/status'), ('GET', '/v1/settings'), ('GET', '/v1/drives'), ('PUT', '/v1/settings/IsMetric')):
      self.assertEqual(stranger.call(method, path, with_certificate=False)[0], 401)
    self.assertRefusedByTls(stranger)

  def test_forget_cuts_open_connection(self):
    phone = self.phone()
    c = phone.connect()
    c.request('GET', '/v1/status')
    r = c.getresponse()
    r.read()
    self.assertEqual(r.status, 200)
    request(f'forget-{self.daemon.service.phones.list()[0]["id"]}', self.dir / 'runtime')
    self.daemon.step(PARKED_STATE)
    c.request('GET', '/v1/status')
    self.assertEqual(c.getresponse().status, 401)
    c.close()
    self.assertRefusedByTls(phone)

  def test_phones_and_keys_survive_a_restart(self):
    phone = self.phone()
    self.daemon.close()
    again = Daemon(self.params, self.root, self.dir / 'e', self.dir / 'keys', self.dir / 'runtime', host='127.0.0.1', port=0,
                   find_gateway=lambda: None)
    self.addCleanup(again.close)
    again.step(PARKED_STATE)
    phone.port = again.port
    self.assertEqual(phone.call('GET', '/v1/status')[0], 200)
    self.assertEqual(os.stat(self.dir / 'keys' / 'comma.pem').st_mode & 0o777, 0o600)

  def test_unpair(self):
    phone = self.phone()
    self.assertEqual(phone.call('POST', '/v1/unpair', {})[0], 200)
    self.assertRefusedByTls(phone)

  def test_silent_client_does_not_block_others(self):
    phone = self.phone()
    with socket.create_connection(('127.0.0.1', self.daemon.port)):
      self.assertEqual(phone.call('GET', '/v1/status')[0], 200)


class TestSettings(CompanionCase):
  def setUp(self):
    super().setUp()
    self.p = self.phone()

  def row(self, key: str) -> dict:
    return next(r for r in self.p.call('GET', '/v1/settings')[1]['rows'] if r['key'] == key)

  def put(self, key: str, value, seen):
    return self.p.call('PUT', f'/v1/settings/{key}', {'value': value, 'seen': seen})

  def test_change(self):
    status, body = self.put('IsLdwEnabled', True, False)
    self.assertEqual((status, body['row']['value']), (200, True))
    self.assertTrue(self.params.get_bool('IsLdwEnabled'))
    self.assertTrue((self.dir / 'runtime' / 'settings-changed').exists())

  def test_every_lock_is_checked_here(self):
    keys = (settings_list.NOT_ENGAGED, 'EV6CommandCap'), (settings_list.NOT_ENGAGED, 'RecordAudio'), (settings_list.ANY_TIME, 'IsMetric')
    for state in (PARKED_STATE, DRIVING, ENGAGED):
      ok = allowed_for(state)
      self.daemon.step(state)
      status, _ = self.put('JetlinkLink', 0, 0)
      self.assertEqual(status, 200 if settings_list.PARKED in ok else 423, state.driving)
      for lock, key in keys:
        before = self.params.get_bool(key)
        status, body = self.put(key, not before, before)
        self.assertEqual(status, 200 if lock in ok else 423, (state.driving, lock))
        self.assertEqual(self.params.get_bool(key), not before if lock in ok else before)
        if lock not in ok:
          self.assertEqual(body['error'], 'locked')

  def test_the_same_conditions_as_on_the_comma(self):
    """John, Dec 31: everything the comma can change, the phone can too. No sooner than the comma would."""
    for state, adb, ssh in ((ENGAGED, 423, 200), (DRIVING, 423, 200), (PARKED_STATE, 200, 200)):
      self.daemon.step(state)
      self.assertEqual(self.put('AdbEnabled', True, False)[0], adb, state.driving)
      self.assertEqual(self.put('SshEnabled', True, False)[0], ssh, state.driving)
      self.assertEqual(self.put('TestMode', 1, 0)[0], adb, state.driving)
      for key in ('AdbEnabled', 'SshEnabled', 'JoystickDebugMode'):
        self.params.put_bool(key, False)

  def test_one_test_mode_at_a_time(self):
    keys = [key for key, _, _ in settings_list.TEST_MODES]
    self.assertNotIn('home', self.row('TestMode'))
    seen = 0
    for value in (1, 2, 3, 0):
      self.assertEqual(self.put('TestMode', value, seen)[1]['row']['value'], value)
      self.assertEqual([self.params.get_bool(k) for k in keys], [value == i for i in (1, 2, 3)])
      self.assertEqual('home' in self.row('TestMode'), value > 0)
      seen = value
    self.assertEqual(self.put('TestMode', 4, 0)[0], 400)
    self.assertEqual(self.put('JoystickDebugMode', True, False)[0], 404)

  def test_the_gas_and_brake_test_needs_openpilot_on_gas_and_brakes(self):
    self.daemon.step(dataclasses.replace(PARKED_STATE, longitudinal=False))
    self.assertEqual(self.put('TestMode', 2, 0)[0], 423)
    self.assertFalse(self.params.get_bool('LongitudinalManeuverMode'))
    self.assertEqual(self.put('TestMode', 3, 0)[0], 200)

  def test_text(self):
    self.assertEqual(self.put('GsmApn', ' fast.t-mobile.com ', '')[1]['row']['value'], 'fast.t-mobile.com')
    self.assertEqual(self.put('GsmApn', '', 'fast.t-mobile.com')[0], 200)
    self.assertIsNone(self.params.get('GsmApn'))
    for bad in (1, True, 'x' * 101, 'a\nb'):
      self.assertEqual(self.put('GsmApn', bad, '')[0], 400, bad)

  def test_ssh_keys(self):
    for bad in ('../x', 'a b', '-a', 'a/b'):
      with patch.object(settings_list.urllib.request, 'urlopen', side_effect=AssertionError('asked')):
        self.assertEqual(self.put('GithubUsername', bad, '')[0], 400, bad)
    with patch.object(settings_list.urllib.request, 'urlopen') as web:
      web.return_value.__enter__.return_value.read.return_value = b''
      self.assertEqual(self.put('GithubUsername', 'nobody', '')[1]['error'], 'no_keys')
      self.assertIsNone(self.params.get('GithubUsername'))
      web.return_value.__enter__.return_value.read.return_value = b'ssh-ed25519 AAAA\n'
      self.assertEqual(self.put('GithubUsername', 'someone', '')[1]['row']['value'], 'someone')
      self.assertEqual(self.params.get('GithubSshKeys'), 'ssh-ed25519 AAAA')
    self.assertEqual(self.put('GithubUsername', '', 'someone')[0], 200)
    self.assertIsNone(self.params.get('GithubSshKeys'))
    self.assertNotIn('GithubSshKeys', str(self.p.call('GET', '/v1/settings')))

  def test_branches_and_updates(self):
    self.params.put('UpdaterAvailableBranches', 'one,two')
    self.params.put('UpdaterTargetBranch', 'two')
    self.assertEqual([o['value'] for o in self.row('UpdaterTargetBranch')['options']], ['two', 'one'])
    with patch.object(settings_list.subprocess, 'Popen') as run:
      self.assertEqual(self.put('UpdaterTargetBranch', 'one', 'two')[0], 200)
      self.assertIn('-SIGUSR1', run.call_args[0][0])
      self.assertEqual(self.put('UpdaterTargetBranch', 'three', 'one')[0], 400)
      self.assertEqual(self.put('DownloadUpdate', True, None)[0], 200)
      self.assertIn('-SIGHUP', run.call_args[0][0])

  def test_a_new_switch_on_a_page_appears_by_itself(self):
    with patch.object(settings_list, 'switches_on_pages', return_value=(('device', 'BrandNew', 'brand new', 'Does things.'),)):
      row = self.row('BrandNew')
      self.assertEqual((row['title'], row['section'], row['help'], row['type']), ('Brand new', 'device', 'Does things.', 'toggle'))

  def test_every_page_says_how_it_looks(self):
    sections = self.p.call('GET', '/v1/settings')[1]['sections']
    self.assertEqual(sections[0]['id'], 'experiments')
    self.assertTrue(all(s['icon'] for s in sections))

  def test_unknown_state_counts_as_engaged(self):
    self.daemon.holder = self.daemon.service.holder = StateHolder()
    self.assertEqual(self.put('RecordAudio', True, False)[0], 423)
    self.assertEqual(self.p.call('GET', '/v1/status')[1]['hold'], 'driving')

  def test_unlisted_keys_are_never_written(self):
    for key in ('SecOCKey', 'GithubSshKeys', 'EV6Nonsense', '..%2F..%2Fetc%2Fpasswd', 'AlphaLongitudinalEnabled'):
      self.assertEqual(self.put(key, True, False)[0], 404)
    self.assertEqual({p.name for p in (self.dir / 'params').iterdir()}, set())

  def test_bad_values(self):
    for key, value, seen in (('IsMetric', 1, False), ('IsMetric', 'true', False), ('LongitudinalPersonality', 3, 1), ('LongitudinalPersonality', True, 1),
                             ('InitialCruiseSpeedKph', 500, 25), ('InitialCruiseSpeedKph', 27, 25), ('DoReboot', False, None)):
      self.assertEqual(self.put(key, value, seen)[0], 400, (key, value))

  def test_changed_meanwhile(self):
    self.params.put_bool('IsMetric', True)
    self.assertEqual(self.put('IsMetric', True, False)[1]['error'], 'changed')

  def test_speed_in_shown_units(self):
    row = self.row('InitialCruiseSpeedKph')
    self.assertEqual((row['min'], row['max'], row['step'], row['unit'], row['value']), (25, 90, 5, 'mph', 25))
    self.assertEqual(self.put('InitialCruiseSpeedKph', 65, 25)[1]['row']['value'], 65)
    self.assertEqual(self.params.get('InitialCruiseSpeedKph'), 105)
    self.params.put_bool('IsMetric', True)
    self.assertEqual(self.row('InitialCruiseSpeedKph')['value'], 105)

  def test_pinned_setting(self):
    self.params.put_bool('RecordFrontLock', True)
    self.assertEqual(self.put('RecordFront', True, False)[0], 423)

  def test_restart_and_actions(self):
    self.put('RecordAudio', True, False)
    self.assertTrue(self.params.get_bool('OnroadCycleRequested'))
    self.params.put('LiveDelay', 'x')
    self.assertEqual(self.put('ResetCalibration', True, None)[0], 200)
    self.assertIsNone(self.params.get('LiveDelay'))
    self.assertEqual(self.put('DoReboot', True, None)[0], 200)
    self.assertTrue(self.params.get_bool('DoReboot'))

  def test_new_experiment_appears_by_itself(self):
    new = ev6_experiments.Experiment('EV6Brandnew', 'brand new', 'A test.')
    with patch.object(ev6_experiments, 'EXPERIMENTS', (*ev6_experiments.EXPERIMENTS, new)):
      row = self.row('EV6Brandnew')
      self.assertEqual((row['title'], row['section'], row['lock']), ('Brand new', 'experiments', 'not_engaged'))
      self.assertEqual(self.put('EV6Brandnew', True, False)[0], 200)


def allowed_for(state: CommaState) -> set[str]:
  allowed = {settings_list.ANY_TIME}
  if not (state.started and state.engaged):
    allowed.add(settings_list.NOT_ENGAGED)
  if not state.started:
    allowed.add(settings_list.PARKED)
  return allowed


class TestCopies(CompanionCase):
  SCALE = 0.02

  def setUp(self):
    super().setUp()
    self.p = self.phone()

  def fetch(self, seg: str, name: str, offset: int = 0, limit: int | None = None) -> tuple[int, bytes]:
    c = self.p.connect()
    try:
      c.request('GET', f'/v1/segments/{seg}/files/{name}', headers={'Range': f'bytes={offset}-'} if offset else {})
      r = c.getresponse()
      if limit is None:
        try:
          return r.status, r.read()
        except Exception as e:
          return r.status, getattr(e, 'partial', b'')
      out = b''
      while len(out) < limit:
        data = r.read(min(65536, limit - len(out)))
        if not data:
          break
        out += data
      return r.status, out
    finally:
      c.close()

  def test_listing(self):
    drives = self.p.call('GET', '/v1/drives')[1]['drives']
    self.assertEqual([len(d['segments']) for d in drives], [3, 2])  # newest first
    self.assertEqual(drives[1]['events'][0]['kind'], 'bookmark')
    self.assertAlmostEqual(drives[0]['end'] - drives[0]['start'], 180, delta=1)

  def test_fifty_cuts(self):
    rng = random.Random(7)
    seg = self.segments()[0]
    files = self.p.call('GET', f'/v1/segments/{seg}/files')[1]['files']
    big = next(f for f in files if f['name'] == 'fcamera.hevc')
    data = b''
    for _ in range(50):
      status, part = self.fetch(seg, big['name'], len(data), rng.randrange(1, big['size'] // 60))
      self.assertIn(status, (200, 206))
      data += part
    data += self.fetch(seg, big['name'], len(data))[1]
    self.assertEqual(hashlib.sha256(data).hexdigest(), big['sha256'])
    for f in files:
      self.assertEqual(hashlib.sha256((self.root / seg / f['name']).read_bytes()).hexdigest(), f['sha256'])

  def test_a_drive_cuts_a_copy_within_a_second(self):
    seg = self.segments()[0]
    (self.root / seg / 'big.bin').write_bytes(os.urandom(1 << 20) * 200)
    c = self.p.connect()
    c.request('GET', f'/v1/segments/{seg}/files/big.bin')
    r = c.getresponse()
    r.read(1 << 20)
    cut_at: list[float] = []

    def read_on():
      try:
        while r.read(1 << 16):
          time.sleep(0.005)  # slower than the comma sends
      except Exception:
        pass
      cut_at.append(time.monotonic())
    t = threading.Thread(target=read_on)
    t.start()
    time.sleep(0.2)
    self.daemon._next_status = 0
    self.daemon.step(PARKED_STATE)
    self.assertTrue(read_status(self.dir / 'runtime')['copying'])
    started = time.monotonic()
    self.daemon.step(DRIVING)
    self.assertFalse(read_status(self.dir / 'runtime')['copying'])
    while self.daemon.service.transfers._open and time.monotonic() - started < 5:
      time.sleep(0.01)
    self.assertLess(time.monotonic() - started, 1.0)
    t.join(10)
    self.assertTrue(cut_at)
    c.close()
    self.assertEqual(self.p.call('GET', f'/v1/segments/{seg}/files')[1]['error'], 'driving')
    self.assertEqual(self.fetch(seg, 'big.bin')[0], 503)
    self.daemon.step(PARKED_STATE)
    self.assertEqual(self.fetch(seg, 'qlog.zst')[0], 200)

  def test_holds(self):
    for change, reason in (({'voltage_mv': 11900}, 'low_battery'), ({'thermal': 'overheated'}, 'hot'), ({'memory_pct': 95}, 'low_memory'),
                           ({'started': True}, 'driving'), ({}, None)):
      self.assertEqual(hold_reason(dataclasses.replace(PARKED_STATE, **change)), reason)

  def test_recording_segment_is_held(self):
    seg = self.segments()[0]
    (self.root / seg / 'rlog.lock').touch()
    self.daemon.service._recording = (float('-inf'), False)
    self.assertEqual(self.p.call('GET', f'/v1/segments/{seg}/files')[1]['error'], 'recording')
    self.daemon.service.drives.clock = lambda: time.monotonic() + 31  # nothing written for 30 s: loggerd is gone
    self.daemon.service._recording = (float('-inf'), False)
    self.assertEqual(self.p.call('GET', f'/v1/segments/{seg}/files')[0], 200)

  def test_only_listed_names(self):
    seg = self.segments()[0]
    (self.dir / 'secret').write_text('no')
    os.symlink(self.dir / 'secret', self.root / seg / 'link')
    for s, f in ((seg, '..%2F..%2Fsecret'), (seg, 'link'), ('..', 'secret'), (seg, '.hidden'), ('%2E%2E', 'secret'), (seg, 'nope')):
      self.assertEqual(self.fetch(s, f)[0], 404, (s, f))
    self.assertEqual(self.fetch(seg, 'qlog.zst', 10**9)[0], 416)

  def test_copied_needs_every_right_checksum(self):
    seg = self.segments()[0]
    sums = {f['name']: f['sha256'] for f in self.p.call('GET', f'/v1/segments/{seg}/files')[1]['files']}
    path = f'/v1/segments/{seg}/copied'
    self.assertEqual(self.p.call('POST', path, {'files': {k: v for k, v in sums.items() if k != 'rlog.zst'}})[0], 409)
    self.assertEqual(self.p.call('POST', path, {'files': {**sums, 'rlog.zst': '0' * 64}})[0], 409)
    self.assertFalse(is_copied(self.root / seg))
    self.assertEqual(self.p.call('POST', path, {'files': sums})[0], 200)
    if not is_copied(self.root / seg):
      self.skipTest('no extended attributes here')
    self.assertTrue(self.p.call('GET', '/v1/drives')[1]['drives'][1]['segments'][0]['copied'])

  def test_events_stream(self):
    c = self.p.connect()
    c.request('GET', '/v1/events')
    r = c.getresponse()
    first = [json.loads(r.readline()) for _ in range(3)]
    self.assertEqual({e['type'] for e in first}, {'status', 'settings', 'drives'})
    self.assertEqual(first[0]['status']['state'], 'parked')
    self.daemon.step(ENGAGED)
    e = json.loads(r.readline())
    self.assertEqual((e['type'], e['status']['state'], e['status']['hold']), ('status', 'engaged', 'driving'))
    self.daemon._next_status = 0
    self.daemon.step(ENGAGED)
    self.assertTrue(read_status(self.dir / 'runtime')['phones'][0]['connected'])
    c.close()


if __name__ == '__main__':
  unittest.main()
