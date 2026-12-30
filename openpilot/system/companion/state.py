"""What the comma is doing, as far as the phone's requests depend on it, and when a copy has to wait."""
from __future__ import annotations

import time
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

PORT = 5710        # HTTPS, the comma is always the server
HELLO_PORT = 5711  # UDP on the phone: "a comma is here", sent to the gateway when the phone is the hotspot
PROTOCOL = 1

LOW_BATTERY_MARGIN_MV = 200  # as the SSD copier: stop this far above the parked shutdown cutoff
CUTOFF_MV = 11800
MEMORY_LIMIT_PCT = 90
STALE_S = 10.0  # no news from openpilot for this long: assume a drive


@dataclass(frozen=True)
class CommaState:
  """One reading. The defaults are the careful ones: nothing known counts as driving and engaged."""
  started: bool = True
  engaged: bool = True
  voltage_mv: float | None = None
  thermal: str = 'ok'          # ok, overheated or critical
  temp_c: float | None = None
  memory_pct: int = 0
  network: str = 'none'
  metered: bool = False
  longitudinal: bool = False   # openpilot controls gas and brakes on this car
  pcm_cruise: bool = True
  alpha_long_available: bool = False
  release: bool = False
  model: dict[str, Any] | None = None  # {'phase', 'name', 'active'} of the Jetlink model
  ssd: dict[str, Any] | None = None
  alerts: tuple[str, ...] = ()
  versions: dict[str, str] = field(default_factory=dict)

  @property
  def driving(self) -> str:
    return 'parked' if not self.started else 'engaged' if self.engaged else 'driving'


def hold_reason(s: CommaState) -> str | None:
  """Why no recording may be read now, or None. 'driving' also covers a comma whose state is unknown."""
  if s.started:
    return 'driving'
  if s.voltage_mv is not None and s.voltage_mv < CUTOFF_MV + LOW_BATTERY_MARGIN_MV:
    return 'low_battery'
  if s.thermal != 'ok':
    return 'hot'
  if s.memory_pct >= MEMORY_LIMIT_PCT:
    return 'low_memory'
  return None


class StateHolder:
  """The latest state, read by every request. A state nobody refreshed is not trusted."""

  def __init__(self, clock: Callable[[], float] = time.monotonic, stale_s: float = STALE_S):
    self._clock = clock
    self._stale_s = stale_s
    self._state = CommaState()
    self._at = float('-inf')

  def set(self, state: CommaState) -> None:
    self._state, self._at = state, self._clock()

  def get(self) -> CommaState:
    return self._state if self._clock() - self._at < self._stale_s else CommaState()
