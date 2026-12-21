import unittest

from openpilot.common.constants import CV
from openpilot.selfdrive.car.cruise import V_CRUISE_MIN
from openpilot.selfdrive.controls.lib.ev6_speed_limit import EV6SpeedLimitCap, REFRESH_FRAMES


class FakeParams:
  def __init__(self, enabled=False, offset=0, metric=False):
    self.values = {"EV6SpeedLimit": enabled, "EV6SpeedLimitOffset": offset, "IsMetric": metric}

  def get_bool(self, key, block=False):
    return bool(self.values[key])

  def get(self, key, block=False, return_default=False):
    return self.values[key]


def mph(x):
  return x * CV.MPH_TO_MS


class TestEV6SpeedLimitCap(unittest.TestCase):
  def cap(self, params):
    return EV6SpeedLimitCap(params)

  def test_off_by_default_changes_nothing(self):
    c = self.cap(FakeParams(enabled=False, offset=-5))
    self.assertEqual(c.cap_kph(100., mph(45)), 100.)

  def test_no_valid_limit_changes_nothing(self):
    c = self.cap(FakeParams(enabled=True))
    self.assertEqual(c.cap_kph(100., 0.), 100.)

  def test_caps_at_posted_limit_when_on(self):
    c = self.cap(FakeParams(enabled=True))
    self.assertAlmostEqual(c.cap_kph(100., mph(45)), 45 * CV.MPH_TO_KPH, places=3)

  def test_never_raises_the_set_speed(self):
    c = self.cap(FakeParams(enabled=True, offset=20))
    self.assertEqual(c.cap_kph(50., mph(45)), 50.)  # limit plus offset is above the set speed: unchanged

  def test_offset_is_in_mph_when_imperial(self):
    c = self.cap(FakeParams(enabled=True, offset=5, metric=False))
    self.assertAlmostEqual(c.cap_kph(150., mph(45)), 50 * CV.MPH_TO_KPH, places=3)

  def test_offset_is_in_kmh_when_metric(self):
    c = self.cap(FakeParams(enabled=True, offset=-5, metric=True))
    self.assertAlmostEqual(c.cap_kph(150., mph(45)), 45 * CV.MPH_TO_KPH - 5, places=3)

  def test_floor_is_the_cruise_minimum_and_never_above_the_set_speed(self):
    c = self.cap(FakeParams(enabled=True, offset=-40))
    self.assertEqual(c.cap_kph(60., mph(25)), V_CRUISE_MIN)
    self.assertEqual(c.cap_kph(5., mph(25)), 5.)

  def test_param_change_is_picked_up_after_refresh(self):
    params = FakeParams(enabled=False)
    c = self.cap(params)
    self.assertEqual(c.cap_kph(100., mph(45)), 100.)
    params.values["EV6SpeedLimit"] = True
    last = None
    for _ in range(REFRESH_FRAMES + 1):
      last = c.cap_kph(100., mph(45))
    self.assertAlmostEqual(last, 45 * CV.MPH_TO_KPH, places=3)


if __name__ == "__main__":
  unittest.main()
