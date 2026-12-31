"""One list of the EV6 experiments. Each is a saved setting, off by default, shown under settings > experiments.

Settings are read once, when card and plannerd start for a drive, and the screen locks them while the car is on. Every
recording stores all settings at its start (initData), so a drive always shows what was on. Bug fixes don't belong here,
and neither does anything that needs a different panda limit.

To add one: a line here, a key in params_keys.h, and the code that asks enabled().
"""
from dataclasses import dataclass

from opendbc.car.hyundai.ev6_experiments import SteeringExperiments


@dataclass(frozen=True)
class Experiment:
  key: str
  title: str
  description: str


# Uses the setting of the removed "stronger steering", so a comma that already has it needs no compile
WHEEL_CORRECTION = Experiment("EV6StrongSteering", "wheel sensor steering",
                              "Above 22 mph, checks the wheel's own angle sensor and slowly corrects the steering to match the driving model. " +
                              "Replaces the fixed boost. Pauses when it feels a hand. Never driven.")
# Uses the setting of the removed speed limit cap, for the same reason
HANDS_OFF_STRENGTH = Experiment("EV6SpeedLimit", "hands-off strength",
                                "Above 22 mph, slowly raises steering strength to 95% while no hand is on the wheel. " +
                                "With a hand on, the strength is as before. Never driven below 45 mph.")
COMMAND_CAP = Experiment("EV6CommandCap", "steering speed cap",
                         "Moves the wheel at most 220 degrees a second, in even steps. Aims to stop the brief steering dropouts in tight turns. Never driven.")
TORQUE_FILTER = Experiment("EV6TorqueFilter", "steering shake filter",
                           "Keeps sensor shake from weakening the steering below 45 mph. A light touch may take longer to register. Never driven.")
STEADY_STOPS = Experiment("EV6SteadyStops", "steadier stops",
                          "Brakes evenly to a stop the driving model has planned, with no car ahead. Never driven.")

EXPERIMENTS = (COMMAND_CAP, TORQUE_FILTER, WHEEL_CORRECTION, HANDS_OFF_STRENGTH, STEADY_STOPS)


def enabled(experiment: Experiment, params) -> bool:
  return params.get_bool(experiment.key)


def apply_steering(CI, params) -> SteeringExperiments | None:
  """Gives the car port its steering experiments. Does nothing on a car or profile without the EV6 long steering."""
  lateral = getattr(CI.CC, 'wind_lateral', None)
  if lateral is None:
    return None
  lateral.experiments = SteeringExperiments(command_cap=enabled(COMMAND_CAP, params), wheel_correction=enabled(WHEEL_CORRECTION, params),
                                            hands_off_strength=enabled(HANDS_OFF_STRENGTH, params),
                                            torque_filter=enabled(TORQUE_FILTER, params))
  return lateral.experiments
