import unittest

from opendbc.car.hyundai.tests.test_ev6_long_profile import wind_cp
from opendbc.car.structs import car
from opendbc.safety.tests.test_hyundai_ev6_hda2_long import TestHyundaiEv6Hda2Long
from openpilot.cereal import log
from openpilot.selfdrive.car.car_events import CarEvents
from openpilot.selfdrive.selfdrived.events import ET, EVENTS

ButtonType = car.CarState.ButtonEvent.Type
EventName = log.OnroadEvent.EventName


def events(CP, button, pressed=True):
  cs = car.CarState(canValid=True, gearShifter='drive', cruiseState={'available': True}, buttonEvents=[{'type': button, 'pressed': pressed}])
  return CarEvents(CP).update(cs, car.CarState(), car.CarControl()).names


class TestMainButton(unittest.TestCase):
  def test_it_disengages_like_cancel(self):
    self.assertIn(ET.USER_DISABLE, EVENTS[EventName.buttonCancel])
    for button in (ButtonType.mainCruise, ButtonType.cancel):
      for pressed in (True, False):
        self.assertIn(EventName.buttonCancel, events(wind_cp(), button, pressed))

  def test_other_buttons_dont(self):
    for button in (ButtonType.accelCruise, ButtonType.decelCruise, ButtonType.gapAdjustCruise, ButtonType.altButton2, ButtonType.lkas):
      self.assertNotIn(EventName.buttonCancel, events(wind_cp(), button))

  def test_the_cars_own_cruise_is_left_alone(self):
    self.assertNotIn(EventName.buttonCancel, events(wind_cp(alpha_long=False), ButtonType.mainCruise))

  def test_the_panda_stops_on_the_same_buttons(self):
    t = TestHyundaiEv6Hda2Long('test_exact_selector')
    t.setUpClass()
    for press in ({'main_button': 1}, {'normal_main_button': 1}):
      t.setUp()
      t.safety.set_controls_allowed(True)
      t._rx(t._button_msg(0))
      self.assertTrue(t.safety.get_controls_allowed())
      t._rx(t._button_msg(0, **press))
      self.assertFalse(t.safety.get_controls_allowed())


if __name__ == "__main__":
  unittest.main()
