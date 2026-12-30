"""Copies drive recordings to a USB SSD labeled "commafour" while they are being recorded.

Files loggerd is still writing are streamed: each pass appends whatever a source file grew by onto the
drive's copy, so the drive trails the recording by a few seconds. A segment is assembled on the drive
as <segment>.partial and renamed to its real name only when every file is complete and flushed, so a
cut-off copy never looks finished; leftover .partial directories are deleted at the next mount. The source
is hashed as it is copied; before the rename each copy's SHA-256 must match and the sums are written to the
segment's SHA256SUMS. Every step can be interrupted and redone: a restart at any point converges on the
same drive.

Parked with nothing to copy, a background check (scrub) re-reads the drive's copies from the SSD itself
and compares them with their SHA256SUMS, resuming where it stopped (scrub.json) and repeating monthly. A
bad copy still on the comma is deleted and copied again; one that is not is reported. Copies made before
checksums existed get their SHA256SUMS from the comma's copy while it still has one.

Copied segment names are appended to synced.txt on the drive. A listed segment is never copied again,
even after it is pruned. The event marker's journal is mirrored, append-only, to events.jsonl on the
drive. When the drive has less than MIN_FREE_PCT free, the segments copied earliest are deleted: first
those with no event in or next to them, then the rest, never bookmarked (preserved) ones.

Parked, the drive is unmounted as soon as nothing is left to copy, so it can be unplugged with the car
off. Eject unmounts it until it is unplugged. Copying also stops near the parked low-battery cutoff.

UI interface: status JSON at STATUS_PATH; create EJECT_PATH to request an eject.
"""
from __future__ import annotations

from collections import deque
from collections.abc import Callable
import ctypes
import errno
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import threading
import time
from dataclasses import dataclass, field
from typing import Any

from openpilot.system.companion.drives import mark_copied
from openpilot.system.extstorage.eventmarker import EVENTS_NAME

_LOCAL = r'(?:[a-f0-9]{8}--[a-f0-9]{10}|[0-9]{4}-[0-9]{2}-[0-9]{2}--[0-9]{2}-[0-9]{2}-[0-9]{2})'
_SEGMENT = re.compile(rf'(?:{_LOCAL}|[a-f0-9]{{16}}[|_]{_LOCAL})--(?:0|[1-9][0-9]{{0,5}})\Z')


def legacy_segment(name: str) -> bool:
  """A loggerd segment directory name."""
  return _SEGMENT.fullmatch(name) is not None

LABEL = 'commafour'
MOUNT = Path('/data/commafour')
STATUS_PATH = Path('/dev/shm/extstorage.json')
EJECT_PATH = Path('/dev/shm/extstorage-eject')
BY_LABEL = Path('/dev/disk/by-label')
SYS_BLOCK = Path('/sys/class/block')

FILESYSTEMS = frozenset({'ext4', 'ext3'})
# ext4 features newer desktop kernels add that the comma's kernel (4.9) cannot mount read-write; see Drive.repair.
INCOMPATIBLE_FEATURES = frozenset({'orphan_present', 'orphan_file'})
MIN_FREE_PCT = 10
BACKLOG_PAUSE_ONROAD_S = 0.25  # between backlog passes while driving; parked there is no pause
STALE_S = 30.0                  # a segment with lock files but no growth for this long was abandoned by loggerd
CHUNK = 1 << 20
COPY_BUDGET = 32 * 1024 * 1024  # bytes copied per pass, so a backlog never delays status updates or shutdown
LOW_BATTERY_MARGIN_MV = 200     # stop copying this far above the parked shutdown cutoff
RATE_WINDOW_S = 15.0           # copy rate is measured over this long
RATE_MIN_SPAN_S = 3.0          # and only reported once it covers this much
FAST_LINK_MBPS = 5000          # below this the drive is on a USB 2 link
FLAP_WINDOW_S = 600.0
FLAP_COUNT = 3                  # removals within FLAP_WINDOW_S that suggest the port can't power the drive
VOLTAGE_TAU_S = 45.0
STOCK_CUTOFF_MV = 11800
MAX_VERIFY_FAILURES = 3        # a segment whose copy fails its checksum this often is skipped until restart
SUMS_NAME = 'SHA256SUMS'        # per segment on the drive, `sha256sum -c` format
SCRUB_BUDGET = 64 * 1024 * 1024  # bytes re-read per parked check pass (about one segment)
SCRUB_REPEAT_S = 30 * 86400     # a finished check of the whole drive is repeated after this long
PRESERVE_ATTR = 'user.preserve'
PRESERVE_VALUE = b'1'

# States in which the drive is not mounted by us and may be unplugged.
UNMOUNTED_STATES = frozenset({'parked', 'ejected', 'low_battery', 'wrong_fs'})


def log(what: str, **kwargs) -> None:
  try:
    from openpilot.common.swaglog import cloudlog
    cloudlog.event("extstorage", what=what, **kwargs)
  except Exception:
    pass


class DriveGone(Exception):
  """The mount point no longer holds the drive we mounted; writing would land on internal storage."""


class CopyMismatch(Exception):
  """A finished copy's checksum differs from the source's."""


def sha256(path: Path) -> str:
  h = hashlib.sha256()
  with open(path, 'rb') as f:
    while chunk := f.read(1 << 20):
      h.update(chunk)
  return h.hexdigest()


def _fsync_path(path: Path, flags: int = os.O_RDONLY) -> None:
  fd = os.open(path, flags)
  try:
    os.fsync(fd)
  finally:
    os.close(fd)


@dataclass
class _Stream:
  inode: int
  copied: int = 0
  source_hash: Any = field(default_factory=hashlib.sha256)  # of exactly the bytes copied


@dataclass
class Progress:
  copied_bytes: int = 0
  pending: list[str] = field(default_factory=list)  # finished on the comma, not yet complete on the drive
  active: str | None = None                          # segment still being recorded
  behind_bytes: int = 0
  completed: list[str] = field(default_factory=list)
  lost: list[str] = field(default_factory=list)


def _sort_key(name: str) -> list[str]:
  # Same order as the uploader's get_directory_sort, without importing the uploader into the UI.
  return [s.rjust(10, '0') for s in name.rsplit('--', 1)]


def mounted(path: Path) -> bool:
  """Whether path is a mount point. Read from mountinfo: a yanked drive's dead mount can't be stat'ed."""
  target = str(path)
  try:
    with open('/proc/self/mountinfo') as f:
      for line in f:
        fields = line.split()
        if len(fields) > 4 and fields[4].encode().decode('unicode_escape') == target:
          return True
  except OSError:
    return os.path.ismount(path)
  return False


def _preserved(path: Path) -> bool:
  try:
    return os.getxattr(path, PRESERVE_ATTR) == PRESERVE_VALUE
  except OSError:
    return False


class Mirror:
  """Copies segments from src to root/realdata. Every write first checks guard()."""

  def __init__(self, src: Path, root: Path, guard: Callable[[], bool] = lambda: True,
               clock: Callable[[], float] = time.monotonic):
    self.src = src
    self.root = root
    self.dst = root / 'realdata'
    self.synced_path = root / 'synced.txt'
    self.events_src = src.parent / EVENTS_NAME
    self.events_dst = root / 'events.jsonl'
    self.events_state_path = root / 'events.offset'
    self._events_state: dict[str, int] = {'ino': 0, 'offset': 0, 'dst': 0}
    self._keep: tuple[int, set[str]] = (-1, set())
    self.scrub_state_path = root / 'scrub.json'
    self._scrub: dict[str, Any] = {'cursor': 0, 'finished_at': None, 'bad': [], 'unverifiable': 0}
    self.guard = guard
    self.clock = clock
    self.synced: list[str] = []
    self._synced_set: set[str] = set()
    self._streams: dict[tuple[str, str], _Stream] = {}
    self._growth: dict[str, tuple[int, float]] = {}  # segment -> (total source bytes, when it last changed)
    self._sizes: dict[str, int] = {}  # finished segment (no lock files) -> total bytes; they never change
    self._failures: dict[str, int] = {}  # segment -> checksum mismatches

  # --- drive bookkeeping

  def _check(self) -> None:
    if not self.guard():
      raise DriveGone()

  def open(self) -> None:
    """Load synced.txt and delete copies interrupted before this mount."""
    self._check()
    self.dst.mkdir(parents=True, exist_ok=True)
    self.synced_path.touch()
    raw = self.synced_path.read_bytes()
    if raw and not raw.endswith(b'\n'):
      # Torn by a crash mid-append. Drop the torn line rather than trust it: cut short, "...--12" could read
      # as "...--1". That segment is simply copied again.
      os.truncate(self.synced_path, raw.rfind(b'\n') + 1)
      _fsync_path(self.synced_path)
    self.synced = [line for line in self.synced_path.read_text().splitlines() if legacy_segment(line)]
    self._synced_set = set(self.synced)
    self._streams.clear()
    dst_size = self.events_dst.stat().st_size if self.events_dst.exists() else 0
    try:
      state = json.loads(self.events_state_path.read_text())
      # A state saved before 'dst' existed vouches for the whole file as it is.
      self._events_state = {'ino': int(state['ino']), 'offset': int(state['offset']), 'dst': int(state.get('dst', dst_size))}
    except FileNotFoundError:
      # No state yet: anything in the file is a first append that was interrupted. Save the starting point
      # before any append, so there always is one.
      self._events_state = {'ino': 0, 'offset': 0, 'dst': 0}
    except (OSError, ValueError, KeyError, TypeError):
      self._events_state = {'ino': 0, 'offset': 0, 'dst': dst_size}  # unreadable: keep what is there
    if dst_size > self._events_state['dst']:  # appended, then interrupted before the offset was saved: redo it
      os.truncate(self.events_dst, self._events_state['dst'])
    elif dst_size < self._events_state['dst']:  # edited by hand: keep what is there
      self._events_state['dst'] = dst_size
    self._save_events_state(self._events_state)
    try:
      state = json.loads(self.scrub_state_path.read_text())
      self._scrub = {'cursor': int(state['cursor']), 'finished_at': state.get('finished_at'),
                     'bad': [str(b) for b in state.get('bad', [])], 'unverifiable': int(state.get('unverifiable', 0))}
    except (OSError, ValueError, KeyError, TypeError):
      self._scrub = {'cursor': 0, 'finished_at': None, 'bad': [], 'unverifiable': 0}
    for entry in os.scandir(self.dst):
      if entry.name.endswith('.partial') and entry.is_dir(follow_symlinks=False):
        shutil.rmtree(entry.path, ignore_errors=True)

  def forget(self) -> None:
    """Drop in-progress copies after the drive is unmounted; they restart from zero at the next mount."""
    self._streams.clear()

  def _mark_synced(self, name: str) -> None:
    self._check()
    with open(self.synced_path, 'a') as f:
      f.write(name + '\n')
      f.flush()
      os.fsync(f.fileno())
    self.synced.append(name)
    self._synced_set.add(name)

  # --- source

  def unsynced(self) -> list[str]:
    try:
      names = [e.name for e in os.scandir(self.src)
               if legacy_segment(e.name) and e.name not in self._synced_set and e.is_dir(follow_symlinks=False) and
               self._failures.get(e.name, 0) < MAX_VERIFY_FAILURES]
    except FileNotFoundError:
      return []
    return sorted(names, key=_sort_key)

  def has_work(self) -> bool:
    return bool(self.unsynced()) or self.events_pending()

  # --- event journal

  def _events_source(self) -> os.stat_result | None:
    try:
      return os.stat(self.events_src)
    except FileNotFoundError:
      return None

  def events_pending(self) -> bool:
    st = self._events_source()
    return st is not None and (st.st_ino != self._events_state['ino'] or st.st_size != self._events_state['offset'])

  def sync_events(self) -> None:
    """Append whole new lines of the comma's journal to the drive's. A rotated journal starts over."""
    st = self._events_source()
    if st is None:
      return
    state = self._events_state
    if st.st_ino != state['ino'] or st.st_size < state['offset']:
      state = {**state, 'ino': st.st_ino, 'offset': 0}
    if st.st_size > state['offset']:
      with open(self.events_src, 'rb') as f:
        f.seek(state['offset'])
        data = f.read(st.st_size - state['offset'])
      data = data[:data.rfind(b'\n') + 1]  # a line still being written waits for the next pass
      if data:
        self._check()
        with open(self.events_dst, 'ab') as out:
          out.write(data)
          out.flush()
          os.fsync(out.fileno())
        state = {'ino': state['ino'], 'offset': state['offset'] + len(data), 'dst': state['dst'] + len(data)}
    if state != self._events_state:
      self._save_events_state(state)

  def _save_events_state(self, state: dict[str, int]) -> None:
    self._check()
    tmp = self.events_state_path.with_name('events.offset.tmp')
    with open(tmp, 'w') as f:
      f.write(json.dumps(state))
      f.flush()
      os.fsync(f.fileno())
    os.replace(tmp, self.events_state_path)
    self._events_state = state

  def keep(self) -> set[str]:
    """Segments with an event in them or next to them, from the drive's journal."""
    try:
      size = self.events_dst.stat().st_size
    except FileNotFoundError:
      return set()
    if size == self._keep[0]:
      return self._keep[1]
    keep: set[str] = set()
    with open(self.events_dst) as f:
      for line in f:
        try:
          segment = json.loads(line).get('segment')
        except (ValueError, AttributeError):
          continue
        route, _, num = (segment or '').rpartition('--')
        if route and num.isdigit():
          keep.update(f'{route}--{n}' for n in (int(num) - 1, int(num), int(num) + 1) if n >= 0)
    self._keep = (size, keep)
    return keep

  def _source_files(self, seg: Path) -> tuple[dict[str, os.stat_result], bool]:
    """Regular files of a segment and whether any lock file says loggerd is writing it."""
    files, locked = {}, False
    for entry in os.scandir(seg):
      if entry.name.endswith('.lock'):
        locked = True
      elif not entry.name.startswith('.') and entry.is_file(follow_symlinks=False):
        files[entry.name] = entry.stat(follow_symlinks=False)
    return files, locked

  def _recording(self, name: str, files: dict[str, os.stat_result], locked: bool) -> bool:
    # Growth is timed on our own monotonic clock: file times jump when the comma sets its clock mid-drive.
    total, now = sum(st.st_size for st in files.values()), self.clock()
    last = self._growth.get(name)
    if last is None or last[0] != total:
      self._growth[name] = (total, now)
      last = self._growth[name]
    return locked and now - last[1] < STALE_S

  # --- copying

  def _copy_file(self, seg: str, name: str, src_file: Path, st: os.stat_result, out_dir: Path, budget: int) -> int:
    key = (seg, name)
    stream = self._streams.get(key)
    out_path = out_dir / name
    if stream is None or stream.inode != st.st_ino or st.st_size < stream.copied:
      stream = self._streams[key] = _Stream(st.st_ino)  # new, replaced or truncated: start over
      self._check()
      with open(out_path, 'wb'):
        pass
    want = min(st.st_size - stream.copied, budget)
    if want <= 0:
      return 0
    self._check()
    # Copy through a buffer, hashing the source bytes on the way: reading the source again later to check the
    # copy costs a second, mostly uncached read of the comma's storage.
    in_fd = os.open(src_file, os.O_RDONLY)
    try:
      out_fd = os.open(out_path, os.O_WRONLY)
      try:
        done = 0
        while done < want:
          data = os.pread(in_fd, min(CHUNK, want - done), stream.copied + done)
          if not data:
            break
          view = memoryview(data)
          while view:
            n = os.pwrite(out_fd, view, stream.copied + done)
            view = view[n:]
            done += n
          stream.source_hash.update(data)
      finally:
        os.close(out_fd)
    finally:
      os.close(in_fd)
    stream.copied += done
    return done

  def _finish(self, name: str, files: dict[str, os.stat_result], out_dir: Path) -> None:
    for extra in set(os.listdir(out_dir)) - set(files):
      os.unlink(out_dir / extra)
    sums = []
    for file in sorted(files):
      _fsync_path(out_dir / file)
      digest = sha256(out_dir / file)  # just written, so normally from cache; the parked check reads the SSD
      if digest != self._streams[(name, file)].source_hash.hexdigest():
        raise CopyMismatch(f'{name}/{file}')
      sums.append(f'{digest}  {file}\n')
    self._check()
    with open(out_dir / SUMS_NAME, 'w') as f:
      f.writelines(sums)
      f.flush()
      os.fsync(f.fileno())
    final = self.dst / name
    self._check()
    if final.exists():
      shutil.rmtree(final)
    os.rename(out_dir, final)
    if _preserved(self.src / name):
      try:
        os.setxattr(final, PRESERVE_ATTR, PRESERVE_VALUE)
      except OSError:
        pass
    _fsync_path(self.dst, os.O_RDONLY | os.O_DIRECTORY)
    self._mark_synced(name)
    mark_copied(self.src / name)  # the deleter takes copied segments first
    for key in [k for k in self._streams if k[0] == name]:
      del self._streams[key]
    self._growth.pop(name, None)
    self._sizes.pop(name, None)

  def _abandon(self, name: str) -> None:
    shutil.rmtree(self.dst / f'{name}.partial', ignore_errors=True)
    for key in [k for k in self._streams if k[0] == name]:
      del self._streams[key]
    self._growth.pop(name, None)
    self._sizes.pop(name, None)

  def step(self, budget: int = COPY_BUDGET) -> Progress:
    """Copy up to budget bytes, oldest segment first, and finish every segment that is complete."""
    self._check()
    progress = Progress()
    self.sync_events()
    names = self.unsynced()
    for name in {seg for seg, _ in self._streams} - set(names):  # deleted from the comma since the last pass
      self._abandon(name)
      progress.lost.append(name)
    started = {seg for seg, _ in self._streams}
    for name in names:
      if progress.copied_bytes >= budget and name in self._sizes and name not in started:
        progress.pending.append(name)  # out of budget and known: count it without listing it again
        progress.behind_bytes += self._sizes[name]
        continue
      seg = self.src / name
      try:
        files, locked = self._source_files(seg)
      except FileNotFoundError:
        self._abandon(name)
        progress.lost.append(name)
        continue
      if not locked:
        self._sizes[name] = sum(st.st_size for st in files.values())
      recording = self._recording(name, files, locked)
      if recording:
        progress.active = name
      else:
        progress.pending.append(name)

      out_dir = self.dst / f'{name}.partial'
      if progress.copied_bytes >= budget and not out_dir.exists():  # out of budget: count it, start it next pass
        progress.behind_bytes += sum(st.st_size for st in files.values())
        continue
      self._check()
      out_dir.mkdir(exist_ok=True)
      try:
        for file, st in sorted(files.items()):
          if budget - progress.copied_bytes <= 0:
            break
          progress.copied_bytes += self._copy_file(name, file, seg / file, st, out_dir,
                                                   budget - progress.copied_bytes)
      except FileNotFoundError:
        if not seg.exists():  # the comma deleted it to free space
          self._abandon(name)
          progress.lost.append(name)
          progress.pending = [p for p in progress.pending if p != name]
          if progress.active == name:
            progress.active = None
          continue
        raise

      remaining = sum(st.st_size - self._streams.get((name, f), _Stream(st.st_ino)).copied
                      for f, st in files.items())
      complete = all((s := self._streams.get((name, f))) is not None and s.inode == st.st_ino and s.copied == st.st_size
                     for f, st in files.items())
      if not recording and complete:
        try:
          self._finish(name, files, out_dir)
        except CopyMismatch as e:
          self._abandon(name)
          self._failures[name] = self._failures.get(name, 0) + 1
          log('checksum mismatch, copying again', file=str(e), attempt=self._failures[name])
          progress.pending.remove(name)
          continue
        progress.completed.append(name)
        progress.pending.remove(name)
      else:
        progress.behind_bytes += remaining
    if progress.lost:
      log('segments deleted from the comma before they were copied', segments=progress.lost)
    return progress

  # --- parked check (scrub)

  def _save_scrub(self) -> None:
    self._check()
    tmp = self.scrub_state_path.with_name('scrub.json.tmp')
    with open(tmp, 'w') as f:
      f.write(json.dumps(self._scrub))
      f.flush()
      os.fsync(f.fileno())
    os.replace(tmp, self.scrub_state_path)

  def scrub_due(self, now: float) -> bool:
    """now is wall time (scrub.json outlives boots)."""
    if self._scrub['cursor'] < len(self.synced):
      return True
    finished = self._scrub['finished_at']
    return bool(self.synced) and finished is not None and now - float(finished) >= SCRUB_REPEAT_S

  def scrub_progress(self) -> dict[str, int]:
    return {'checked': min(self._scrub['cursor'], len(self.synced)), 'total': len(self.synced),
            'bad': len(self._scrub['bad']), 'unverifiable': self._scrub['unverifiable']}

  @staticmethod
  def _media_sha256(path: Path) -> str:
    """Hash what the drive holds, not what is cached: drop the file's cached pages first."""
    fd = os.open(path, os.O_RDONLY)
    try:
      os.posix_fadvise(fd, 0, 0, os.POSIX_FADV_DONTNEED)
    finally:
      os.close(fd)
    return sha256(path)

  def _unsync(self, name: str) -> None:
    """Forget a copy so it is made again: rewrite synced.txt without it."""
    self._check()
    self.synced = [s for s in self.synced if s != name]
    self._synced_set.discard(name)
    tmp = self.synced_path.with_name('synced.txt.tmp')
    with open(tmp, 'w') as f:
      f.writelines(s + '\n' for s in self.synced)
      f.flush()
      os.fsync(f.fileno())
    os.replace(tmp, self.synced_path)
    _fsync_path(self.root, os.O_RDONLY | os.O_DIRECTORY)

  def _scrub_segment(self, name: str) -> tuple[str, int]:
    """('ok' | 'bad' | 'unverifiable' | 'gone', bytes read) for one copied segment."""
    copy, source = self.dst / name, self.src / name
    if not copy.is_dir():
      return 'gone', 0  # pruned
    sums_path = copy / SUMS_NAME
    if sums_path.is_file():
      expected = {}
      for line in sums_path.read_text().splitlines():
        digest, _, file = line.partition('  ')
        expected[file] = digest
      read = 0
      for file, digest in expected.items():
        if not (copy / file).is_file() or self._media_sha256(copy / file) != digest:
          return 'bad', read
        read += (copy / file).stat().st_size
      return 'ok', read
    # Copied before checksums: check against the comma's copy while it has one, then record the sums.
    if not source.is_dir():
      return 'unverifiable', 0
    files = sorted(f.name for f in copy.iterdir() if f.is_file())
    source_files = sorted(f.name for f in source.iterdir() if f.is_file() and not f.name.endswith('.lock'))
    if files != source_files:
      return 'bad', 0
    sums, read = [], 0
    for file in files:
      digest = self._media_sha256(copy / file)
      if digest != sha256(source / file):
        return 'bad', read
      sums.append(f'{digest}  {file}\n')
      read += (copy / file).stat().st_size
    self._check()
    tmp = copy / (SUMS_NAME + '.tmp')
    with open(tmp, 'w') as f:
      f.writelines(sums)
      f.flush()
      os.fsync(f.fileno())
    os.replace(tmp, sums_path)
    return 'ok', read

  def scrub_step(self, now: float, budget: int = SCRUB_BUDGET) -> dict[str, int]:
    """Check copies against their sums until budget bytes are re-read; resumable at any point."""
    self._check()
    state = self._scrub
    if state['cursor'] >= len(self.synced):
      if not self.scrub_due(now):
        return self.scrub_progress()
      state.update(cursor=0, finished_at=None, bad=[], unverifiable=0)  # start a new pass
    read = 0
    while read < budget and state['cursor'] < len(self.synced):
      name = self.synced[state['cursor']]
      result, n = self._scrub_segment(name)
      read += n
      if result == 'bad' and (self.src / name).is_dir():
        log('copy failed its check, copying again', segment=name)
        self._check()
        shutil.rmtree(self.dst / name, ignore_errors=True)
        self._unsync(name)  # the entry at the cursor is gone, so the cursor stays
      else:
        if result == 'bad':
          log('copy failed its check and the comma no longer has it', segment=name)
          state['bad'].append(name)
        elif result == 'unverifiable':
          state['unverifiable'] += 1
        state['cursor'] += 1
      self._save_scrub()
    if state['cursor'] >= len(self.synced) and state['finished_at'] is None:
      state['finished_at'] = now
      self._save_scrub()
      log('drive check finished', **self.scrub_progress())
    return self.scrub_progress()

  # --- space

  def free_pct(self) -> float:
    st = os.statvfs(self.root)
    return 100.0 * st.f_bavail / st.f_blocks if st.f_blocks else 0.0

  def prune(self, min_free_pct: float = MIN_FREE_PCT) -> bool:
    """Delete the earliest-copied segments until min_free_pct is free, those near events last.

    False if only bookmarked segments are left."""
    if self.free_pct() >= min_free_pct:
      return True
    keep = self.keep()
    candidates = iter([s for s in self.synced if s not in keep] + [s for s in self.synced if s in keep])
    while self.free_pct() < min_free_pct:
      victim = next((s for s in candidates if (self.dst / s).is_dir() and not _preserved(self.dst / s)), None)
      if victim is None:
        return False
      self._check()
      shutil.rmtree(self.dst / victim)
      log('pruned', segment=victim)
    return True


class Drive:
  """The USB drive found by its file system label and mounted at mount. Only USB disks are considered."""

  def __init__(self, label: str = LABEL, mount: Path = MOUNT, sys_block: Path = SYS_BLOCK, by_label: Path = BY_LABEL):
    self.label = label
    self.mount = mount
    self.sys_block = sys_block
    self.by_label = by_label
    self._probed: tuple[tuple[str, ...], list[str]] = ((), [])  # USB block devices -> those with our label

  @staticmethod
  def _run(*args: str, timeout: float = 15) -> subprocess.CompletedProcess:
    return subprocess.run(['sudo', '-n', *args], capture_output=True, text=True, timeout=timeout)

  def usb_devices(self) -> tuple[str, ...]:
    """USB-attached disks and partitions, from sysfs (cheap; the comma runs no udev, so no by-label links)."""
    try:
      names = [e.name for e in os.scandir(self.sys_block)
               if e.name.startswith('sd') and '/usb' in os.path.realpath(e.path)]
    except OSError:
      return ()
    return tuple(sorted(f'/dev/{name}' for name in names))

  def labeled(self) -> list[str]:
    """Devices with our label; blkid runs only when the set of USB devices changes."""
    usb = self.usb_devices()
    if usb != self._probed[0]:
      found = []
      if usb:
        try:
          out = self._run('blkid', '-c', '/dev/null', '-o', 'export', *usb).stdout
        except subprocess.TimeoutExpired:
          return []  # probe again next pass
        for block in out.split('\n\n'):
          values = dict(line.split('=', 1) for line in block.splitlines() if '=' in line)
          if values.get('LABEL') == self.label and values.get('DEVNAME'):
            found.append(values['DEVNAME'])
      self._probed = (usb, found)
    return self._probed[1]

  def link_mbps(self, dev: str) -> int | None:
    """Negotiated USB speed of the device holding dev, from sysfs (480 = USB 2, 5000 = USB 3, ...)."""
    path = Path(os.path.realpath(self.sys_block / Path(dev).name))
    for parent in (path, *path.parents):
      if (parent / 'speed').is_file() and (parent / 'idVendor').is_file():
        try:
          return int(float((parent / 'speed').read_text().strip()))
        except (OSError, ValueError):
          return None
    return None

  def device(self) -> str | None:
    link = self.by_label / self.label
    if link.exists():  # where udev runs
      return os.path.realpath(link)
    found = self.labeled()
    return found[0] if found else None

  def probe(self, dev: str) -> tuple[str, str]:
    out = self._run('blkid', '-c', '/dev/null', '-o', 'export', dev).stdout
    values = dict(line.split('=', 1) for line in out.splitlines() if '=' in line)
    return values.get('TYPE', ''), values.get('UUID', '')

  def count(self) -> int:
    return len(self.labeled())

  def mounted(self) -> bool:
    return mounted(self.mount)

  def mount_dev(self) -> int:
    return os.stat(self.mount).st_dev

  def check(self, dev: str) -> int:
    try:
      return self._run('e2fsck', '-p', dev, timeout=300).returncode
    except subprocess.TimeoutExpired:
      return 8

  def features(self, dev: str) -> set[str]:
    """ext4 feature flags from the superblock (dumpe2fs -h reads only the header, so it is quick)."""
    try:
      out = self._run('dumpe2fs', '-h', dev, timeout=15).stdout
    except subprocess.TimeoutExpired:
      return set()
    for line in out.splitlines():
      if line.startswith('Filesystem features:'):
        return set(line.split(':', 1)[1].split())
    return set()

  def repair(self, dev: str) -> int:
    """Make a file system a newer kernel left behind mountable here: replay and check it, then drop orphan_file.

    A desktop kernel (5.15+) mounting the drive sets orphan_present, which kernel 4.9 refuses to mount
    read-write, and leaves it set if the drive is pulled without unmounting. e2fsck clears it; removing
    orphan_file makes the desktop fall back to the classic orphan list, so it cannot happen again.
    Returns the e2fsck exit code (>= 4 means it could not fix the file system).
    """
    try:
      rc = self._run('e2fsck', '-fy', dev, timeout=900).returncode
    except subprocess.TimeoutExpired:
      return 8
    if rc < 4:
      try:
        self._run('tune2fs', '-O', '^orphan_file', dev, timeout=60)
      except subprocess.TimeoutExpired:
        pass
    return rc

  def attach(self, dev: str) -> None:
    self._run('mkdir', '-p', str(self.mount)).check_returncode()
    self._run('mount', '-o', 'noatime,nosuid,nodev,noexec', dev, str(self.mount)).check_returncode()
    self._run('chown', f'{os.getuid()}:{os.getgid()}', str(self.mount)).check_returncode()

  def flush(self) -> None:
    try:
      fd = os.open(self.mount, os.O_RDONLY | os.O_DIRECTORY)
    except OSError:
      return
    try:
      if ctypes.CDLL(None, use_errno=True).syncfs(fd) != 0:
        os.sync()
    except (AttributeError, OSError):
      os.sync()
    finally:
      os.close(fd)

  def detach(self, lazy: bool = False) -> bool:
    if not self.mounted():
      return True
    if not lazy:
      self.flush()
    try:
      return self._run('umount', *(['-l'] if lazy else []), str(self.mount), timeout=5).returncode == 0
    except subprocess.TimeoutExpired:
      return False


@dataclass
class Inputs:
  onroad: bool = False
  voltage_mv: float | None = None  # low-passed car battery voltage
  cutoff_mv: float = STOCK_CUTOFF_MV
  eject: bool = False


class Service:
  def __init__(self, drive: Drive, src: Path, mirror_factory: Callable[..., Mirror] = Mirror,
               clock: Callable[[], float] = time.monotonic,
               wall: Callable[[], float] = time.time):  # noqa: TID251  the monthly check outlives boots
    self.drive = drive
    self.src = src
    self.mirror_factory = mirror_factory
    self.clock = clock
    self.wall = wall
    self.scrub: dict[str, int] | None = None
    self.mirror: Mirror | None = None
    self.uuid = ''
    self.fstype = ''
    self.present = False
    self.held = False       # ejected: stays unmounted until unplugged
    self.repair_tried = False  # feature repair runs once per plug-in
    self.publish: Callable[[dict], None] = lambda _status: None  # status out during long blocking steps
    self.unsafe = False     # unplugged while mounted
    self.duplicate = False
    self.removals: deque[float] = deque(maxlen=FLAP_COUNT)
    self.mounted_dev: int | None = None
    self.last_copy: float | None = None
    self.link_mbps: int | None = None
    self._copied_total = 0
    self._rate_samples: deque[tuple[float, int]] = deque()  # (time, total bytes copied) over RATE_WINDOW_S
    self.space: tuple[int, int] | None = None  # free, total bytes
    self.progress = Progress()
    self.state = 'no_drive'
    self.message = ''
    self.onroad = False

  # --- mounting

  def _guard(self) -> bool:
    try:
      return self.drive.mounted() and self.drive.mount_dev() == self.mounted_dev
    except OSError:
      return False

  def _repair_if_needed(self, dev: str) -> bool:
    """Repair features this kernel cannot mount (see Drive.repair), once per plug-in. False if the drive is unusable."""
    if self.repair_tried:
      return True
    found = self.drive.features(dev) & INCOMPATIBLE_FEATURES
    if not found:
      return True
    self.repair_tried = True
    self._set('repairing', 'Repairing the drive after it was used on another computer')
    log('repairing', features=sorted(found))
    self.publish(self.status())
    rc = self.drive.repair(dev)
    left = self.drive.features(dev) & INCOMPATIBLE_FEATURES
    log('repaired', rc=rc, left=sorted(left))
    if rc >= 4 or 'orphan_present' in left:
      self._set('error', 'The drive needs a repair on a computer (e2fsck)')
      return False
    return True

  def _attach(self, dev: str, onroad: bool) -> bool:
    if not self._repair_if_needed(dev):
      return False
    if not onroad:  # repairs can take minutes; while driving the kernel's journal replay is enough
      rc = self.drive.check(dev)
      if rc >= 4:
        self._set('error', 'The file system check found errors it could not fix')
        log('fsck failed', rc=rc)
        return False
    try:
      self.drive.attach(dev)
      self.mounted_dev = self.drive.mount_dev()
      if self.mirror is None or self.mirror.root != self.drive.mount:
        self.mirror = self.mirror_factory(self.src, self.drive.mount, guard=self._guard)
      self.mirror.open()
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired, OSError, DriveGone) as e:
      log('mount failed', error=str(e))
      self.drive.detach(lazy=True)
      self.mounted_dev = None
      self._set('error', 'Could not mount the drive')
      return False
    log('mounted', device=dev)
    return True

  def _detach(self, lazy: bool = False) -> bool:
    if self.mirror is not None:
      self.mirror.forget()
    if self.drive.mounted():
      self._update_space()
    ok = self.drive.detach(lazy=lazy)
    if ok:
      self.mounted_dev = None
      self.progress = Progress()
      self._rate_samples.clear()
    return ok

  def _update_space(self) -> None:
    try:
      st = os.statvfs(self.drive.mount)
      self.space = (st.f_bavail * st.f_frsize, st.f_blocks * st.f_frsize)
    except OSError:
      pass

  def _set(self, state: str, message: str = '') -> None:
    if state != self.state:
      log('state', state=state, message=message)
    self.state, self.message = state, message

  # --- one pass

  def tick(self, inputs: Inputs) -> dict:
    now = self.clock()
    self.onroad = inputs.onroad
    dev = self.drive.device()
    if dev is None:
      if self.present:
        self.removals.append(now)
        if self.mounted_dev is not None or self.drive.mounted():
          self.unsafe = True
          self._detach(lazy=True)
          self.mounted_dev = None
      self.present = self.held = False
      self.mirror = None
      self._set('removed_unsafely' if self.unsafe else 'no_drive',
                'The drive was unplugged without ejecting' if self.unsafe else '')
      return self.status()

    if not self.present:
      self.present, self.unsafe = True, False
      self.repair_tried = False
      self.fstype, uuid = self.drive.probe(dev)
      if uuid != self.uuid:
        self.mirror = None
      self.uuid = uuid
      self.duplicate = self.drive.count() > 1
      self.space = None
      self.link_mbps = self.drive.link_mbps(dev)

    if self.fstype not in FILESYSTEMS:
      self._set('wrong_fs', f'Format the drive as ext4 (it is {self.fstype or "unformatted"})')
      return self.status()

    if inputs.eject and not self.held:
      self._set('ejecting')
      if not self._detach():
        self._set('busy', 'The drive is in use and could not be unmounted')
        return self.status()
      self.held = True
      log('ejected')
    if self.held:
      self._set('ejected')
      return self.status()

    if not inputs.onroad and inputs.voltage_mv is not None and inputs.voltage_mv < inputs.cutoff_mv + LOW_BATTERY_MARGIN_MV:
      if self._detach():
        self._set('low_battery', 'Paused to save the car battery')
      else:
        self._set('busy', 'The drive is in use and could not be unmounted')
      return self.status()

    need = (inputs.onroad or self.mirror is None or self.mirror.has_work() or
            self.mirror.scrub_due(self.wall()))
    if not need:
      if self.drive.mounted() and not self._detach():
        self._set('busy', 'The drive is in use and could not be unmounted')
      else:
        self._set('parked')
      return self.status()

    if not self._guard():
      if self.drive.mounted():  # mounted by someone else or left over: start clean
        self.drive.detach()
      if not self._attach(dev, inputs.onroad):
        return self.status()

    assert self.mirror is not None
    full = checking = False
    try:
      self.progress = self.mirror.step()
      self._sample_rate(now, self.progress.copied_bytes)
      if self.progress.completed:
        self.last_copy = self.clock()  # monotonic, like the status timestamp
      full = not self.mirror.prune()
      self.scrub = self.mirror.scrub_progress()
      checking = (not inputs.onroad and not self.progress.pending and self.progress.active is None and
                  self.mirror.scrub_due(self.wall()))
      if checking:
        self.scrub = self.mirror.scrub_step(self.wall())
    except DriveGone:
      self._set('error', 'The drive stopped responding')
      self._detach(lazy=True)
      return self.status()
    except OSError as e:
      if e.errno == errno.ENOSPC:
        full = not self.mirror.prune()
      else:
        self._set('error', f'Drive error: {e.strerror or e}')
        log('copy failed', error=str(e))
        if e.errno in (errno.EIO, errno.EROFS, errno.ENODEV):
          self._detach(lazy=True)
        return self.status()
    self._update_space()

    if full:
      self._set('full', 'The drive is full of bookmarked segments')
    elif self.progress.pending:
      self._set('copying')
    elif checking and self.mirror.scrub_due(self.wall()):
      self._set('checking')
    else:
      self._set('up_to_date')
    return self.status()

  def _sample_rate(self, now: float, copied: int) -> None:
    self._copied_total += copied
    self._rate_samples.append((now, self._copied_total))
    while len(self._rate_samples) > 2 and now - self._rate_samples[1][0] >= RATE_WINDOW_S:
      self._rate_samples.popleft()

  def rate(self) -> float | None:
    """Bytes per second over the last RATE_WINDOW_S while copying; None until there is enough to tell."""
    if self.state != 'copying' or len(self._rate_samples) < 2:
      return None
    (t0, b0), (t1, b1) = self._rate_samples[0], self._rate_samples[-1]
    return (b1 - b0) / (t1 - t0) if t1 - t0 >= RATE_MIN_SPAN_S else None

  def eta(self) -> float | None:
    rate = self.rate()
    return self.progress.behind_bytes / rate if rate and self.progress.pending else None

  def busy(self) -> bool:
    return self.state in ('copying', 'up_to_date') and (bool(self.progress.pending) or self.progress.active is not None)

  def pause(self) -> float:
    """Seconds until the next pass: none through a parked backlog, a little while driving, else a status beat."""
    if self.state == 'copying' and self.progress.pending and self.progress.copied_bytes > 0:
      return BACKLOG_PAUSE_ONROAD_S if self.onroad else 0.0
    if self.state == 'checking':
      return 0.0
    return 1.0 if self.busy() else 2.0

  def close(self) -> None:
    """Shutdown: leave partial copies for the next mount to clean up, flush and unmount quickly."""
    if self.mounted_dev is not None or self.drive.mounted():
      self._detach()

  def status(self) -> dict:
    warnings = []
    if self.duplicate:
      warnings.append('duplicate_label')
    if len(self.removals) >= FLAP_COUNT and self.clock() - self.removals[0] < FLAP_WINDOW_S:
      warnings.append('disconnecting')
    if self.present and self.link_mbps is not None and self.link_mbps < FAST_LINK_MBPS:
      warnings.append('slow_link')
    if self.present and self.scrub and self.scrub['bad']:
      warnings.append('check_failed')
    mounted = self.mounted_dev is not None
    rate, eta = self.rate(), self.eta()
    return {
      'version': 1,
      'monotonic': self.clock(),
      'state': self.state,
      'message': self.message,
      'safe_to_unplug': self.state in UNMOUNTED_STATES and not mounted,
      'mounted': mounted,
      'pending_segments': len(self.progress.pending),
      'active_segment': self.progress.active,
      'behind_bytes': self.progress.behind_bytes,
      'free_bytes': self.space[0] if self.space else None,
      'total_bytes': self.space[1] if self.space else None,
      'last_copy': self.last_copy,
      'rate_bps': round(rate) if rate is not None else None,
      'eta_s': round(eta) if eta is not None else None,
      'link_mbps': self.link_mbps if self.present else None,
      'scrub': self.scrub if self.present else None,
      'warnings': warnings,
    }


def write_status(status: dict, path: Path = STATUS_PATH) -> None:
  tmp = path.with_name(path.name + '.tmp')
  try:
    tmp.write_text(json.dumps(status))
    os.replace(tmp, path)
  except OSError:
    pass


def read_status(path: Path = STATUS_PATH, max_age_s: float = 10.0) -> dict | None:
  """For the UI: the latest status, or None when the service is not running or has stopped updating."""
  try:
    status = json.loads(path.read_text())
  except (OSError, ValueError):
    return None
  if not isinstance(status, dict) or status.get('version') != 1:
    return None
  if time.monotonic() - float(status.get('monotonic', 0)) > max_age_s:
    return None
  return status


def request_eject(path: Path = EJECT_PATH) -> None:
  path.touch()


def _take_eject(path: Path = EJECT_PATH) -> bool:
  try:
    path.unlink()
    return True
  except FileNotFoundError:
    return False


def main() -> None:
  import openpilot.cereal.messaging as messaging
  from openpilot.cereal import log as capnp_log
  from openpilot.common.hardware.hw import Paths

  os.nice(19)
  subprocess.run(['ionice', '-c2', '-n7', '-p', str(os.getpid())], capture_output=True)  # low, but not idle: streaming must keep up
  stop = threading.Event()
  signal.signal(signal.SIGTERM, lambda *_: stop.set())
  signal.signal(signal.SIGINT, lambda *_: stop.set())

  sm = messaging.SubMaster(['deviceState', 'peripheralState'])
  service = Service(Drive(), Path(Paths.log_root()))
  service.publish = write_status
  voltage: float | None = None
  cutoff = float(STOCK_CUTOFF_MV)  # upstream power_monitoring's VBATT_PAUSE_CHARGING
  last = time.monotonic()
  _take_eject()  # an eject asked for before this process started is stale

  while not stop.is_set():
    sm.update(0)
    now = time.monotonic()
    dt, last = now - last, now
    peripheral = sm['peripheralState']
    if sm.seen['peripheralState'] and peripheral.pandaType != capnp_log.PandaState.PandaType.unknown and peripheral.voltage > 0:
      k = min(1.0, dt / VOLTAGE_TAU_S)
      voltage = peripheral.voltage if voltage is None else voltage + k * (peripheral.voltage - voltage)
    inputs = Inputs(onroad=sm.seen['deviceState'] and sm['deviceState'].started,
                    voltage_mv=voltage, cutoff_mv=cutoff, eject=_take_eject())
    try:
      write_status(service.tick(inputs))
    except Exception as e:  # never let a drive problem crash-loop; report it and retry
      log('pass failed', error=repr(e))
      service._set('error', 'Unexpected error, retrying')
      write_status(service.status())
    stop.wait(service.pause())

  service.close()
  service._set('parked' if service.present else 'no_drive')
  write_status(service.status())


if __name__ == '__main__':
  main()
