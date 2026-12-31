"""EV6 experiment: engaging starts at the last speed limit the car's camera read, instead of the usual starting speed.

It is used once, at the moment of engaging. While engaged nothing here touches the set speed: a new sign doesn't move it and
the buttons work as always. Resume keeps the driver's earlier set speed. The limit is remembered for half a mile after the
camera last showed it. In the recordings it was the same again after 7 in 10 gaps shorter than that, and never after longer
ones, and an old freeway limit must not come back on a side street. With no limit, the usual starting speed applies.
"""
from openpilot.common.constants import CV

FORGET_M = 800.0
LOWEST_MPH, HIGHEST_MPH, STEP_MPH = 15, 85, 5  # anything else isn't a US speed limit


class StartSpeed:
  def __init__(self):
    self.kph: float | None = None
    self._since_m = 0.0

  def update(self, speed_limit_ms: float, v_ego: float, dt: float) -> None:
    mph = round(speed_limit_ms * CV.MS_TO_MPH)
    if LOWEST_MPH <= mph <= HIGHEST_MPH and mph % STEP_MPH == 0:
      self.kph = round(mph * CV.MPH_TO_KPH, 1)
      self._since_m = 0.0
    elif self.kph is not None:
      self._since_m += max(v_ego, 0.0) * dt
      if self._since_m > FORGET_M:
        self.kph = None
