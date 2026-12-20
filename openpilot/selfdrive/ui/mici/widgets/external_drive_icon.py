"""Home status-bar icon for the external drive (USB SSD): a drive body with a status light that pulses
while copying. While copying with an estimate, the body widens to hold the time left and fills from the
left as the copy progresses. Hidden when no drive is plugged in."""
import math

import raylib_nb as rl

from openpilot.system.ui.lib.application import gui_app, FontWeight
from openpilot.system.ui.lib.text_measure import measure_text_cached
from openpilot.system.ui.widgets import Widget

COLORS = {"ok": rl.Color(70, 200, 110, 255), "busy": rl.Color(255, 255, 255, 230),
          "warn": rl.Color(255, 176, 46, 255), "bad": rl.Color(235, 70, 70, 255)}
HEIGHT = 42
WIDTH = 52
FONT_SIZE = 26


def _state() -> tuple[str, str, float | None]:
  """(tone, label, progress); never lets a drive status problem break Home."""
  try:
    from openpilot.selfdrive.ui.extstorage_view import shared
    view = shared().view()
    return view.tone, (view.short if view.tone != "none" else ""), view.progress
  except Exception:
    return "none", "", None


class ExternalDriveIcon(Widget):
  def __init__(self):
    super().__init__()
    self._font = gui_app.font(FontWeight.ROMAN)
    self._tone, self._label, self._progress = "none", "", None
    self.set_rect(rl.Rectangle(0, 0, WIDTH, HEIGHT))
    self.set_enabled(False)
    # The status bar skips hidden widgets entirely, so the state is refreshed by the visibility check itself.
    self.set_visible(self._refresh)

  def _refresh(self) -> bool:
    self._tone, self._label, self._progress = _state()
    width = WIDTH
    if self._label:
      width = measure_text_cached(self._font, self._label, FONT_SIZE).x + 52
    if width != self._rect.width:
      self.set_rect(rl.Rectangle(self._rect.x, self._rect.y, width, HEIGHT))
    return self._tone in COLORS

  def _render(self, _):
    color = COLORS.get(self._tone)
    if color is None:
      return
    rect = self._rect
    light = color
    if self._tone == "busy":
      light = rl.Color(color.r, color.g, color.b, int(255 * (0.35 + 0.65 * (0.5 - 0.5 * math.cos(rl.get_time() * 6)))))
    line = max(2.0, rect.height * 0.07)
    if self._label:
      body = rl.Rectangle(rect.x, rect.y + rect.height * 0.14, rect.width, rect.height * 0.72)
      if self._progress is not None:
        done = max(0.0, min(1.0, self._progress)) * body.width
        if done > 0:
          rl.draw_rectangle_rounded(rl.Rectangle(body.x, body.y, max(done, body.height * 0.5), body.height), 0.35, 8,
                                    rl.Color(color.r, color.g, color.b, 70))
      rl.draw_rectangle_rounded_lines_ex(body, 0.35, 8, line, color)
      size = measure_text_cached(self._font, self._label, FONT_SIZE)
      rl.draw_text_ex(self._font, self._label, rl.Vector2(body.x + 14, body.y + (body.height - size.y) / 2), FONT_SIZE, 0, color)
      rl.draw_circle_v(rl.Vector2(body.x + body.width - 17, body.y + body.height / 2), max(2.0, rect.height * 0.08), light)
      return
    body = rl.Rectangle(rect.x, rect.y + rect.height * 0.22, rect.width, rect.height * 0.56)
    rl.draw_rectangle_rounded_lines_ex(body, 0.35, 8, line, color)
    rl.draw_circle_v(rl.Vector2(body.x + body.width * 0.78, body.y + body.height / 2), max(2.0, rect.height * 0.08), light)
    rl.draw_rectangle_rec(rl.Rectangle(body.x + body.width * 0.18, body.y + body.height * 0.42,
                                       body.width * 0.38, max(2.0, body.height * 0.16)), color)
