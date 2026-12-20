import math
import unittest
from typing import Any

import numpy as np

from opendbc.car import structs
from opendbc.car.hyundai.ev6_long_profile import EV6_CLOSER_STOPPED_GAP_M, ev6_closer_stopped_gap_m
from opendbc.car.hyundai.values import CAR
from openpilot.selfdrive.controls.lib.longitudinal_mpc_lib.long_mpc import closer_stopped_gap_obstacle

WIND_PARAM = 0x7895


def _cp(fingerprint, param, long=True):
  CP = structs.CarParams()
  CP.carFingerprint = fingerprint
  CP.openpilotLongitudinalControl = long
  cfg = structs.CarParams.SafetyConfig()
  cfg.safetyModel = structs.CarParams.SafetyModel.hyundaiCanfd
  cfg.safetyParam = param
  CP.safetyConfigs = [cfg]
  return CP


def _lead(v_lead: float) -> np.ndarray:
  # lead_xv columns: [x, v, a]; only the speed matters for the fade
  return np.array([[30.0, v_lead, 0.0]] * 3)


class TestClosedGapProfile(unittest.TestCase):
  def test_wind_long_gets_the_closer_stopped_gap(self):
    value = ev6_closer_stopped_gap_m(_cp(CAR.KIA_EV6_2025, WIND_PARAM))
    assert value is not None
    self.assertEqual(value, EV6_CLOSER_STOPPED_GAP_M)
    self.assertTrue(1.2 <= value <= 1.8)

  def test_non_wind_cars_get_none(self):
    self.assertIsNone(ev6_closer_stopped_gap_m(_cp(CAR.KIA_EV6_2025, 0x7891, long=False)))
    self.assertIsNone(ev6_closer_stopped_gap_m(_cp(CAR.HYUNDAI_SONATA, WIND_PARAM)))


class TestCloserStoppedGapObstacle(unittest.TestCase):
  def test_stopped_lead_stops_about_1_5_m_closer(self):
    obstacle = np.array([20.0, 21.0, 22.0])
    shifted = closer_stopped_gap_obstacle(obstacle, _lead(0.0), True, EV6_CLOSER_STOPPED_GAP_M)
    np.testing.assert_allclose(shifted - obstacle, EV6_CLOSER_STOPPED_GAP_M)

  def test_fade_out_by_lead_speed(self):
    obstacle = np.zeros(3)
    half = closer_stopped_gap_obstacle(obstacle, _lead(2.5), True, 1.5)
    np.testing.assert_allclose(half, 0.75)
    gone = closer_stopped_gap_obstacle(obstacle, _lead(5.0), True, 1.5)
    np.testing.assert_allclose(gone, 0.0)
    fast = closer_stopped_gap_obstacle(obstacle, _lead(12.0), True, 1.5)
    np.testing.assert_allclose(fast, 0.0)

  def test_no_lead_is_not_shifted(self):
    obstacle = np.array([7.0, 7.0, 7.0])
    self.assertIs(closer_stopped_gap_obstacle(obstacle, _lead(0.0), False, 1.5), obstacle)

  def test_none_and_out_of_range_values_are_identity(self):
    obstacle = np.array([7.0, 7.0, 7.0])
    values: tuple[Any, ...] = (None, 0.0, -1.0, 2.5, math.nan, math.inf, "1.5")
    for value in values:
      self.assertIs(closer_stopped_gap_obstacle(obstacle, _lead(0.0), True, value), obstacle, msg=repr(value))

  def test_upper_bound_is_inclusive_at_two_metres(self):
    obstacle = np.zeros(3)
    np.testing.assert_allclose(closer_stopped_gap_obstacle(obstacle, _lead(0.0), True, 2.0), 2.0)


if __name__ == "__main__":
  unittest.main()
