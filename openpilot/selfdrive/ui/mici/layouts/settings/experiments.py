from openpilot.selfdrive.car.ev6_experiments import EXPERIMENTS
from openpilot.selfdrive.ui.mici.widgets.button import BigParamControl
from openpilot.selfdrive.ui.ui_state import ui_state
from openpilot.system.ui.widgets.scroller import NavScroller


class ExperimentsLayoutMici(NavScroller):
  """The EV6 experiments. They are read when a drive starts, so they can only be changed with the car off."""

  def __init__(self):
    super().__init__()
    self._toggles = []
    for experiment in EXPERIMENTS:
      toggle = BigParamControl(experiment.title, experiment.key, description=experiment.description + "\nChange it with the car off.")
      toggle.set_enabled(ui_state.is_offroad)
      self._toggles.append((experiment.key, toggle))
    self._scroller.add_widgets([toggle for _, toggle in self._toggles])
    ui_state.add_settings_changed_callback(self._refresh)

  def show_event(self):
    super().show_event()
    self._refresh()

  def _refresh(self):
    for key, toggle in self._toggles:
      toggle.set_checked(ui_state.params.get_bool(key))
