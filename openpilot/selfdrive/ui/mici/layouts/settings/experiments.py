import time

from openpilot.selfdrive.car.ev6_experiments import EXPERIMENTS, read_active
from openpilot.selfdrive.car import ev6_raw_test
from openpilot.selfdrive.ui.mici.widgets.button import BigButton, BigParamControl
from openpilot.selfdrive.ui.ui_state import ui_state
from openpilot.system.ui.widgets.scroller import NavScroller


ACTIVE_PERIOD_S = 0.5


def active_text(started: bool, on: bool, active: bool | None) -> str:
  """What the drive really uses, under a switch. Nothing with the car off, or when it is simply off."""
  if not started or (not on and not active):
    return ''
  if active is None:
    return 'not used on this drive'
  if on:
    return 'active' if active else 'starts when not engaged'
  return 'active until not engaged'


class ExperimentsLayoutMici(NavScroller):
  """The EV6 experiments. They can change while openpilot is not engaged, with the car on or off."""

  def __init__(self):
    super().__init__()
    self._toggles = []
    self._next_t = 0.0
    for experiment in EXPERIMENTS:
      toggle = BigParamControl(experiment.title, experiment.key, description=experiment.description + "\nChange it while openpilot is not engaged.")
      toggle.set_enabled(lambda: not ui_state.engaged)
      self._toggles.append((experiment.key, toggle))
    self._raw_btn = BigButton("raw steering test", "off", description="Sends planned steering straight to the car and records it. " +
                              "Each tap picks the next test. Choose it with the car on and openpilot not engaged. The star button starts it. " +
                              "A hand, the brake or the star button stops it. Off again at the next start.")
    self._raw_btn.set_click_callback(self._next_raw_test)
    self._raw_btn.set_enabled(lambda: ui_state.started and not ui_state.engaged)
    self._scroller.add_widgets([toggle for _, toggle in self._toggles] + [self._raw_btn])
    ui_state.add_settings_changed_callback(self._refresh)

  def _next_raw_test(self):
    names = [None, *ev6_raw_test.SUITES]
    ev6_raw_test.choose(names[(names.index(ev6_raw_test.chosen()) + 1) % len(names)])

  def _update_state(self):
    super()._update_state()
    self._raw_btn.set_value(ev6_raw_test.SUITES.get(ev6_raw_test.chosen(), "off"))
    now = time.monotonic()
    if now < self._next_t:
      return
    self._next_t = now + ACTIVE_PERIOD_S
    active = read_active() if ui_state.started else {}
    for key, toggle in self._toggles:
      text = active_text(ui_state.started, toggle._checked, active.get(key))
      if text != toggle.value:
        toggle.set_value(text)

  def show_event(self):
    super().show_event()
    self._refresh()

  def _refresh(self):
    for key, toggle in self._toggles:
      toggle.set_checked(ui_state.params.get_bool(key))
