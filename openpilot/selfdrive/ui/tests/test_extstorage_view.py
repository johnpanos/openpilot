"""The external drive's UI text never says safe to unplug unless the service says the drive is unmounted."""
import unittest
from unittest.mock import patch

from openpilot.selfdrive.ui import extstorage_view as v
from openpilot.selfdrive.ui.extstorage_view import DriveStatus, describe


def status(state, **kw):
  return {'version': 1, 'monotonic': 100.0, 'state': state, 'message': '', 'safe_to_unplug': False, 'mounted': True,
          'pending_segments': 0, 'active_segment': None, 'behind_bytes': 0, 'free_bytes': 812e9, 'total_bytes': 931e9,
          'last_copy': None, 'warnings': [], **kw}


class ExtStorageViewTest(unittest.TestCase):
  def set_attr(self, obj, name, value):
    patcher = patch.object(obj, name, value)
    patcher.start()
    self.addCleanup(patcher.stop)


  def test_no_status_means_unknown_and_never_safe(self):
    view = describe(None, 0)
    assert view.title == 'status unknown' and not view.safe and not view.can_eject and view.tone == v.NONE

  def test_copying_shows_what_is_left_and_can_eject(self):
    view = describe(status('copying', pending_segments=3, behind_bytes=410e6), 100)
    assert (view.tone, view.title, view.detail) == (v.BUSY, 'copying', '3 segments left, 410 MB')
    assert view.can_eject and not view.safe and view.space == '812 GB free of 931 GB'

  def test_streaming_while_driving_is_up_to_date(self):
    view = describe(status('up_to_date', active_segment='x--0'), 100)
    assert (view.tone, view.title, view.detail) == (v.OK, 'up to date', 'copying as it records')

  def test_parked_and_ejected_are_safe_and_cannot_eject_again(self):
    for state in ('parked', 'ejected', 'low_battery'):
      view = describe(status(state, safe_to_unplug=True, mounted=False), 100)
      assert view.safe and not view.can_eject and view.title in ('safe to unplug', 'paused')

  def test_problems_are_red_or_amber(self):
    assert describe(status('full'), 100).tone == v.BAD
    assert describe(status('error', message='Drive error: I/O'), 100).detail == 'drive error: i/o'
    assert describe(status('wrong_fs', mounted=False, message='Format the drive as ext4 (it is exfat)'), 100).tone == v.BAD
    assert describe(status('removed_unsafely', mounted=False), 100).tone == v.WARN
    assert describe(status('busy'), 100).tone == v.WARN

  def test_warnings_turn_a_good_state_amber_and_are_explained(self):
    view = describe(status('up_to_date', warnings=['disconnecting']), 100)
    assert view.tone == v.WARN and 'more power' in view.warnings[0]

  def test_last_copy_is_relative_to_the_status_clock(self):
    assert describe(status('up_to_date', last_copy=100 - 125), 100).last_copy == '2 min ago'
    assert describe(status('up_to_date', last_copy=99), 100).last_copy == 'just now'

  def test_sizes(self):
    assert v.size(931e9) == '931 GB' and v.size(1.5e12) == '1.5 TB' and v.size(4.2e9) == '4.2 GB' and v.size(None) == ''

  def test_speed_time_left_and_link(self):
    view = describe(status('copying', pending_segments=600, behind_bytes=57e9, rate_bps=36e6, eta_s=1583, link_mbps=5000), 100)
    assert (view.speed, view.eta, view.link) == ('36 MB/s', '26 min left', 'usb 5 Gbps')
    assert describe(status('copying', rate_bps=1.2e9, eta_s=8000), 100).speed == '1.2 GB/s'
    assert v.time_left(8000) == '2 h 13 min left' and v.time_left(7200) == '2 h left' and v.time_left(30) == 'under a minute left'
    assert v.link(480) == 'usb 2, 480 Mbps' and v.link(10000) == 'usb 10 Gbps' and v.link(None) == ''

  def test_speed_and_time_left_only_show_while_copying(self):
    view = describe(status('up_to_date', rate_bps=36e6, eta_s=100, link_mbps=5000), 100)
    assert view.speed == '' and view.eta == '' and view.link == 'usb 5 Gbps'

  def test_a_usb_2_link_is_a_warning(self):
    view = describe(status('up_to_date', link_mbps=480, warnings=['slow_link']), 100)
    assert view.tone == v.WARN and 'usb 2 link' in view.warnings[0]

  def test_status_is_read_at_most_every_half_second_and_after_eject(self):
    reads, now = [], [0.0]
    cache = DriveStatus(read=lambda: reads.append(1) or status('up_to_date'), clock=lambda: now[0])
    cache.view()
    cache.view()
    now[0] = 0.6
    cache.view()
    assert len(reads) == 2
    self.set_attr(v, 'request_eject', lambda: None)
    cache.eject()
    cache.view()
    assert len(reads) == 3

  def test_the_parked_check_shows_its_progress_and_can_be_ejected(self):
    view = describe(status('checking', scrub={'checked': 120, 'total': 860, 'bad': 0}), 100)
    assert (view.tone, view.title, view.detail) == (v.BUSY, 'checking copies', '120 of 860 segments')
    assert view.can_eject and not view.safe

  def test_a_failed_check_is_a_warning_with_its_count(self):
    view = describe(status('parked', mounted=False, safe_to_unplug=True, scrub={'bad': 2}, warnings=['check_failed']), 100)
    assert view.tone == v.WARN and view.warnings == ('2 copies failed a check',)
    one = describe(status('parked', mounted=False, scrub={'bad': 1}, warnings=['check_failed']), 100)
    assert one.warnings == ('1 copy failed a check',)

  def test_home_labels(self):
    assert v.short_time(5400) == '1h30m' and v.short_time(1583) == '26m' and v.short_time(30) == '<1m' and v.short_time(None) == ''
    assert describe(status('copying', eta_s=5400), 100).short == '1h30m'
    assert describe(status('copying'), 100).short == ''  # no estimate yet: just the pulsing icon
    for state in ('up_to_date', 'parked', 'checking', 'removed_unsafely'):
      assert describe(status(state), 100).short == ''  # the icon's color says it
    assert describe(None, 100).short == ''

  def test_home_progress_runs_from_the_largest_backlog_seen_and_resets_after(self):
    reads = iter([status('copying', behind_bytes=100e9), status('copying', behind_bytes=75e9),
                  status('copying', behind_bytes=120e9), status('copying', behind_bytes=30e9), status('up_to_date')])
    now = [0.0]
    cache = DriveStatus(read=lambda: next(reads), clock=lambda: now[0])
    progress = []
    for _ in range(5):
      progress.append(cache.view().progress)
      now[0] += 1
    assert progress[0] == 0.0 and progress[1] == 0.25
    assert progress[2] == 0.0 and progress[3] == 0.75  # a new drive's recordings raise the total
    assert progress[4] is None

  def test_repairing_a_drive_from_another_computer_is_busy_and_not_safe(self):
    view = describe(status('repairing', mounted=False), 100)
    assert view.tone == v.BUSY and view.title == 'repairing' and 'another computer' in view.detail
    assert not view.safe
