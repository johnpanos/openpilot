"""EV6 optional speed-limit cap (off by default, param EV6SpeedLimit).

Caps the planner's cruise set speed at the car camera's posted limit plus EV6SpeedLimitOffset. The cap only ever
lowers the set speed: it is applied as a min() on the planner input, so the user's set speed is never raised and the
cruise helper's state is untouched. speedLimit is 0 when the car has no valid, fresh limit, and then nothing changes.
"""
from openpilot.common.constants import CV
from openpilot.common.params import Params
from openpilot.selfdrive.car.cruise import V_CRUISE_MIN

PARAM_ENABLED = "EV6SpeedLimit"
PARAM_OFFSET = "EV6SpeedLimitOffset"  # in the user's display units (mph, or km/h when IsMetric)


class EV6SpeedLimitCap:
  """The settings are read once, when plannerd starts for a drive."""

  def __init__(self, params=None):
    params = params if params is not None else Params()
    self.enabled = params.get_bool(PARAM_ENABLED)
    offset = float(params.get(PARAM_OFFSET, return_default=True) or 0)  # in the user's display units
    self.offset_kph = offset if params.get_bool("IsMetric") else offset * CV.MPH_TO_KPH

  def cap_kph(self, v_cruise_kph: float, speed_limit_ms: float) -> float:
    """Returns the planner set speed in km/h after the cap. Unchanged when off, without a valid limit, or above it."""
    if not self.enabled or speed_limit_ms <= 0.:
      return v_cruise_kph
    limit_kph = speed_limit_ms * CV.MS_TO_KPH + self.offset_kph
    # never below the cruise minimum, and never above the set speed the user chose
    return min(v_cruise_kph, max(limit_kph, V_CRUISE_MIN))
