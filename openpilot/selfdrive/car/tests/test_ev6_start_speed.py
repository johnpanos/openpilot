import itertools
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from opendbc.car.structs import car
from openpilot.common.constants import CV
from openpilot.selfdrive.car import ev6_experiments
from openpilot.selfdrive.car.card import Car
from openpilot.selfdrive.car.cruise import IMPERIAL_INCREMENT, V_CRUISE_UNSET, VCruiseHelper
from openpilot.selfdrive.car.ev6_experiments import CardExperiments, LiveSwitches, card_keys, read_start_kph
from openpilot.selfdrive.car.ev6_start_speed import FORGET_M, StartSpeed

ButtonType = car.CarState.ButtonEvent.Type
MPH = CV.MPH_TO_MS


def state(mph=30.0, button=None, pressed=False, limit=0.0):
  cs = car.CarState(vEgo=mph * MPH, cruiseState={'available': True, 'speedLimit': limit * MPH})
  if button is not None:
    cs.buttonEvents = [car.CarState.ButtonEvent(type=button, pressed=pressed)]
  return cs


def shown(helper):
  return round(helper.v_cruise_kph * CV.KPH_TO_MPH)


class TestStartSpeed(unittest.TestCase):
  def _seen(self, mph):
    s = StartSpeed()
    s.update(mph * MPH, 10.0, 0.01)
    return s

  def test_every_limit_starts_at_exactly_that_number(self):
    for mph in range(15, 90, 5):
      helper = VCruiseHelper(car.CarParams(pcmCruise=False))
      helper.initialize_v_cruise(state(30, ButtonType.decelCruise), 40, self._seen(mph).kph)
      self.assertEqual(shown(helper), mph)

  def test_only_real_limits_count(self):
    for mph in (0, 1, 5, 10, 33, 90, 120, 252, 255):
      self.assertIsNone(self._seen(mph).kph, mph)

  def test_forgotten_after_half_a_mile_of_driving_and_not_while_standing(self):
    s = self._seen(65)
    for _ in range(100_000):
      s.update(0.0, 0.0, 0.01)
    self.assertIsNotNone(s.kph)
    n = 0
    while s.kph is not None:
      s.update(0.0, 20.0, 0.01)
      n += 1
    self.assertAlmostEqual(n * 0.2, FORGET_M, delta=1.0)
    s.update(35 * MPH, 20.0, 0.01)
    self.assertEqual(round(s.kph * CV.KPH_TO_MPH), 35)

  def test_the_newest_limit_wins(self):
    s = self._seen(65)
    s.update(25 * MPH, 10.0, 0.01)
    self.assertEqual(round(s.kph * CV.KPH_TO_MPH), 25)

  def test_without_one_it_is_todays_start(self):
    for mph, initial, button, before in itertools.product((0, 20, 45, 80), (40, 88), (ButtonType.decelCruise, ButtonType.accelCruise, None),
                                                          (V_CRUISE_UNSET, 72.4)):
      results = []
      for args in ((), (None,)):
        helper = VCruiseHelper(car.CarParams(pcmCruise=False))
        helper.v_cruise_kph = helper.v_cruise_kph_last = before
        helper.initialize_v_cruise(state(mph, button), initial, *args)
        results.append((helper.v_cruise_kph, helper.v_cruise_cluster_kph))
      self.assertEqual(*results)

  def test_resume_keeps_the_drivers_speed(self):
    helper = VCruiseHelper(car.CarParams(pcmCruise=False))
    helper.v_cruise_kph = helper.v_cruise_kph_last = 80.5
    helper.initialize_v_cruise(state(30, ButtonType.accelCruise), 40, self._seen(65).kph)
    self.assertEqual(helper.v_cruise_kph, 80.5)

  def test_engaged_a_new_limit_does_nothing_and_the_buttons_work(self):
    helper, s = VCruiseHelper(car.CarParams(pcmCruise=False)), self._seen(45)
    helper.initialize_v_cruise(state(40, ButtonType.decelCruise), 40, s.kph)
    start = helper.v_cruise_kph
    for limit in (25, 65, 0, 35):
      for _ in range(100):
        s.update(limit * MPH, 18.0, 0.01)
        helper.update_v_cruise(state(40, limit=limit), True, False)
      self.assertEqual(helper.v_cruise_kph, start)
    for pressed in (True, False):
      helper.update_v_cruise(state(40, ButtonType.accelCruise, pressed), True, False)
    self.assertAlmostEqual(helper.v_cruise_kph, start + IMPERIAL_INCREMENT, places=1)


class TestThroughCard(unittest.TestCase):
  """card's own state_update, step by step, with the CAN side replaced."""

  def _drive(self, on: bool | None, steps, star=False, raw=False):
    card = Car.__new__(Car)
    card.CP = car.CarParams(pcmCruise=False)
    card.can_sock, card.is_metric, card.initial_cruise_speed, card.can_rcv_cum_timeout_counter = None, False, 40, 0
    card.RI = SimpleNamespace(update=lambda c: None)
    card.start_speed, card.v_cruise_helper = StartSpeed(), VCruiseHelper(card.CP)
    card.ev6_switches = None if on is None else SimpleNamespace(active=CardExperiments(limit_start=on, star_limit=star))
    card.ev6_raw = SimpleNamespace(has_button=raw)
    card.CC_prev, card.CS_prev = SimpleNamespace(enabled=False), state()
    speeds = []
    with patch('openpilot.selfdrive.car.card.messaging.drain_sock_raw', return_value=[b'']), \
         patch('openpilot.selfdrive.car.card.can_capnp_to_list', return_value=[]):
      for enabled, cs in steps:
        cc = SimpleNamespace(enabled=enabled)
        card.sm = type('SM', (), {'update': lambda s, t: None, '__getitem__': lambda s, k, cc=cc: cc})()
        card.CI = SimpleNamespace(update=lambda c, cs=cs: cs)
        out, _ = card.state_update()
        card.CC_prev, card.CS_prev = cc, out
        speeds.append(round(out.vCruise, 1))
    return speeds

  @staticmethod
  def _steps():
    limits = [45] * 50 + [0] * 50
    yield from ((False, state(38, limit=x)) for x in limits)
    yield False, state(38, ButtonType.decelCruise)
    yield from ((True, state(38, limit=x)) for x in [0] * 20 + [25] * 50 + [65] * 50)
    yield from ((False, state(38, limit=65)) for _ in range(20))
    yield False, state(38, ButtonType.decelCruise)
    yield from ((True, state(38)) for _ in range(20))

  def test_on_it_starts_at_the_limit_and_then_stays(self):
    speeds = self._drive(True, self._steps())
    self.assertEqual(set(speeds[101:221]), {72.4})   # 45 mph all the way, past a 25 and a 65
    self.assertEqual(set(speeds[-20:]), {104.6})     # the next engagement starts at the 65

  def test_off_is_todays_openpilot(self):
    off, other_car = self._drive(False, self._steps()), self._drive(None, self._steps())
    self.assertEqual(off, other_car)
    self.assertEqual(set(off[101:221]), {61.0})      # 38 mph, the speed driven


class TestStarButton(TestThroughCard):
  STAR = ButtonType.altButton2

  def _run(self, limit=45, star=True, raw=False, forget=False, button=None, on=False):
    button = self.STAR if button is None else button
    steps = [(False, state(60, limit=limit))] * 5 + [(False, state(60, ButtonType.decelCruise, limit=limit))] + [(True, state(60, limit=limit))] * 20
    steps += [(True, state(60))] * (4000 if forget else 1)
    steps += [(True, state(60, button, True)), (True, state(60, button, False))] + [(True, state(60, limit=65))] * 20
    return self._drive(on, steps, star=star, raw=raw)

  def test_a_press_goes_to_the_limit_and_stays(self):
    for limit in (25, 45, 65):
      speeds = self._run(limit)
      self.assertEqual(speeds[26], 97.0)  # 60 mph, as driven
      self.assertEqual({round(s * CV.KPH_TO_MPH) for s in speeds[27:]}, {limit})

  def test_nothing_happens_otherwise(self):
    for kw in ({'star': False}, {'limit': 0}, {'forget': True}, {'raw': True}, {'on': None},
               {'button': ButtonType.gapAdjustCruise}, {'button': ButtonType.mainCruise}):
      self.assertEqual(set(self._run(**kw)[10:]), {97.0}, kw)

  def test_not_while_disengaged(self):
    steps = [(False, state(60, limit=45))] * 5 + [(False, state(60, self.STAR, True, limit=45))] + [(False, state(60, limit=45))] * 5
    self.assertEqual(set(self._drive(False, steps, star=True)), {float(V_CRUISE_UNSET)})


class TestShownBeforeEngaging(unittest.TestCase):
  def setUp(self):
    folder = tempfile.TemporaryDirectory()
    self.addCleanup(folder.cleanup)
    self.dir, self.now, self.saved, self.kph = Path(folder.name) / 'a', 50.0, set(), 104.6
    params = SimpleNamespace(get_bool=lambda k: k in self.saved)
    self.live = LiveSwitches('card', CardExperiments(), lambda: ev6_experiments.read_card(params), card_keys, self.dir, lambda: self.now,
                             start_kph=lambda: self.kph)

  def _shown(self):
    return read_start_kph(self.dir, lambda: self.now)

  def test_only_with_the_switch_in_use_and_never_out_of_date(self):
    self.live.follow()
    self.assertIsNone(self._shown())
    self.saved.add(ev6_experiments.LIMIT_START.key)
    self.live.follow()
    self.assertFalse(self.live.step(engaged=True))
    self.live.follow()
    self.assertIsNone(self._shown())
    self.assertTrue(self.live.step(engaged=False))
    self.live.follow()
    self.assertEqual(self._shown(), 104.6)
    self.kph = 40.2  # shown at once, not at the next second
    self.live.follow()
    self.assertEqual(self._shown(), 40.2)
    self.kph = None
    self.live.follow()
    self.assertIsNone(self._shown())
    self.kph = 40.2
    self.live.follow()
    self.now += 6
    self.assertIsNone(self._shown())
    for text in ('', '{}', 'null', '[]', json.dumps({'t': self.now, 'active': None, 'start_kph': 5})):
      (self.dir / 'card.json').write_text(text)
      self.assertIsNone(self._shown())


if __name__ == "__main__":
  unittest.main()
