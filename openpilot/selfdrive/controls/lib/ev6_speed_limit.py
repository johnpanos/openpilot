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
REFRESH_FRAMES = 100  # ~5 s at the planner's 20 Hz


class EV6SpeedLimitCap:
  def __init__(self, params=None):
    self.params = params if params is not None else Params()
    self.enabled = False
    self.offset_kph = 0.
    self._frames_since_refresh = REFRESH_FRAMES

  def _refresh(self):
    self.enabled = self.params.get_bool(PARAM_ENABLED)
    if self.enabled:
      offset = float(self.params.get(PARAM_OFFSET, return_default=True) or 0)
      is_metric = self.params.get_bool("IsMetric")
      self.offset_kph = offset if is_metric else offset * CV.MPH_TO_KPH

  def cap_kph(self, v_cruise_kph: float, speed_limit_ms: float) -> float:
    """Returns the planner set speed in km/h after the cap. Unchanged when off, without a valid limit, or above it."""
    self._frames_since_refresh += 1
    if self._frames_since_refresh >= REFRESH_FRAMES:
      self._frames_since_refresh = 0
      self._refresh()
    if not self.enabled or speed_limit_ms <= 0.:
      return v_cruise_kph
    limit_kph = speed_limit_ms * CV.MS_TO_KPH + self.offset_kph
    # never below the cruise minimum, and never above the set speed the user chose
    return min(v_cruise_kph, max(limit_kph, V_CRUISE_MIN))
