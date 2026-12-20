"""What the external drive (USB SSD) shows: home icon tone and the External drive page text.

Reads the status extstoraged writes; it never touches the drive. A missing or stale status means the
service is not running, which shows as "status unknown", never as safe to unplug.
"""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, replace
import time

from openpilot.system.extstorage.extstorage import LABEL, read_status, request_eject

# Home icon tones
NONE, OK, BUSY, WARN, BAD = 'none', 'ok', 'busy', 'warn', 'bad'


@dataclass(frozen=True)
class DriveView:
  tone: str
  title: str
  detail: str
  safe: bool = False
  can_eject: bool = False
  space: str = ''
  last_copy: str = ''
  warnings: tuple[str, ...] = ()
  speed: str = ''   # "36 MB/s" while copying
  eta: str = ''     # "26 min left" while copying
  link: str = ''    # "usb 5 Gbps" while a drive is plugged in
  short: str = ''   # Home drive icon while copying: time left, "1h30m"
  progress: float | None = None  # Home drive icon while copying: share of the backlog done


def size(n: float | int | None) -> str:
  if n is None:
    return ''
  for unit, scale in (('TB', 1e12), ('GB', 1e9), ('MB', 1e6)):
    if n >= scale:
      value = n / scale
      return f'{value:.0f} {unit}' if value >= 10 else f'{value:.1f} {unit}'
  return f'{n / 1e3:.0f} KB'


def speed(bps: float | int | None) -> str:
  return f'{size(bps)}/s' if bps else ''


def time_left(seconds: float | int | None) -> str:
  if seconds is None:
    return ''
  if seconds < 60:
    return 'under a minute left'
  minutes = int(round(seconds / 60))
  if minutes < 60:
    return f'{minutes} min left'
  hours, minutes = divmod(minutes, 60)
  return f'{hours} h {minutes} min left' if minutes else f'{hours} h left'


def short_time(seconds: float | int | None) -> str:
  if seconds is None:
    return ''
  if seconds < 60:
    return '<1m'
  minutes = int(round(seconds / 60))
  hours, minutes = divmod(minutes, 60)
  return f'{hours}h{minutes:02d}m' if hours else f'{minutes}m'


def link(mbps: int | None) -> str:
  if not mbps:
    return ''
  if mbps < 1000:
    return f'usb 2, {mbps} Mbps'
  return f'usb {mbps / 1000:g} Gbps'


def ago(seconds: float) -> str:
  if seconds < 60:
    return 'just now'
  if seconds < 3600:
    return f'{int(seconds // 60)} min ago'
  if seconds < 86400:
    return f'{int(seconds // 3600)} h ago'
  return f'{int(seconds // 86400)} d ago'


def _plural(n: int, word: str) -> str:
  return f'{n} {word}' + ('' if n == 1 else 's')


# Short enough for two lines of a compact card.
WARNING_TEXT = {
  'disconnecting': 'keeps disconnecting. it may need more power',
  'duplicate_label': f'two drives are labeled {LABEL}',
  'slow_link': 'usb 2 link. use a usb 3 cable or port',
}


def describe(status: dict | None, now: float) -> DriveView:
  """now is time.monotonic(), the clock the status is stamped with."""
  if status is None:
    return DriveView(NONE, 'status unknown', 'the drive service is not running')
  state = str(status.get('state', ''))
  message = str(status.get('message') or '').lower()
  pending = int(status.get('pending_segments') or 0)
  behind = status.get('behind_bytes') or 0
  active = status.get('active_segment')
  mounted = bool(status.get('mounted'))
  safe = bool(status.get('safe_to_unplug'))
  free, total = status.get('free_bytes'), status.get('total_bytes')
  space = f'{size(free)} free of {size(total)}' if free is not None and total else ''
  last = status.get('last_copy')
  last_copy = ago(max(0.0, now - float(last))) if last is not None else ''
  scrub = status.get('scrub') or {}
  dynamic = {'check_failed': f"{_plural(int(scrub.get('bad') or 0), 'copy')} failed a check".replace('copys', 'copies')}
  warnings = tuple({**WARNING_TEXT, **dynamic}[w] for w in status.get('warnings') or () if w in WARNING_TEXT or w in dynamic)
  can_eject = mounted and state not in ('ejected', 'ejecting')
  copying = state == 'copying'
  rate = speed(status.get('rate_bps')) if copying else ''
  eta = time_left(status.get('eta_s')) if copying else ''
  usb = link(status.get('link_mbps'))

  short = short_time(status.get('eta_s')) if copying else ''  # other states: the icon's color says it

  def view(tone: str, title: str, detail: str = '') -> DriveView:
    if warnings and tone in (OK, BUSY):
      tone = WARN
    return DriveView(tone, title, detail, safe, can_eject, space, last_copy, warnings, rate, eta, usb, short)

  if state == 'no_drive':
    return DriveView(NONE, 'no drive', f'plug in an ext4 ssd labeled {LABEL}')
  if state == 'copying':
    left = _plural(pending, 'segment') + ' left'
    return view(BUSY, 'copying', f'{left}, {size(behind)}' if behind else left)
  if state == 'up_to_date':
    return view(OK, 'up to date', 'copying as it records' if active else 'everything is copied')
  if state == 'parked':
    return view(OK, 'safe to unplug', 'everything is copied')
  if state == 'ejected':
    return view(OK, 'safe to unplug', 'ejected. unplug it, then plug it back in to use it again')
  if state == 'checking':
    return view(BUSY, 'checking copies', f"{scrub.get('checked', 0)} of {scrub.get('total', 0)} segments")
  if state == 'repairing':
    return view(BUSY, 'repairing', 'it was used on another computer. fixing it so this comma can mount it')
  if state == 'ejecting':
    return view(BUSY, 'ejecting', 'finishing writes')
  if state == 'low_battery':
    return view(WARN, 'paused', 'car battery is low. safe to unplug')
  if state == 'busy':
    return view(WARN, 'drive busy', message or 'it could not be unmounted. not safe to unplug')
  if state == 'removed_unsafely':
    return view(WARN, 'unplugged without eject', 'copies in progress were lost and will be redone')
  if state == 'full':
    return view(BAD, 'drive full', message or 'only bookmarked segments are left')
  if state == 'wrong_fs':
    return view(BAD, 'wrong format', message)
  if state == 'error':
    return view(BAD, 'drive error', message)
  return view(WARN, state.replace('_', ' ') or 'status unknown', message)


class DriveStatus:
  """Status for the UI, read at most every max_age seconds; the UI asks every frame."""

  def __init__(self, read: Callable[[], dict | None] = read_status, clock: Callable[[], float] = time.monotonic,
               max_age: float = 0.5):
    self._read = read
    self._clock = clock
    self._max_age = max_age
    self._at = float('-inf')
    self._view = describe(None, 0.0)
    self._peak = 0.0

  def view(self) -> DriveView:
    now = self._clock()
    if now - self._at >= self._max_age:
      self._at = now
      status = self._read()
      view = describe(status, now)
      if view.title == 'copying' and status:
        # Progress through this backlog: measured against the most that was left since copying began.
        behind = float(status.get('behind_bytes') or 0)
        self._peak = max(self._peak, behind)
        view = replace(view, progress=1.0 - behind / self._peak if self._peak else None)
      else:
        self._peak = 0.0
      self._view = view
    return self._view

  def eject(self) -> None:
    try:
      request_eject()
    except OSError:
      pass
    self._at = float('-inf')


_shared: DriveStatus | None = None


def shared() -> DriveStatus:
  global _shared
  if _shared is None:
    _shared = DriveStatus()
  return _shared
