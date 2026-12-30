"""The recordings as the phone sees them: finished segments, their files with checksums, and what was copied.

A name from the phone is only ever compared with a real listing of the recordings folder; no path is built from it.
Nothing here writes a recording or deletes one. A segment whose every file the phone confirmed is marked copied, and
the deleter takes those first when space runs out.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import threading
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

COPIED_ATTR = 'user.copied'
COPIED_VALUE = b'1'
PRESERVE_ATTR = 'user.preserve'
STALE_S = 30.0       # lock files, but nothing written for this long: loggerd is gone (as in the SSD copier)
CHUNK = 1 << 20
EVENTS_TAIL = 6 * 1024 * 1024
EVENT_KINDS_MAX = 5000

_SEGMENT = re.compile(r'(?P<drive>[a-f0-9]{8}--[a-f0-9]{10}|[0-9]{4}-[0-9]{2}-[0-9]{2}--[0-9]{2}-[0-9]{2}-[0-9]{2})--(?P<num>0|[1-9][0-9]{0,5})')


class Stopped(Exception):
  """The comma needs its disk and processor for something else now."""


def has_attr(path: str | os.PathLike, attr: str) -> bool:
  try:
    return os.getxattr(path, attr) == b'1'
  except OSError:
    return False


def is_copied(path: str | os.PathLike) -> bool:
  return has_attr(path, COPIED_ATTR)


def mark_copied(path: str | os.PathLike) -> None:
  try:
    os.setxattr(path, COPIED_ATTR, COPIED_VALUE)
  except OSError:
    pass  # only decides what is deleted first


class Drives:
  def __init__(self, root: Path, events_path: Path, clock: Callable[[], float] = time.monotonic):
    self.root = root
    self.events_path = events_path
    self.clock = clock
    self._lock = threading.Lock()
    self._growth: dict[str, tuple[int, float]] = {}
    self._sums: dict[tuple[str, str, int, int, int], str] = {}  # (segment, file, inode, size, mtime) -> sha256
    self._hash_lock = threading.Lock()  # one checksum at a time

  # --- listing

  def _names(self) -> list[tuple[str, str, int]]:
    try:
      entries = [(e.name, _SEGMENT.fullmatch(e.name)) for e in os.scandir(self.root) if e.is_dir(follow_symlinks=False)]
    except FileNotFoundError:
      return []
    return sorted(((name, m['drive'], int(m['num'])) for name, m in entries if m), key=lambda x: (x[1], x[2]))

  def _scan(self, name: str) -> tuple[dict[str, os.stat_result], bool]:
    files, locked = {}, False
    for e in os.scandir(self.root / name):
      if e.name.endswith('.lock'):
        locked = True
      elif not e.name.startswith('.') and e.is_file(follow_symlinks=False):
        files[e.name] = e.stat(follow_symlinks=False)
    return files, locked

  def _recording(self, name: str, files: dict[str, os.stat_result], locked: bool) -> bool:
    if not locked:
      with self._lock:
        self._growth.pop(name, None)
      return False
    total, now = sum(st.st_size for st in files.values()), self.clock()
    with self._lock:
      last = self._growth.get(name)
      if last is None or last[0] != total:
        last = self._growth[name] = (total, now)
    return now - last[1] < STALE_S

  def recording(self) -> bool:
    """Whether loggerd is still writing a segment. True for a moment after a drive, while it closes its files."""
    for name, _, _ in self._names():
      try:
        files, locked = self._scan(name)
      except FileNotFoundError:
        continue
      if self._recording(name, files, locked):
        return True
    return False

  def events(self) -> list[dict[str, Any]]:
    """The event journal's latest entries, only what the phone shows."""
    try:
      with open(self.events_path, 'rb') as f:
        size = f.seek(0, os.SEEK_END)
        f.seek(max(0, size - EVENTS_TAIL))
        lines = f.read().split(b'\n')[1 if size > EVENTS_TAIL else 0:]
    except OSError:
      return []
    out = []
    for line in lines[-EVENT_KINDS_MAX:]:
      try:
        e = json.loads(line)
        out.append({'segment': str(e['segment']), 'kind': str(e['kind']), 'time': float(e['wall_time'])})
      except (ValueError, KeyError, TypeError):
        continue
    return out

  def list(self) -> list[dict[str, Any]]:
    """Drives, newest first. A drive's name is a counter, so its date comes from its files."""
    drives: dict[str, dict[str, Any]] = {}
    for name, drive, num in self._names():
      try:
        files, locked = self._scan(name)
      except FileNotFoundError:
        continue  # deleted while listing
      if not files:
        continue
      d = drives.setdefault(drive, {'name': drive, 'start': None, 'end': 0.0, 'segments': [], 'events': []})
      written = max(st.st_mtime for st in files.values())
      d['start'] = min(d['start'] if d['start'] is not None else float('inf'), written - 60 * (num + 1))
      d['end'] = max(d['end'], written)
      d['segments'].append({'name': name, 'number': num, 'size': sum(st.st_size for st in files.values()),
                            'preview_size': sum(st.st_size for f, st in files.items() if f.startswith(('qcamera', 'qlog'))),
                            'recording': self._recording(name, files, locked), 'copied': is_copied(self.root / name),
                            'bookmarked': has_attr(self.root / name, PRESERVE_ATTR)})
    for e in self.events():
      drive = e['segment'].rpartition('--')[0]
      if drive in drives:
        drives[drive]['events'].append(e)
    return sorted(drives.values(), key=lambda d: (d['start'], d['name']), reverse=True)

  def signature(self) -> tuple[int, int, bool]:
    """Changes when a drive appears, ends or is deleted; cheap enough to ask twice a second."""
    try:
      st = os.stat(self.root)
    except FileNotFoundError:
      return 0, 0, False
    return st.st_mtime_ns, st.st_nlink, self.recording()

  # --- one segment

  def _find(self, segment: str) -> str | None:
    return next((name for name, _, _ in self._names() if name == segment), None)

  def _sha256(self, segment: str, file: str, st: os.stat_result, check: Callable[[], None]) -> str:
    key = (segment, file, st.st_ino, st.st_size, st.st_mtime_ns)
    with self._hash_lock:
      if key not in self._sums:
        h = hashlib.sha256()
        with open(self.root / segment / file, 'rb') as f:
          while chunk := f.read(CHUNK):
            check()
            h.update(chunk)
        if len(self._sums) > 20000:
          self._sums.clear()
        self._sums[key] = h.hexdigest()
      return self._sums[key]

  def files(self, segment: str, check: Callable[[], None]) -> list[dict[str, Any]] | None:
    """Names, sizes and checksums, or None when there is no such finished segment. check() raises to stop."""
    name = self._find(segment)
    if name is None:
      return None
    try:
      files, locked = self._scan(name)
      if self._recording(name, files, locked):
        return None
      return [{'name': f, 'size': st.st_size, 'sha256': self._sha256(name, f, st, check)} for f, st in sorted(files.items())]
    except FileNotFoundError:
      return None

  def open(self, segment: str, file: str):
    """A file open for reading, or None. Both names must be in a real listing."""
    name = self._find(segment)
    if name is None:
      return None
    try:
      files, locked = self._scan(name)
      if file not in files or self._recording(name, files, locked):
        return None
      fd = os.open(self.root / name / file, os.O_RDONLY | os.O_NOFOLLOW)
      return os.fdopen(fd, 'rb')
    except OSError:
      return None

  def confirm(self, segment: str, sums: dict[str, str], check: Callable[[], None]) -> bool | None:
    """Mark a segment copied if the phone holds every file with the right checksum. None: no such segment."""
    files = self.files(segment, check)
    if files is None:
      return None
    if not files or {f['name']: f['sha256'] for f in files} != sums:
      return False
    mark_copied(self.root / segment)  # segment equals a listed name, see files()
    return True
