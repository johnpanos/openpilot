"""Compact Device child for the external drive: live status, space, last copy and Eject."""

from __future__ import annotations

from collections.abc import Callable

from openpilot.selfdrive.ui.extstorage_view import DriveStatus, DriveView, shared
from openpilot.system.ui.lib.application import gui_app
from openpilot.system.ui.widgets.scroller import NavScroller
from openpilot.selfdrive.ui.mici.widgets.button import BigButton, BigPillButton, GreyBigButton


def _live(cls):
  """A button whose title and value follow source() every frame (changing only when they differ)."""
  class Live(cls):
    def __init__(self, source: Callable[[], tuple[str, str]], *args, **kwargs):
      text, value = source()
      super().__init__(text, value, *args, **kwargs)
      self._source = source

    def _update_state(self):
      super()._update_state()
      text, value = self._source()
      if text != self.text:
        self.set_text(text)
      if value != self.value:
        self.set_value(value)
  Live.__name__ = f'Live{cls.__name__}'
  return Live


LiveBigButton = _live(BigButton)
LiveGreyBigButton = _live(GreyBigButton)


class EjectButton(BigPillButton):
  """Eject while the drive is mounted; green "safe to unplug" once it may be pulled out."""

  def __init__(self, status: DriveStatus):
    self._status = status
    super().__init__(self._label_for(status.view()))
    self.set_click_callback(self._clicked)

  @staticmethod
  def _label_for(view: DriveView) -> str:
    return 'eject' if view.can_eject else 'safe to unplug' if view.safe else 'eject'

  def _clicked(self) -> None:
    if self._status.view().can_eject:
      self._status.eject()

  def _update_state(self):
    super()._update_state()
    view = self._status.view()
    label = self._label_for(view)
    if label != self.text:
      self.set_text(label)
    self.set_green(view.safe and not view.can_eject)
    self._disabled_background = not view.can_eject and not view.safe
    # Enabled while safe too, so it draws green; tapping it then does nothing (see _clicked).
    self.set_enabled(view.can_eject or view.safe)


class ExternalDriveCompact:
  def __init__(self, status: DriveStatus | None = None):
    self.status = status or shared()

  def entry_button(self) -> BigButton:
    def entry() -> tuple[str, str]:
      view = self.status.view()
      return 'external drive', f'{view.title}, {view.eta}' if view.eta else view.title
    button = LiveBigButton(entry)
    button.set_click_callback(self.open)
    return button

  def cards(self) -> list:
    def status() -> tuple[str, str]:
      view = self.status.view()
      # A warning matters more than the detail; the time left is also on the speed card and the menu entry.
      return view.title, view.warnings[0] if view.warnings else view.detail

    def speed() -> tuple[str, str]:
      view = self.status.view()
      if view.speed:
        now = f'{view.speed}, {view.eta}' if view.eta else view.speed
      elif view.title == 'copying':
        now = 'measuring'
      elif view.title == 'checking copies':
        now = 'checking copies'
      else:
        now = 'not copying'
      return 'speed', f'{now}\n{view.link} link' if view.link else now

    def space() -> tuple[str, str]:
      return 'space', self.status.view().space or 'shown while the drive is mounted'

    def last() -> tuple[str, str]:
      return 'last copy', self.status.view().last_copy or 'none since startup'

    return [LiveGreyBigButton(status), EjectButton(self.status), LiveGreyBigButton(speed), LiveGreyBigButton(space),
            LiveGreyBigButton(last)]

  def open(self) -> None:
    page = NavScroller()
    page._scroller.add_widgets(self.cards())
    gui_app.push_widget(page)
