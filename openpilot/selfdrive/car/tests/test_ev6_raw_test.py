import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import openpilot.cereal.messaging as messaging
from opendbc.car import structs
from opendbc.car.hyundai.tests.test_ev6_long_lateral import make_cc, make_cs, wind_lateral
from openpilot.common.test import OpenpilotTestCase
from openpilot.selfdrive.car import ev6_raw_test
from openpilot.selfdrive.car.ev6_raw_test import START_BUTTON, SUITES, RawTestHost, choose, chosen, lane_room


def ev6_raw_test_rivals():
  from openpilot.selfdrive.car.ev6_experiments import RAW_TEST_RIVALS
  return RAW_TEST_RIVALS


def model(left=-1.8, right=1.8, prob=0.9):
  line = lambda y: SimpleNamespace(y=[y])  # noqa: E731
  return SimpleNamespace(laneLines=[line(-5), line(left), line(right), line(5)], laneLineProbs=[0.1, prob, prob, 0.1])


class TestRawTestHost(OpenpilotTestCase):
  def setUp(self):
    super().setUp()
    folder = tempfile.TemporaryDirectory()
    self.addCleanup(folder.cleanup)
    patcher = patch.object(ev6_raw_test, 'CHOICE', Path(folder.name) / 'choice')  # tests may run side by side
    patcher.start()
    self.addCleanup(patcher.stop)
    self.lateral = wind_lateral()
    self.host = RawTestHost.create(SimpleNamespace(CC=SimpleNamespace(wind_lateral=self.lateral)))
    self.i = 0

  def _step(self, n=1, engaged=False, button=False, mph=10.0, **cs):
    for _ in range(n):
      self.i += 1
      state = make_cs(v_ego=mph / 2.23694, **cs)
      if button:
        state.out.buttonEvents = [structs.CarState.ButtonEvent(pressed=True, type=START_BUTTON)]
      self.host.before(state.out, engaged)
      active = self.lateral.update(make_cc(enabled=engaged, lat=engaged), state, self.i * 10_000_000, self.i)
      self.host.after()
    return active

  def test_a_start_always_clears_the_choice(self):
    choose('lot-size')
    RawTestHost.create(SimpleNamespace(CC=SimpleNamespace(wind_lateral=self.lateral)))
    self.assertIsNone(chosen())

  def test_other_cars_have_none(self):
    for CC in (None, SimpleNamespace(), SimpleNamespace(wind_lateral=None)):
      self.assertIsNone(RawTestHost.create(SimpleNamespace(CC=CC)))

  def test_nothing_is_attached_until_chosen_and_never_while_engaged(self):
    self._step(200)
    self.assertIsNone(self.lateral.raw)
    choose('lot-size')
    self._step(200, engaged=True)
    self.assertIsNone(self.lateral.raw)
    self._step(60)
    self.assertIsNotNone(self.lateral.raw)
    choose(None)
    self._step(60)
    self.assertIsNone(self.lateral.raw)

  def test_nonsense_choices_are_no_choice(self):
    for text in ('', 'lot', 'road-90', '\x00'):
      ev6_raw_test.CHOICE.write_text(text)
      self.assertIsNone(chosen())
    ev6_raw_test.CHOICE.write_bytes(b'\xff\xfe')
    self.assertIsNone(chosen())

  def test_every_suite_can_be_chosen(self):
    for name in SUITES:
      choose(name)
      self._step(60)
      self.assertEqual(self.lateral.raw.suite_name, name)
      self.assertIn('mph', self.host.text()[1])
    self.assertEqual(set(SUITES), set(self.lateral.raw.suites))

  def test_a_run_is_recorded_step_by_step(self):
    sock = messaging.sub_sock('customReservedRawData0', conflate=False)
    plan = messaging.sub_sock('lateralManeuverPlan', conflate=False)
    choose('lot-size')
    self._step(60)
    self._step(1, engaged=True, button=True)
    rows = []
    for _ in range(1000):
      self._step(1, engaged=True)
      rows += [json.loads(bytes(m.customReservedRawData0)) for m in messaging.drain_sock(sock)]
      if rows and not self.lateral.raw.running:
        break
    self.assertEqual([r['i'] for r in rows], list(range(len(rows))))
    self.assertEqual(rows[-1]['end'], 'good')
    self.assertEqual({r['strength'] for r in rows}, {250})
    self.assertEqual(max(r['angle'] for r in rows), 450)
    self.assertFalse(any(m.valid for m in messaging.drain_sock(plan)))  # controlsd must never steer by it

  def test_a_mistake_removes_the_test_and_nothing_else(self):
    choose('lot-size')
    self._step(60)
    self.host.text = lambda: 1 / 0
    self._step(10)
    self.assertIsNone(self.lateral.raw)
    self._step(200)
    self.assertTrue(self._step(1, engaged=True))

  def test_modes_that_exclude_it_end_it(self):
    for key, _ in ev6_raw_test_rivals():
      choose('lot-size')
      self._step(60)
      self.assertIsNotNone(self.lateral.raw)
      self.host.params = SimpleNamespace(get_bool=lambda k, on=key: k == on)
      self._step(60)
      self.assertIsNone(self.lateral.raw, key)
      self.assertIsNone(chosen())
      choose('lot-size')
      self._step(60)
      self.assertIsNone(self.lateral.raw, key)
      self.host.params = SimpleNamespace(get_bool=lambda k: False)

  def test_lane_room(self):
    self.assertAlmostEqual(lane_room(model()), 0.85)
    self.assertAlmostEqual(lane_room(model(left=-1.2)), 0.25)
    self.assertEqual(lane_room(model(prob=0.2)), -1.0)
    self.assertEqual(lane_room(SimpleNamespace(laneLines=[], laneLineProbs=[])), -1.0)

  def test_a_silent_model_ends_a_road_test(self):
    choose('road-36')
    self._step(60)
    self.lateral.raw.lane_clear = self.lateral.raw.lane_ready = True
    self._step(60, engaged=True, mph=36)
    self.assertFalse(self.lateral.raw.lane_clear or self.lateral.raw.lane_ready)


if __name__ == "__main__":
  unittest.main()
