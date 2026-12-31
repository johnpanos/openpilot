import tempfile
import unittest
from pathlib import Path

import numpy as np

from opendbc.car.hyundai.hyundaicanfd import hkg_can_fd_checksum
from openpilot.tools.raw_steering.analysis import ECHO, SENDCAN, WIRE, find_runs
from openpilot.tools.raw_steering.generate_report import known_tests, write_report
from openpilot.tools.raw_steering.sim import Rack, simulate

TESTS = known_tests()


def signed_again(data: bytearray) -> bytes:
  data[0:2] = hkg_can_fd_checksum(0xCB, None, data).to_bytes(2, 'little')
  return bytes(data)


def first(suite='lot-size', rack=None, runs=1, **kw):
  recording, raw = simulate(suite, rack or Rack(), runs=runs, **kw)
  return find_runs(recording, TESTS), raw, recording


class TestProof(unittest.TestCase):
  def test_one_changed_step_in_the_angle_is_caught(self):
    # on its way from the controller to the wire: one frame, one tenth of a degree
    def tamper(i, data):
      if data[3] >> 4 == 2 and i % 97 == 0:
        d = bytearray(data)
        d[4] ^= 1
        return signed_again(d)
      return data
    runs, _, _ = first(tamper=tamper)
    self.assertIn('what was sent differs from the plan', runs[0].problems)
    self.assertFalse(runs[0].good)

  def test_changed_strength_and_a_lost_frame_are_caught(self):
    def weaker(i, data):
      d = bytearray(data)
      d[6] = d[6] - 1 if d[6] else 0
      return signed_again(d)
    self.assertTrue(first(tamper=weaker)[0][0].problems)
    self.assertTrue(first(tamper=lambda i, data: None if i % 97 == 0 else data)[0][0].problems)

  def _edit(self, change):
    recording = first()[2]
    change(recording)
    return find_runs(recording, TESTS)[0].problems

  def test_a_change_before_the_controller_sent_it_is_caught(self):
    def change(recording):  # both the request and the echo, so they still agree with each other
      for source in (SENDCAN, ECHO):
        t, p = recording.steer[source]
        p = p.copy()
        p[np.flatnonzero(p[:, 3] >> 4 == 2)[80], 4] ^= 1
        recording.steer[source] = (t, p)
    self.assertEqual(len(self._edit(change)), 2)

  def test_a_record_that_lies_is_caught(self):
    def angle(recording):
      recording.records[60][1]['angle'] += 1
    def missing(recording):
      del recording.records[60]
    self.assertTrue(self._edit(angle))
    self.assertTrue(self._edit(missing))

  def test_a_second_sender_is_caught(self):
    def change(recording):
      t, p = recording.steer[ECHO]
      at = np.flatnonzero(p[:, 3] >> 4 == 2)[50]
      recording.steer[WIRE] = (t[at:at + 1], p[at:at + 1])
    self.assertEqual(self._edit(change), ['1 steering frames: someone else'])

  def test_nothing_changed_is_proven(self):
    self.assertEqual(self._edit(lambda recording: None), [])


class TestEverySuite(unittest.TestCase):
  """Every test of every suite once, through the real panda. One method each, so they can run side by side."""

  def _suite(self, suite):
    runs, raw, recording = first(suite, runs=20)
    self.assertEqual(len(recording.steer['blocked'][0]), 0)
    self.assertIsNone(raw.locked)
    self.assertEqual({r.test.name for r in runs}, {t.name for t in raw.suites[suite].tests})
    for r in runs:
      self.assertTrue(r.good, (r.test.name, r.problems, r.marks))


for _name in ('lot-strength', 'lot-size', 'lot-rate', 'lot-slow', 'lot-fast', 'road-20', 'road-30', 'road-36', 'road-46', 'road-56',
              'small-30', 'small-46', 'full-30', 'full-46'):
  setattr(TestEverySuite, f"test_{_name.replace('-', '_')}", lambda self, name=_name: self._suite(name))


class TestStopsInTheClosedLoop(unittest.TestCase):
  def _after(self, start, **what):
    return lambda i, raw: what if raw.running and raw.index >= start else None

  def test_a_hand_and_the_brake_stop_a_run_and_mark_it(self):
    for what, why in (({'torque': 400.0}, 'hand'), ({'brake': True}, 'disengaged')):
      runs, _, recording = first(events=self._after(120, **what))
      self.assertEqual(runs[0].result, why)
      self.assertEqual(runs[0].problems, [])   # what was sent until then is still proven
      self.assertFalse(runs[0].good)
      t, p = recording.steer[ECHO]
      last_run = max(t for t, r in recording.records if r['state'] == 'run')
      self.assertFalse((p[t > last_run + 0.01, 3] >> 4 == 2).any())

  def test_a_light_hand_marks_the_run(self):
    runs, _, _ = first(events=self._after(100, torque=100.0))
    self.assertTrue(runs[0].complete)
    self.assertFalse(runs[0].good)

  def test_a_dropout_ends_the_testing(self):
    class Weak(Rack):
      def step(self, active, command, strength):
        super().step(active, command, strength)
        if active and abs(command) > 60:
          self.fault = 15
    runs, raw, _ = first(rack=Weak(), runs=5)
    self.assertEqual([r.good for r in runs], [True, True, False])  # 45 deg left and right, then the first turn past 60
    self.assertEqual(raw.locked, 'steering motor let go')
    self.assertIn('steering motor let go', runs[-1].marks)


class TestMeasuring(unittest.TestCase):
  def test_known_racks_are_measured_right(self):
    for dead, lag in ((2, 0.05), (4, 0.08), (6, 0.15)):
      for suite in ('lot-size', 'road-36'):
        for r in first(suite, Rack(dead=dead, lag=lag), runs=4)[0]:
          self.assertAlmostEqual(r.measured['delay'], dead * 0.01 + lag, delta=0.012)

  def test_shortfall_follows_strength(self):
    runs = first('lot-strength', runs=8)[0]
    for r in runs:
      g = r.test.strength / 250
      self.assertAlmostEqual(r.measured['holds'][0]['short'], 90 * (0.012 + 0.30 * (1 - g) / g), delta=0.4)

  def test_left_and_right_are_told_apart(self):
    runs = first('lot-size', Rack(left_right=0.03), runs=6)[0]
    by_side = {s: [h['short'] / h['asked'] for r in runs for h in r.measured['holds'] if h['side'] == s] for s in ('left', 'right')}
    self.assertAlmostEqual(np.mean(by_side['right']) - np.mean(by_side['left']), 0.03, delta=0.005)

  def test_the_report_is_written(self):
    recording = first('road-46', Rack(noise=0.05, shake=60), runs=4)[2]
    with tempfile.TemporaryDirectory() as d:
      write_report(recording, d + '/r.html', 'test')
      text = Path(d, 'r.html').read_text()
    self.assertIn('Command proven unchanged in 4 of 4 runs', text)


if __name__ == "__main__":
  unittest.main()
