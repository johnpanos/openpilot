import unittest
from types import SimpleNamespace

from opendbc.car.hyundai.ev6_experiments import SteeringExperiments
from openpilot.common.params import Params
from openpilot.common.test import OpenpilotTestCase
from openpilot.selfdrive.car import ev6_experiments
from openpilot.selfdrive.car.ev6_experiments import EXPERIMENTS, apply_steering


def car():
  return SimpleNamespace(CC=SimpleNamespace(wind_lateral=SimpleNamespace(experiments=SteeringExperiments())))


class TestEV6Experiments(OpenpilotTestCase):
  def test_every_experiment_is_a_known_setting_and_off(self):
    params = Params()
    self.assertEqual(len({e.key for e in EXPERIMENTS}), len(EXPERIMENTS))
    for e in EXPERIMENTS:
      self.assertTrue(params.check_key(e.key))
      self.assertFalse(ev6_experiments.enabled(e, params), e.key)
      self.assertFalse(params.get_default_value(e.key), e.key)

  def test_a_new_install_steers_as_driven(self):
    self.assertEqual(apply_steering(car(), Params()), SteeringExperiments(False, False, False, False))

  def test_each_setting_turns_on_only_its_own_experiment(self):
    for key, field in (("EV6StrongSteering", "wheel_correction"), ("EV6SpeedLimit", "hands_off_strength"),
                       ("EV6CommandCap", "command_cap"), ("EV6TorqueFilter", "torque_filter")):
      params = SimpleNamespace(get_bool=lambda k, on=key: k == on)
      self.assertEqual(apply_steering(car(), params), SteeringExperiments(**{field: True}))

  def test_other_cars_are_left_alone(self):
    for CC in (None, SimpleNamespace(), SimpleNamespace(wind_lateral=None)):
      self.assertIsNone(apply_steering(SimpleNamespace(CC=CC), Params()))


if __name__ == "__main__":
  unittest.main()
