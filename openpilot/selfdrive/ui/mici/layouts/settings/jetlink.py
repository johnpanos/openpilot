import time

from openpilot import jetlink_adapter
from openpilot.selfdrive.ui.mici.widgets.button import BigButton, BigMultiParamToggle
from openpilot.selfdrive.ui.ui_state import ui_state
from openpilot.system.ui.widgets.scroller import NavScroller

# JetlinkLink's index into jetlink's MODES: 0 off, 1 USB, 2 iOS. Wi-Fi (3) is set over SSH only
LINK_MODES = ['off', 'usb', 'iphone']
STATUS_PERIOD_S = 0.2  # the status is files and params; five times a second is plenty


class JetlinkLinkToggle(BigMultiParamToggle):
  def _load_value(self):
    # a Wi-Fi link set over SSH is not offered: show it as off rather than fail
    link = self._params.get(self._param) or 0
    self.set_value(self._options[link if link < len(self._options) else 0])


class JetlinkLayoutMici(NavScroller):
  def __init__(self):
    super().__init__()
    self._hooks = jetlink_adapter.hooks()
    self._next_status_t = 0.

    self._link_toggle = JetlinkLinkToggle("jetlink", "JetlinkLink", LINK_MODES,
                                          description="Run the large driving model on a Jetson or an iPhone over the USB-C port.\n" +
                                                      "Takes effect on the next drive.\n" +
                                                      "Use the comma's own power port while it is on.")
    self._status_btn = BigButton("status", "")
    self._model_btn = BigButton("big model", "", description="The model is chosen on the Jetson or in its app.")

    self._scroller.add_widgets([
      self._link_toggle,
      self._status_btn,
      self._model_btn,
    ])
    ui_state.add_settings_changed_callback(self._link_toggle._load_value)

  def show_event(self):
    super().show_event()
    self._link_toggle._load_value()

  def _update_state(self):
    super()._update_state()
    now = time.monotonic()
    if now >= self._next_status_t:
      self._next_status_t = now + STATUS_PERIOD_S
      self._update_status()

  def _update_status(self):
    status = self._hooks.status()
    if status is None:
      self._status_btn.set_value("unavailable")
      self._model_btn.set_value("")
      return
    self._status_btn.set_value(status.phase)
    self._model_btn.set_value(status.model or status.default_model or "")
