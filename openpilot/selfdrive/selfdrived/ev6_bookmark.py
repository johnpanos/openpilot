"""EV6 Wind long star button as a bookmark: the car port reports the press as the altButton2 button event.

Only that one event type counts, and no other Hyundai port produces it. The UI bookmark path publishes both
bookmarkButton and userBookmark. The event marker listens to both, and bookmarkButton alone is enough here.
"""
from opendbc.car import structs

ButtonType = structs.CarState.ButtonEvent.Type
STAR_BUTTON_TYPE = ButtonType.altButton2  # matches opendbc carstate WIND_STAR_BUTTON


def star_bookmark_pressed(CS) -> bool:
  return any(b.pressed and b.type == STAR_BUTTON_TYPE for b in CS.buttonEvents)
