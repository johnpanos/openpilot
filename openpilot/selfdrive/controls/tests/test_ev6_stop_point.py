import unittest

import numpy as np

from openpilot.common.realtime import DT_MDL
from openpilot.selfdrive.controls.lib.ev6_stop_point import CONFIRM_FRAMES, MAX_BRAKE, RAMP, EV6StopPoint

T = np.array([10.0 * (i / 32) ** 2 for i in range(33)])


def plan(v0: float, distance: float | None):
  """A plan that brakes evenly to a stop after distance m, or holds v0."""
  if distance is None:
    return v0 * T, np.full(33, v0)
  a = v0**2 / (2 * distance)
  v = np.maximum(v0 - a * T, 0.0)
  t = np.minimum(T, v0 / a)
  return v0 * t - a * t**2 / 2, v


class TestEV6StopPoint(unittest.TestCase):
  def run_for(self, sp, frames, v=15.0, a_model=-0.8, distance: float | None = 56.0, lead=False, v_lead=0.0):
    x, speeds = plan(v, distance)
    out = None
    for _ in range(frames):
      out = sp.update(v, a_model, x, speeds, lead, v_lead)
    return out

  def test_asks_for_the_steady_braking_to_the_planned_stop(self):
    out = self.run_for(EV6StopPoint(DT_MDL), 60)
    assert out is not None
    self.assertAlmostEqual(out, -15.0**2 / (2 * 56.0), delta=0.05)

  def test_never_harder_than_the_comfort_limit(self):
    self.assertEqual(self.run_for(EV6StopPoint(DT_MDL), 100, distance=20.0), MAX_BRAKE)

  def test_never_brakes_less_than_the_model(self):
    self.assertIsNone(self.run_for(EV6StopPoint(DT_MDL), 60, a_model=-2.4))

  def test_needs_a_planned_stop_and_a_braking_model(self):
    self.assertIsNone(self.run_for(EV6StopPoint(DT_MDL), 60, distance=None))
    self.assertIsNone(self.run_for(EV6StopPoint(DT_MDL), 60, a_model=-0.1))

  def test_a_single_frame_does_nothing(self):
    self.assertIsNone(self.run_for(EV6StopPoint(DT_MDL), CONFIRM_FRAMES - 1))

  def test_a_car_being_closed_on_is_left_to_the_lead_planner(self):
    self.assertIsNone(self.run_for(EV6StopPoint(DT_MDL), 60, lead=True, v_lead=8.0))
    self.assertIsNotNone(self.run_for(EV6StopPoint(DT_MDL), 60, lead=True, v_lead=15.0))

  def test_builds_up_and_lets_go_smoothly(self):
    sp = EV6StopPoint(DT_MDL)
    x, v = plan(15.0, 45.0)
    last, seen = -0.8, []
    for i in range(80):
      stopping = i < 40
      out = sp.update(15.0, -0.8, *((x, v) if stopping else plan(15.0, None)), False, 0.0)
      now = out if out is not None else -0.8
      self.assertLessEqual(abs(now - last), RAMP * DT_MDL + 1e-6)
      last = now
      seen.append(now)
    self.assertLess(min(seen), -2.3)
    self.assertEqual(seen[-1], -0.8)

  def test_empty_or_broken_plan_is_ignored(self):
    sp = EV6StopPoint(DT_MDL)
    self.assertIsNone(sp.update(15.0, -0.8, [], [], False, 0.0))
    self.assertIsNone(sp.update(15.0, -0.8, np.full(33, np.nan), np.full(33, np.nan), False, 0.0))


if __name__ == "__main__":
  unittest.main()
