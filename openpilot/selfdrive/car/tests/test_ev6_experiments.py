import dataclasses
import itertools
import json
import random
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from opendbc.car.hyundai.ev6_experiments import SteeringExperiments
from opendbc.car.hyundai.tests.test_ev6_long_lateral import make_cc, make_cs, wind_lateral
from openpilot.common.params import Params
from openpilot.common.test import OpenpilotTestCase
from openpilot.selfdrive.car import ev6_experiments
from openpilot.selfdrive.car.ev6_experiments import (EXPERIMENTS, LOG_S, STALE_S, LiveSwitches, apply_steering, read_active,
                                                    read_steering, steering_keys)
from openpilot.selfdrive.ui.mici.layouts.settings.experiments import active_text, choice_text


def car():
  return SimpleNamespace(CC=SimpleNamespace(wind_lateral=SimpleNamespace(experiments=SteeringExperiments())))


class TestEV6Experiments(OpenpilotTestCase):
  def test_every_experiment_is_a_known_setting_and_off(self):
    params = Params()
    self.assertEqual(len({e.key for e in EXPERIMENTS}), len(EXPERIMENTS))
    for e in EXPERIMENTS:
      self.assertTrue(params.check_key(e.key))
      self.assertFalse(ev6_experiments.enabled(e, params), e.key)
      self.assertFalse(params.get_default_value(e.key), e.key)

  def test_a_new_install_steers_as_driven(self):
    self.assertEqual(apply_steering(car(), Params()), SteeringExperiments(False, False, False, False))

  def test_each_setting_turns_on_only_its_own_experiment(self):
    for key, field in (("EV6StrongSteering", "wheel_correction"), ("EV6SpeedLimit", "hands_off_strength"),
                       ("EV6CommandCap", "command_cap"), ("EV6TorqueFilter", "torque_filter")):
      params = SimpleNamespace(get_bool=lambda k, on=key: k == on)
      self.assertEqual(apply_steering(car(), params), SteeringExperiments(**{field: True}))

  def test_other_cars_are_left_alone(self):
    for CC in (None, SimpleNamespace(), SimpleNamespace(wind_lateral=None)):
      self.assertIsNone(apply_steering(SimpleNamespace(CC=CC), Params()))


class TestChoices(OpenpilotTestCase):
  """No experiments exclude each other today, so these group some as if they did."""

  def setUp(self):
    super().setUp()
    three = (ev6_experiments.COMMAND_CAP, ev6_experiments.TORQUE_FILTER, ev6_experiments.STEADY_STOPS)
    self.choice = ev6_experiments.Choice('EV6TestChoice', 'some choice', 'For a test.', three)
    patcher = patch.object(ev6_experiments, 'CHOICES', (self.choice,))
    patcher.start()
    self.addCleanup(patcher.stop)
    self.params = Params()

  def _on(self):
    return {e.key for e in EXPERIMENTS if ev6_experiments.enabled(e, self.params)}

  def test_every_combination_of_saved_settings(self):
    for saved in itertools.product((False, True), repeat=len(EXPERIMENTS)):
      for e, on in zip(EXPERIMENTS, saved, strict=True):
        self.params.put_bool(e.key, on, block=True)
      wanted = {e.key for e, on in zip(EXPERIMENTS, saved, strict=True) if on}
      group = {e.key for e in self.choice.options}
      expected = wanted if len(wanted & group) < 2 else wanted - group  # two rivals: neither, as driven. The rest are untouched
      self.assertEqual(self._on(), expected)
      used = steering_keys(read_steering(self.params))
      self.assertEqual({k for k, on in used.items() if on}, expected - {ev6_experiments.STEADY_STOPS.key, ev6_experiments.LIMIT_START.key})
      self.assertEqual(ev6_experiments.chosen(self.choice, self.params), 0 if len(wanted & group) != 1 else
                       [e.key for e in self.choice.options].index(*(wanted & group)) + 1)

  def test_no_moment_has_two_on(self):
    seen, real = [], self.params
    def put_bool(key, value, block=False):
      real.put_bool(key, value, block=True)
      seen.append(sum(real.get_bool(e.key) for e in self.choice.options))
    store = SimpleNamespace(put_bool=put_bool, get_bool=real.get_bool)
    for a, b in itertools.product(range(4), repeat=2):
      ev6_experiments.choose(self.choice, a, store)
      ev6_experiments.choose(self.choice, b, store)
      self.assertEqual(ev6_experiments.chosen(self.choice, real), b)
    self.assertLessEqual(max(seen), 1)

  def test_the_phone_gets_one_choice_and_the_comma_applies_it(self):
    from openpilot.system.companion.settings_list import Settings, settings
    from openpilot.system.companion.state import CommaState
    keys = [s.key for s in settings()]
    self.assertIn('EV6TestChoice', keys)
    self.assertFalse({e.key for e in self.choice.options} & set(keys))  # not as switches too
    state = CommaState(started=False, engaged=False)
    phone = Settings(self.params)
    for old, new in ((0, 2), (2, 1), (1, 3), (3, 0)):
      row = phone.write('EV6TestChoice', new, old, lambda: state)
      self.assertEqual(row['value'], new)
      self.assertEqual(self._on(), {self.choice.options[new - 1].key} if new else set())
    self.assertEqual(row['options'][0], {'value': 0, 'label': 'Off', 'help': 'None of these'})

  def test_what_the_screen_says(self):
    cap, shake = self.choice.options[0], self.choice.options[1]
    self.assertEqual(choice_text(self.choice, False, 0, {}), 'off')
    self.assertEqual(choice_text(self.choice, False, 1, {}), cap.title)
    self.assertEqual(choice_text(self.choice, True, 1, {cap.key: True, shake.key: False}), cap.title)
    self.assertEqual(choice_text(self.choice, True, 1, {cap.key: False, shake.key: True}), f'{cap.title} when not engaged, now {shake.title}')

  def test_the_real_choices_are_sound(self):
    patch.stopall()
    options = [e for c in ev6_experiments.CHOICES for e in c.options]
    self.assertEqual(len(set(options)), len(options))  # in one choice at most
    self.assertTrue(set(options) <= set(EXPERIMENTS))
    self.assertTrue(all(len(c.options) > 1 and not Params().check_key(c.key) for c in ev6_experiments.CHOICES))


class TestLiveSwitches(OpenpilotTestCase):
  def setUp(self):
    super().setUp()
    folder = tempfile.TemporaryDirectory()
    self.addCleanup(folder.cleanup)
    self.dir, self.now, self.on = Path(folder.name) / 'active', 100.0, set()
    self.params = SimpleNamespace(get_bool=lambda k: k in self.on)
    self.events = []
    real = ev6_experiments.cloudlog.event
    ev6_experiments.cloudlog.event = lambda name, **kw: self.events.append(kw)
    self.addCleanup(setattr, ev6_experiments.cloudlog, 'event', real)
    self.live = LiveSwitches('card', read_steering(self.params), lambda: read_steering(self.params), steering_keys, self.dir, lambda: self.now)

  def active(self):
    return read_active(self.dir, lambda: self.now)

  def test_a_switch_waits_for_the_end_of_engagement(self):
    self.live.follow()
    self.on.add('EV6CommandCap')
    self.live.follow()
    for _ in range(1000):
      self.assertFalse(self.live.step(engaged=True))
      self.live.follow()
    self.assertFalse(self.live.active.command_cap)
    self.assertFalse(self.active()['EV6CommandCap'])  # the screen says what is used, not what is asked
    self.assertTrue(self.live.step(engaged=False))
    self.assertTrue(self.live.active.command_cap)
    self.assertFalse(self.live.step(engaged=False))  # once
    self.live.follow()
    self.assertTrue(self.active()['EV6CommandCap'])

  def test_it_changes_back_too(self):
    self.on.add('EV6SpeedLimit')
    self.live.follow()
    self.assertTrue(self.live.step(False))
    self.on.clear()
    self.live.follow()
    self.assertFalse(self.live.step(True))
    self.assertTrue(self.live.step(False))
    self.assertEqual(self.live.active, SteeringExperiments())

  def test_the_recording_has_the_start_every_change_and_twice_a_minute(self):
    self.live.follow()
    self.assertEqual([e['changed'] for e in self.events], [False])
    self.on.add('EV6TorqueFilter')
    self.live.follow()
    self.assertEqual(len(self.events), 1)  # asked, not used yet
    self.live.step(False)
    self.live.follow()
    self.assertEqual((self.events[-1]['changed'], self.events[-1]['active']['EV6TorqueFilter']), (True, True))
    for _ in range(int(120 / 0.1)):
      self.now += 0.1
      self.live.follow()
    self.assertIn(len(self.events), (2 + int(120 / LOG_S) - 1, 2 + int(120 / LOG_S)))
    json.dumps(self.events)

  def test_a_finished_drive_says_nothing(self):
    self.live.follow()
    self.assertEqual(set(self.active()), set(steering_keys(SteeringExperiments())))
    self.now += STALE_S + 0.1
    self.assertEqual(self.active(), {})
    self.now = 5.0  # the comma restarted
    self.assertEqual(self.active(), {})
    (self.dir / 'card.json').write_text('{"t": 5')
    self.assertEqual(self.active(), {})

  def test_every_experiment_is_reported_by_one_process(self):
    self.assertEqual({e.key for e in EXPERIMENTS}, set(ev6_experiments.card_keys(ev6_experiments.CardExperiments())) | {ev6_experiments.STEADY_STOPS.key})
    for field in dataclasses.fields(SteeringExperiments):
      self.assertEqual(sum(steering_keys(SteeringExperiments(**{field.name: True})).values()), 1)

  def test_what_the_screen_says(self):
    self.assertEqual(active_text(False, True, None), '')
    self.assertEqual(active_text(True, False, False), '')
    self.assertEqual(active_text(True, False, None), '')
    self.assertEqual(active_text(True, True, True), 'active')
    self.assertEqual(active_text(True, True, False), 'starts when not engaged')
    self.assertEqual(active_text(True, False, True), 'active until not engaged')
    self.assertEqual(active_text(True, True, None), 'not used on this drive')


class TestSteeringAfterASwitch(unittest.TestCase):
  """Every pair of combinations: after a switch, the car steers exactly as if the new combination had been on all along."""

  @staticmethod
  def frames(seed: int, first: int):
    rng, out, angle, wheel, torque = random.Random(seed), [], 0.0, 0.0, 0.0
    v = rng.choice((5.0, 10.5, 14.0, 24.0, 30.0))
    for i in range(first + 400):
      if i % 5 == 0:
        angle = max(-20.0, min(20.0, angle + rng.uniform(-1.0, 1.0)))
      wheel += 0.08 * (angle - wheel)
      torque = 0.9 * torque + rng.uniform(-12.0, 12.0)
      cc = make_cc(angle_deg=angle, lat=i >= first)
      cc.enabled = i >= first
      cs = make_cs(v_ego=v, angle=wheel, torque=torque)
      cs.out.steeringAngleDeg = wheel
      out.append((cc, cs))
    return out

  @staticmethod
  def drive(frames, experiments):
    lat, sent = wind_lateral(), []
    for i, (cc, cs) in enumerate(frames):
      lat.experiments = experiments(i)
      active = lat.update(cc, cs, (i + 1) * 10_000_000, frame=i + 1)
      sent.append((active, lat.apply_angle_last, lat.gain_last))
    return sent

  def test_like_it_was_on_from_the_start(self):
    combos = [SteeringExperiments(*x) for x in itertools.product((False, True), repeat=4)]
    different = 0
    for seed, (old, new) in enumerate(itertools.product(combos, combos)):
      first = 150
      # the latest it can happen: in the last step before openpilot engages
      switch = first - 1 if seed % 2 else 60
      frames = self.frames(seed, first)
      got = self.drive(frames, lambda i, old=old, new=new, switch=switch: new if i >= switch else old)
      self.assertEqual(got[first:], self.drive(frames, lambda i, new=new: new)[first:], (old, new))
      self.assertTrue(all(active for active, _, _ in got[first:]))
      different += got[first:] != self.drive(frames, lambda i, old=old: old)[first:]
    self.assertGreater(different, 100)  # the switch does something

  def test_a_second_engagement_leaves_nothing_behind(self):
    """Engaged with everything on, switched off in the first step after, engaged again: no more than the driven steering."""
    frames = self.frames(7, 0) + self.frames(8, 100)
    end = len(self.frames(7, 0))
    everything = SteeringExperiments(True, True, True, True)
    got = self.drive(frames, lambda i: everything if i < end else SteeringExperiments())
    plain = self.drive(frames, lambda i: SteeringExperiments())
    self.assertEqual(got[end + 100:], plain[end + 100:])


if __name__ == "__main__":
  unittest.main()
