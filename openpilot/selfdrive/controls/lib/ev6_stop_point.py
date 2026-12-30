"""EV6 Wind long: brake steadily to the stop the driving model already plans (red lights, stop signs, no car ahead).

The model plans where to stop, but the acceleration it asks for starts softly and falls behind that plan, so the rest of
the stop needs hard braking (route 0000008b segment 55, 2026-12-20: -0.8 to -1.8 asked where a steady -2.0 was needed).
While the model is already braking for a planned stop, this asks for the constant deceleration that reaches the planned
stop point, v^2 / 2d. It is one more candidate in the planner's min(), so it can only brake more than today, never less.
"""
import numpy as np

MODEL_BRAKING = -0.3    # m/s^2: only join in once the model itself is braking
MIN_SPEED = 3.0         # m/s: below this the model finishes the stop
STOPPED_SPEED = 0.5     # m/s: the plan counts as a stop at or below this speed
MAX_BRAKE = -2.5        # m/s^2: same as the planner's COMFORT_BRAKE; the -3.5 limit is not touched
RAMP = 2.5              # m/s^3: how fast this may build up or let go
CONFIRM_FRAMES = 3      # 20 Hz frames in a row (0.15 s) before it starts
LEAD_CLOSING = 2.0      # m/s: a car being closed on faster than this is left to the lead planner


class EV6StopPoint:
  def __init__(self, dt: float):
    self.dt = dt
    self.reset()

  def reset(self) -> None:
    self.frames = 0
    self.accel: float | None = None

  def target(self, v_ego: float, a_model: float, plan_x, plan_v, lead_present: bool, v_lead: float) -> float | None:
    """The steady deceleration to the planned stop, or None when there is no stop to help with."""
    if a_model >= MODEL_BRAKING or v_ego <= MIN_SPEED or (lead_present and v_lead < v_ego - LEAD_CLOSING):
      return None
    if len(plan_v) == 0 or len(plan_x) != len(plan_v):
      return None
    stopped = np.asarray(plan_v) <= STOPPED_SPEED
    distance = float(plan_x[int(np.argmax(stopped))]) if stopped.any() else np.nan
    if not np.isfinite(distance):
      return None
    return max(-v_ego**2 / (2.0 * max(distance, 1.0)), MAX_BRAKE)

  def update(self, v_ego: float, a_model: float, plan_x, plan_v, lead_present: bool, v_lead: float) -> float | None:
    target = self.target(v_ego, a_model, plan_x, plan_v, lead_present, v_lead)
    self.frames = self.frames + 1 if target is not None else 0
    if self.frames < CONFIRM_FRAMES:
      target = None

    step = RAMP * self.dt
    last = self.accel if self.accel is not None else a_model
    if target is not None and target < a_model:
      self.accel = float(np.clip(target, last - step, last + step))
    elif self.accel is not None:
      self.accel = last + step  # let go smoothly
    if self.accel is not None and self.accel >= a_model:
      self.accel = None
    return self.accel
