"""The SSD copier streams recordings, never shows a cut copy as finished, and unmounts whenever the drive may be unplugged."""
import errno
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from openpilot.common.parameterized import parameterized
from openpilot.system.extstorage import extstorage
from openpilot.system.extstorage.extstorage import Drive, Inputs, Mirror, Service

SEG = '00000010--0123456789--{}'


class Clock:
  def __init__(self):
    self.t = 1000.0

  def __call__(self):
    return self.t


def record(src: Path, seg: str, files: dict[str, bytes], locked: bool = True) -> Path:
  path = src / seg
  path.mkdir(parents=True, exist_ok=True)
  for name, data in files.items():
    with open(path / name, 'ab') as f:
      f.write(data)
  if locked:
    (path / 'rlog.lock').touch()
  else:
    (path / 'rlog.lock').unlink(missing_ok=True)
  return path


def finish(src: Path, seg: str) -> None:
  (src / seg / 'rlog.lock').unlink(missing_ok=True)


class FakeDrive:
  def __init__(self, mount: Path):
    self.mount = mount
    self.plugged = True
    self.is_mounted = False
    self.fstype = 'ext4'
    self.busy = False
    self.attaches = 0
    self.checks = 0
    self.feature_set: set[str] = set()
    self.repairs = 0
    self.repair_rc = 1  # e2fsck: errors corrected

  def device(self):
    return '/dev/sda1' if self.plugged else None

  def probe(self, dev):
    return self.fstype, 'uuid-1'

  def count(self):
    return 1

  def link_mbps(self, dev):
    return 5000

  def mounted(self):
    return self.is_mounted

  def mount_dev(self):
    if not (self.is_mounted and self.plugged):
      raise OSError(errno.EIO, 'gone')
    return 42

  def check(self, dev):
    self.checks += 1
    return 0

  def features(self, dev):
    return set(self.feature_set)

  def repair(self, dev):
    self.repairs += 1
    if self.repair_rc < 4:
      self.feature_set -= {'orphan_present', 'orphan_file'}
    return self.repair_rc

  def attach(self, dev):
    self.attaches += 1
    self.is_mounted = True

  def detach(self, lazy=False):
    if self.busy and not lazy:
      return False
    self.is_mounted = False
    return True


def journal(src: Path, *segments: str) -> None:
  with open(src.parent / extstorage.EVENTS_NAME, 'a') as f:
    for seg in segments:
      f.write(json.dumps({'type': 'disengage', 'segment': seg}) + '\n')


class ExtStorageTest(unittest.TestCase):
  def setUp(self):
    tmp = tempfile.TemporaryDirectory()
    self.addCleanup(tmp.cleanup)
    self.tmp_path = Path(tmp.name)
    self.set_attr(Mirror, 'free_pct', lambda self: 50.0)  # a roomy drive for every test

  def set_attr(self, obj, name, value):
    patcher = patch.object(obj, name, value)
    patcher.start()
    self.addCleanup(patcher.stop)

  def dirs(self):
    src, root = self.tmp_path / 'realdata', self.tmp_path / 'ssd'
    src.mkdir()
    root.mkdir()
    return src, root

  def service(self):
    src, root = self.dirs()
    drive = FakeDrive(root)
    clock = Clock()
    return Service(drive, src, mirror_factory=lambda s, r, guard: Mirror(s, r, guard=guard, clock=clock), clock=clock), drive, src


  def test_a_recording_segment_is_streamed_and_only_named_once_complete(self):
    src, root = self.dirs()
    mirror = Mirror(src, root, clock=Clock())
    mirror.open()
    record(src, SEG.format(0), {'rlog.zst': b'a' * 100, 'fcamera.hevc': b'v' * 50})

    progress = mirror.step()
    assert progress.active == SEG.format(0) and progress.pending == []
    partial = root / 'realdata' / f'{SEG.format(0)}.partial'
    assert (partial / 'rlog.zst').read_bytes() == b'a' * 100
    assert not (root / 'realdata' / SEG.format(0)).exists()

    record(src, SEG.format(0), {'rlog.zst': b'b' * 30})
    mirror.step()
    assert (partial / 'rlog.zst').read_bytes() == b'a' * 100 + b'b' * 30

    finish(src, SEG.format(0))
    progress = mirror.step()
    final = root / 'realdata' / SEG.format(0)
    assert progress.completed == [SEG.format(0)] and not partial.exists()
    assert (final / 'rlog.zst').read_bytes() == b'a' * 100 + b'b' * 30
    assert (final / 'fcamera.hevc').read_bytes() == b'v' * 50
    assert not (final / 'rlog.lock').exists()
    assert (root / 'synced.txt').read_text() == SEG.format(0) + '\n'

  def test_a_copied_segment_is_never_copied_again_even_after_pruning(self):
    src, root = self.dirs()
    mirror = Mirror(src, root, clock=Clock())
    mirror.open()
    record(src, SEG.format(0), {'rlog.zst': b'x'}, locked=False)
    mirror.step()
    shutil.rmtree(root / 'realdata' / SEG.format(0))

    again = Mirror(src, root, clock=Clock())
    again.open()
    assert not again.has_work() and again.step().completed == []

  def test_stale_locks_from_a_crashed_logger_still_let_the_segment_finish(self):
    src, root = self.dirs()
    clock = Clock()
    mirror = Mirror(src, root, clock=clock)
    mirror.open()
    record(src, SEG.format(0), {'rlog.zst': b'x' * 10})
    assert mirror.step().active == SEG.format(0)
    clock.t += extstorage.STALE_S - 1
    assert mirror.step().active == SEG.format(0)
    clock.t += 2
    assert mirror.step().completed == [SEG.format(0)]

  def test_a_replaced_or_truncated_file_is_copied_again_from_the_start(self):
    src, root = self.dirs()
    mirror = Mirror(src, root, clock=Clock())
    mirror.open()
    path = record(src, SEG.format(0), {'rlog.zst': b'old-data'})
    mirror.step()
    (path / 'rlog.zst').write_bytes(b'new')
    finish(src, SEG.format(0))
    mirror.step()
    assert (root / 'realdata' / SEG.format(0) / 'rlog.zst').read_bytes() == b'new'

  def test_a_segment_the_comma_deletes_mid_copy_is_abandoned(self):
    src, root = self.dirs()
    mirror = Mirror(src, root, clock=Clock())
    mirror.open()
    path = record(src, SEG.format(0), {'rlog.zst': b'x' * 10})
    mirror.step()
    for f in path.iterdir():
      f.unlink()
    path.rmdir()
    progress = mirror.step()
    assert progress.active is None and not list((root / 'realdata').iterdir())

  def test_the_copy_budget_spreads_a_backlog_over_passes_oldest_first(self):
    src, root = self.dirs()
    mirror = Mirror(src, root, clock=Clock())
    mirror.open()
    for i in range(3):
      record(src, SEG.format(i), {'rlog.zst': b'x' * 100}, locked=False)
    first = mirror.step(budget=150)
    assert first.completed == [SEG.format(0)] and first.pending == [SEG.format(1), SEG.format(2)]
    assert not (root / 'realdata' / f'{SEG.format(2)}.partial').exists()
    assert first.behind_bytes == 50 + 100
    mirror.step(budget=150)
    assert mirror.step(budget=150).pending == []
    assert (root / 'synced.txt').read_text().split() == [SEG.format(i) for i in range(3)]

  def test_copies_cut_off_by_a_previous_mount_are_deleted_and_redone(self):
    src, root = self.dirs()
    mirror = Mirror(src, root, clock=Clock())
    mirror.open()
    record(src, SEG.format(0), {'rlog.zst': b'x' * 10})
    mirror.step()
    mirror.forget()
    finish(src, SEG.format(0))
    later = Mirror(src, root, clock=Clock())
    later.open()
    assert not (root / 'realdata' / f'{SEG.format(0)}.partial').exists()
    later.step()
    assert (root / 'realdata' / SEG.format(0) / 'rlog.zst').read_bytes() == b'x' * 10

  def test_writes_stop_when_the_drive_is_no_longer_mounted(self):
    src, root = self.dirs()
    ok = [True]
    mirror = Mirror(src, root, guard=lambda: ok[0], clock=Clock())
    mirror.open()
    record(src, SEG.format(0), {'rlog.zst': b'x'}, locked=False)
    ok[0] = False
    with self.assertRaises(extstorage.DriveGone):
      mirror.step()
    assert not (root / 'realdata' / SEG.format(0)).exists()

  def test_pruning_deletes_the_earliest_copied_and_keeps_bookmarks(self):
    src, root = self.dirs()
    mirror = Mirror(src, root, clock=Clock())
    mirror.open()
    for i in range(3):
      record(src, SEG.format(i), {'rlog.zst': b'x'}, locked=False)
    mirror.step()
    try:
      os.setxattr(root / 'realdata' / SEG.format(0), extstorage.PRESERVE_ATTR, extstorage.PRESERVE_VALUE)
    except OSError:
      self.skipTest('file system without user xattrs')
    free = iter([5.0, 5.0, 50.0])
    self.set_attr(mirror, 'free_pct', lambda: next(free))
    assert mirror.prune(10)
    assert sorted(p.name for p in (root / 'realdata').iterdir()) == [SEG.format(0), SEG.format(2)]
    self.set_attr(mirror, 'free_pct', lambda: 5.0)
    assert not mirror.prune(10)
    assert [p.name for p in (root / 'realdata').iterdir()] == [SEG.format(0)]

  def test_driving_streams_and_parking_unmounts_once_everything_is_copied(self):
    svc, drive, src = self.service()
    record(src, SEG.format(0), {'rlog.zst': b'x'})
    status = svc.tick(Inputs(onroad=True))
    assert status['state'] == 'up_to_date' and status['active_segment'] == SEG.format(0)
    assert drive.is_mounted and not status['safe_to_unplug'] and drive.checks == 0

    finish(src, SEG.format(0))
    status = svc.tick(Inputs(onroad=False))
    assert status['state'] == 'up_to_date' and drive.is_mounted
    status = svc.tick(Inputs(onroad=False))
    assert status['state'] == 'parked' and status['safe_to_unplug'] and not drive.is_mounted

  def test_a_parked_recording_mounts_copies_and_unmounts_again(self):
    svc, drive, src = self.service()
    svc.tick(Inputs())
    assert svc.tick(Inputs())['state'] == 'parked'
    record(src, SEG.format(0), {'rlog.zst': b'x'}, locked=False)
    assert svc.tick(Inputs())['state'] == 'up_to_date' and drive.checks == 2
    assert svc.tick(Inputs())['safe_to_unplug']

  def test_eject_holds_until_the_drive_is_unplugged_even_when_driving(self):
    svc, drive, _src = self.service()
    svc.tick(Inputs(onroad=True))
    status = svc.tick(Inputs(onroad=True, eject=True))
    assert status['state'] == 'ejected' and status['safe_to_unplug'] and not drive.is_mounted
    assert svc.tick(Inputs(onroad=True))['state'] == 'ejected'
    drive.plugged = False
    assert svc.tick(Inputs(onroad=True))['state'] == 'no_drive'
    drive.plugged = True
    assert svc.tick(Inputs(onroad=True))['state'] == 'up_to_date' and drive.is_mounted

  def test_an_eject_that_cannot_unmount_reports_busy_not_safe(self):
    svc, drive, _src = self.service()
    svc.tick(Inputs(onroad=True))
    drive.busy = True
    status = svc.tick(Inputs(onroad=True, eject=True))
    assert status['state'] == 'busy' and not status['safe_to_unplug']

  def test_unplugging_while_mounted_is_reported_until_the_drive_returns(self):
    svc, drive, _src = self.service()
    svc.tick(Inputs(onroad=True))
    drive.plugged = False
    status = svc.tick(Inputs(onroad=True))
    assert status['state'] == 'removed_unsafely' and not drive.is_mounted
    drive.plugged = True
    assert svc.tick(Inputs(onroad=True))['state'] == 'up_to_date'

  def test_low_car_battery_pauses_and_unmounts_only_when_parked(self):
    svc, drive, src = self.service()
    low = Inputs(voltage_mv=11900, cutoff_mv=11800)
    record(src, SEG.format(0), {'rlog.zst': b'x'})
    assert svc.tick(Inputs(onroad=True, voltage_mv=11900, cutoff_mv=11800))['state'] == 'up_to_date'
    status = svc.tick(low)
    assert status['state'] == 'low_battery' and status['safe_to_unplug'] and not drive.is_mounted

  def test_a_drive_that_is_not_ext4_is_never_mounted(self):
    svc, drive, _src = self.service()
    drive.fstype = 'exfat'
    status = svc.tick(Inputs(onroad=True))
    assert status['state'] == 'wrong_fs' and drive.attaches == 0

  def test_repeated_disconnects_warn_about_power(self):
    svc, drive, _src = self.service()
    for _ in range(extstorage.FLAP_COUNT):
      svc.tick(Inputs(onroad=True))
      drive.plugged = False
      svc.tick(Inputs(onroad=True))
      drive.plugged = True
    assert 'disconnecting' in svc.tick(Inputs(onroad=True))['warnings']

  def test_a_full_drive_of_bookmarks_is_reported(self):
    svc, _drive, _src = self.service()
    svc.tick(Inputs(onroad=True))
    self.set_attr(svc.mirror, 'prune', lambda *a: False)
    assert svc.tick(Inputs(onroad=True))['state'] == 'full'

  def test_status_round_trips_and_goes_stale(self):
    svc, _drive, _src = self.service()
    path = self.tmp_path / 'status.json'
    status = svc.tick(Inputs(onroad=True))
    status['monotonic'] = extstorage.time.monotonic()
    extstorage.write_status(status, path)
    assert extstorage.read_status(path)['state'] == 'up_to_date'
    status['monotonic'] -= 60
    extstorage.write_status(status, path)
    assert extstorage.read_status(path) is None

  def test_mountinfo_parsing_handles_escaped_paths(self):
    info = self.tmp_path / 'mountinfo'
    info.write_text('36 25 8:1 / /data/my\\040drive rw,noatime - ext4 /dev/sda1 rw\n')
    real_open = open
    patcher = patch('builtins.open', lambda p, *a, **k: real_open(info if p == '/proc/self/mountinfo' else p, *a, **k))
    patcher.start()
    self.addCleanup(patcher.stop)
    assert extstorage.mounted(Path('/data/my drive'))
    assert not extstorage.mounted(Path('/data/other'))

  def test_the_event_journal_is_mirrored_append_only_and_survives_rotation(self):
    src, root = self.dirs()
    mirror = Mirror(src, root, clock=Clock())
    mirror.open()
    journal(src, SEG.format(0))
    assert mirror.events_pending()
    mirror.step()
    assert not mirror.events_pending()
    with open(src.parent / extstorage.EVENTS_NAME, 'a') as f:
      f.write('{"partial": ')  # still being written: waits for the rest of the line
    journal(src)
    mirror.step()
    assert len((root / 'events.jsonl').read_text().splitlines()) == 1

    (src.parent / extstorage.EVENTS_NAME).rename(src.parent / 'rotated')
    journal(src, SEG.format(1))
    again = Mirror(src, root, clock=Clock())
    again.open()
    again.step()
    segments = [json.loads(line)['segment'] for line in (root / 'events.jsonl').read_text().splitlines()]
    assert segments == [SEG.format(0), SEG.format(1)]

  def test_parked_with_only_new_events_still_mounts_to_copy_them(self):
    svc, drive, src = self.service()
    svc.tick(Inputs())
    assert svc.tick(Inputs())['state'] == 'parked'
    journal(src, SEG.format(0))
    assert svc.tick(Inputs())['state'] == 'up_to_date' and drive.is_mounted
    assert svc.tick(Inputs())['state'] == 'parked'

  def test_pruning_deletes_segments_away_from_events_first(self):
    src, root = self.dirs()
    mirror = Mirror(src, root, clock=Clock())
    mirror.open()
    for i in range(5):
      record(src, SEG.format(i), {'rlog.zst': b'x'}, locked=False)
    journal(src, SEG.format(1))
    mirror.step()
    free = iter([5.0, 5.0, 5.0, 5.0, 50.0])
    self.set_attr(mirror, 'free_pct', lambda: next(free))
    assert mirror.prune(10)
    # 3 and 4 go first (no event nearby), then 0, the earliest of those next to the event
    assert sorted(p.name for p in (root / 'realdata').iterdir()) == [SEG.format(1), SEG.format(2)]

  def test_the_drive_is_found_among_usb_disks_without_udev(self):
    devices = self.tmp_path / 'devices'
    sys_block = self.tmp_path / 'class_block'
    sys_block.mkdir()
    for name, parent in (('sda12', 'platform/ufs/host0'), ('sdg', 'platform/xhci/usb4/4-1'), ('sdg1', 'platform/xhci/usb4/4-1/sdg')):
      (devices / parent / name).mkdir(parents=True)
      (sys_block / name).symlink_to(devices / parent / name)
    runs = []

    def blkid(*args, timeout=15):
      runs.append(args)
      out = 'DEVNAME=/dev/sdg\nPTTYPE=gpt\n\n' + 'DEVNAME=/dev/sdg1\nLABEL=commafour\nUUID=u\nTYPE=ext4\n'
      return extstorage.subprocess.CompletedProcess(args, 0, out, '')

    drive = extstorage.Drive(sys_block=sys_block, by_label=self.tmp_path / 'no-udev')
    self.set_attr(drive, '_run', blkid)
    assert drive.usb_devices() == ('/dev/sdg', '/dev/sdg1')
    assert drive.device() == '/dev/sdg1' and drive.count() == 1
    assert drive.device() == '/dev/sdg1' and len(runs) == 1  # no new USB devices, no new probe
    for name in ('sdg', 'sdg1'):
      (sys_block / name).unlink()
    assert drive.device() is None and len(runs) == 1

  def test_a_backlog_is_listed_once_and_copied_without_pausing_when_parked(self):
    svc, _drive, src = self.service()
    for i in range(10):
      record(src, SEG.format(i), {'rlog.zst': b'x' * 100}, locked=False)
    self.set_attr(extstorage, 'COPY_BUDGET', 150)
    self.set_attr(Mirror.step, '__defaults__', (150,))
    listed = []
    real = Mirror._source_files
    self.set_attr(Mirror, '_source_files', lambda self, seg: listed.append(seg.name) or real(self, seg))
    svc.tick(Inputs())
    assert svc.state == 'copying' and svc.pause() == 0.0
    first = len(listed)
    svc.tick(Inputs())
    assert len(listed) - first <= 2  # only the segments being copied, not the whole backlog again
    svc.tick(Inputs(onroad=True))
    assert svc.pause() == extstorage.BACKLOG_PAUSE_ONROAD_S
    while svc.state == 'copying':
      svc.tick(Inputs())
    assert svc.pause() >= 1.0

  def test_rate_and_time_left_are_measured_over_recent_passes(self):
    svc, _drive, src = self.service()
    for i in range(20):
      record(src, SEG.format(i), {'rlog.zst': b'x' * 100}, locked=False)
    self.set_attr(Mirror.step, '__defaults__', (150,))  # 150 bytes a pass, one pass a second
    rates = []
    for _ in range(8):
      status = svc.tick(Inputs())
      rates.append(status['rate_bps'])
      svc.clock.t += 1
    assert rates[:3] == [None, None, None]  # under RATE_MIN_SPAN_S of history
    assert rates[-1] == 150
    assert status['eta_s'] == round(status['behind_bytes'] / 150)
    while svc.state == 'copying':
      svc.tick(Inputs())
      svc.clock.t += 1
    assert svc.status()['rate_bps'] is None and svc.status()['eta_s'] is None  # only while copying

  def test_the_usb_link_speed_comes_from_the_usb_device_in_sysfs(self):
    usb = self.tmp_path / 'devices' / 'usb4' / '4-1'
    disk = usb / '4-1:1.0' / 'host1' / 'block' / 'sdg'
    (disk / 'sdg1').mkdir(parents=True)
    (usb / 'speed').write_text('5000\n')
    (usb / 'idVendor').write_text('0bda\n')
    sys_block = self.tmp_path / 'class_block'
    sys_block.mkdir()
    (sys_block / 'sdg1').symlink_to(disk / 'sdg1')
    drive = extstorage.Drive(sys_block=sys_block)
    assert drive.link_mbps('/dev/sdg1') == 5000
    assert drive.link_mbps('/dev/missing') is None

  def test_a_usb_2_link_is_flagged(self):
    svc, drive, _src = self.service()
    drive.link_mbps = lambda dev: 480
    assert 'slow_link' in svc.tick(Inputs(onroad=True))['warnings']

  @parameterized.expand([(False,), (True,)])
  def test_a_drive_left_dirty_by_a_desktop_is_repaired_before_mounting(self, onroad):
    # Kernel 4.9 refuses orphan_present read-write; the repair must run even while driving, where fsck is skipped.
    svc, drive, src = self.service()
    drive.feature_set = {'has_journal', 'orphan_file', 'orphan_present'}
    published = []
    svc.publish = published.append
    record(src, SEG.format(0), {'rlog.zst': b'x'})
    status = svc.tick(Inputs(onroad=onroad))
    assert drive.repairs == 1 and drive.is_mounted and status['state'] == 'up_to_date'
    assert [p['state'] for p in published] == ['repairing']
    assert 'orphan_file' not in drive.feature_set

  def test_a_clean_drive_is_never_repaired(self):
    svc, drive, _src = self.service()
    drive.feature_set = {'has_journal', 'extent', 'metadata_csum'}
    svc.tick(Inputs(onroad=True))
    assert drive.repairs == 0 and drive.is_mounted

  def test_a_failed_repair_is_reported_and_not_retried_until_replugged(self):
    svc, drive, _src = self.service()
    drive.feature_set = {'orphan_file', 'orphan_present'}
    drive.repair_rc = 8
    status = svc.tick(Inputs(onroad=True))
    assert status['state'] == 'error' and 'computer' in status['message'] and not drive.is_mounted
    svc.tick(Inputs(onroad=True))
    assert drive.repairs == 1
    drive.plugged = False
    svc.tick(Inputs(onroad=True))
    drive.plugged = True
    svc.tick(Inputs(onroad=True))
    assert drive.repairs == 2

  def test_drive_reads_features_and_repairs_with_e2fsck_then_tune2fs(self):
    calls = []
    header = 'Filesystem volume name:   commafour\nFilesystem features:      has_journal orphan_file orphan_present\n'

    def run(*args, timeout=15):
      calls.append(args)
      out = header if args[0] == 'dumpe2fs' else ''
      return subprocess.CompletedProcess(args, 1 if args[0] == 'e2fsck' else 0, stdout=out, stderr='')
    drive = Drive()
    self.set_attr(drive, '_run', run)
    assert drive.features('/dev/sdg1') == {'has_journal', 'orphan_file', 'orphan_present'}
    assert drive.repair('/dev/sdg1') == 1
    assert calls[1:] == [('e2fsck', '-fy', '/dev/sdg1'), ('tune2fs', '-O', '^orphan_file', '/dev/sdg1')]

    calls.clear()
    self.set_attr(drive, '_run', lambda *args, timeout=15: calls.append(args) or
                        subprocess.CompletedProcess(args, 8, stdout='', stderr=''))
    assert drive.repair('/dev/sdg1') == 8
    assert calls == [('e2fsck', '-fy', '/dev/sdg1')]  # never touch features of a file system e2fsck could not fix
