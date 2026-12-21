import unittest

from opendbc.car import structs
from openpilot.selfdrive.selfdrived.ev6_bookmark import star_bookmark_pressed

ButtonType = structs.CarState.ButtonEvent.Type


def cs(*events):
  return structs.CarState(buttonEvents=[structs.CarState.ButtonEvent(pressed=p, type=t) for p, t in events])


class TestEV6StarBookmark(unittest.TestCase):
  def test_star_press_bookmarks(self):
    self.assertTrue(star_bookmark_pressed(cs((True, ButtonType.altButton2))))

  def test_star_release_does_not_bookmark(self):
    self.assertFalse(star_bookmark_pressed(cs((False, ButtonType.altButton2))))

  def test_no_other_button_bookmarks(self):
    for t in (ButtonType.accelCruise, ButtonType.decelCruise, ButtonType.gapAdjustCruise, ButtonType.cancel,
              ButtonType.mainCruise, ButtonType.lkas, ButtonType.leftBlinker, ButtonType.unknown):
      self.assertFalse(star_bookmark_pressed(cs((True, t))), t)

  def test_no_events(self):
    self.assertFalse(star_bookmark_pressed(cs()))


if __name__ == "__main__":
  unittest.main()
