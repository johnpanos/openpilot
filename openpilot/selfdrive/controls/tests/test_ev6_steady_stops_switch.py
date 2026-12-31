"""The steadier stops switch during a drive: it can come and go, and a car without the EV6 long profile never gets it."""
import unittest

from openpilot.common.test import OpenpilotTestCase
from openpilot.selfdrive.controls.lib.longitudinal_planner import LongitudinalPlanner
from openpilot.selfdrive.controls.tests.test_ev6_closer_gap import WIND_PARAM, _cp
from opendbc.car.hyundai.values import CAR


class TestSteadyStopsSwitch(OpenpilotTestCase):
  def test_on_and_off(self):
    planner = LongitudinalPlanner(_cp(CAR.KIA_EV6_2025, WIND_PARAM))
    self.assertTrue(planner.can_steady_stops)
    self.assertIsNone(planner.stop_point)
    planner.set_steady_stops(True)
    self.assertIsNotNone(planner.stop_point)
    self.assertEqual(planner.stop_point.dt, planner.dt)
    self.assertIsNone(planner.stop_point.accel)
    planner.set_steady_stops(False)
    self.assertIsNone(planner.stop_point)

  def test_other_cars_never(self):
    for CP in (_cp(CAR.KIA_EV6_2025, 0x7891, long=False), _cp(CAR.HYUNDAI_SONATA, WIND_PARAM)):
      planner = LongitudinalPlanner(CP)
      planner.set_steady_stops(True)
      self.assertIsNone(planner.stop_point)


if __name__ == "__main__":
  unittest.main()
