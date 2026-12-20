"""The event marker notes disengagements with their cause, overrides, hard brakes, disagreements and bookmarks."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from openpilot.system.extstorage import eventmarker
from openpilot.system.extstorage.eventmarker import Detector, Journal, Sample


def run(detector: Detector, samples: list[Sample]) -> list[dict]:
  out = []
  for s in samples:
    out += detector.update(s)
  return out


def driving(t: float, **kw) -> Sample:
  return Sample(t=t, **{'enabled': True, 'v_ego': 20.0, **kw})


class EventMarkerTest(unittest.TestCase):
  def setUp(self):
    tmp = tempfile.TemporaryDirectory()
    self.addCleanup(tmp.cleanup)
    self.tmp_path = Path(tmp.name)

  def set_attr(self, obj, name, value):
    patcher = patch.object(obj, name, value)
    patcher.start()
    self.addCleanup(patcher.stop)


  def test_a_brake_disengagement_names_its_cause_and_engaged_time(self):
    events = run(Detector(), [driving(0.0), driving(12.0), driving(12.1, enabled=False, brake=True)])
    assert [e['type'] for e in events] == ['disengage']
    assert events[0]['cause'] == 'brake' and events[0]['engaged_s'] == 12.1 and events[0]['engaged']

  def test_a_fault_explains_a_disengagement_before_the_pedals_do(self):
    events = run(Detector(), [driving(0.0), driving(0.1, events=[('steerTempUnavailable', 'immediate')]),
                              driving(0.2, enabled=False, brake=True)])
    assert events[0]['cause'] == 'fault:steerTempUnavailable'

  def test_an_old_fault_does_not_explain_a_later_disengagement(self):
    events = run(Detector(), [driving(0.0, events=[('steerTempUnavailable', 'soft')]),
                              driving(5.0, enabled=False, cancel=True)])
    assert events[0]['cause'] == 'cancel'

  def test_an_unexplained_disengagement_lists_user_disable_events(self):
    events = run(Detector(), [driving(0.0), driving(0.1, enabled=False, events=[('wrongGear', 'user')])])
    assert events[0]['cause'] == 'user:wrongGear'

  def test_a_held_steering_override_fires_once_per_episode(self):
    samples = [driving(t / 10, steer=True) for t in range(30)]
    events = run(Detector(), samples)
    assert [e['type'] for e in events] == ['steer_override']

  def test_brief_or_slow_overrides_are_ignored(self):
    brief = [driving(0.0, steer=True), driving(0.3, steer=True), driving(0.4)]
    slow = [driving(t / 10, steer=True, v_ego=2.0) for t in range(20)]
    assert run(Detector(), brief) == [] and run(Detector(), slow) == []

  def test_overrides_respect_their_cooldown(self):
    d = Detector()
    first = run(d, [driving(0.0, gas=True), driving(0.6, gas=True), driving(0.7)])
    soon = run(d, [driving(1.0, gas=True), driving(1.6, gas=True), driving(1.7)])
    later = run(d, [driving(10.0, gas=True), driving(10.6, gas=True)])
    assert len(first) == 1 and soon == [] and len(later) == 1

  def test_hard_braking_is_noted_engaged_or_not(self):
    events = run(Detector(), [Sample(t=0.0, v_ego=20, a_ego=-4.0, brake=True), Sample(t=0.4, v_ego=18, a_ego=-4.0, brake=True)])
    assert [e['type'] for e in events] == ['hard_brake'] and events[0]['driver_brake'] and not events[0]['engaged']

  def test_manual_driving_the_model_disagrees_with_is_noted(self):
    # 0.004 1/m apart at 20 m/s is 1.6 m/s^2 of lateral acceleration
    samples = [Sample(t=t / 10, v_ego=20.0, curvature=0.0, model_curvature=0.004) for t in range(12)]
    events = run(Detector(), samples)
    assert [e['type'] for e in events] == ['disagree'] and events[0]['lat_accel_gap'] == 1.6

  def test_disagreement_is_not_noted_while_engaged_or_slow(self):
    engaged = [driving(t / 10, curvature=0.0, model_curvature=0.004) for t in range(12)]
    slow = [Sample(t=t / 10, v_ego=5.0, model_curvature=0.1) for t in range(12)]
    assert run(Detector(), engaged) == [] and run(Detector(), slow) == []

  def test_bookmarks_are_noted(self):
    assert [e['type'] for e in run(Detector(), [Sample(t=0.0, bookmark=True)])] == ['bookmark']

  def test_the_journal_tags_the_newest_segment_of_the_route(self):
    root = self.tmp_path / 'realdata'
    for name in ('00000010--abcdef0123--0', '00000010--abcdef0123--1', '00000009--fffff00000--7'):
      (root / name).mkdir(parents=True)
    journal = Journal(root, lambda: '00000010--abcdef0123', clock=lambda: 1.0)
    journal.write([{'type': 'bookmark', 'mono_ns': 5}])
    line = json.loads((self.tmp_path / eventmarker.EVENTS_NAME).read_text())
    assert line['segment'] == '00000010--abcdef0123--1' and line['route'] == '00000010--abcdef0123'
    assert line['type'] == 'bookmark' and line['mono_ns'] == 5 and line['id']

  def test_the_journal_rotates_when_large(self):
    self.set_attr(eventmarker, 'ROTATE_BYTES', 10)
    root = self.tmp_path / 'realdata'
    root.mkdir()
    journal = Journal(root, lambda: None)
    journal.write([{'type': 'bookmark'}])
    journal.write([{'type': 'bookmark'}])
    assert (self.tmp_path / (eventmarker.EVENTS_NAME + '.1')).exists()
    assert len((self.tmp_path / eventmarker.EVENTS_NAME).read_text().splitlines()) == 1

  def test_samples_read_the_real_message_fields(self):
    import openpilot.cereal.messaging as messaging
    cs = messaging.new_message('carState')
    cs.carState.vEgo, cs.carState.aEgo, cs.carState.brakePressed = 12.5, -1.0, True
    cs.carState.buttonEvents = [{'type': 'cancel', 'pressed': True}]
    ss = messaging.new_message('selfdriveState')
    ss.selfdriveState.enabled = True
    ctl = messaging.new_message('controlsState')
    ctl.controlsState.curvature = 0.001
    model = messaging.new_message('modelV2')
    model.modelV2.action.desiredCurvature = 0.002
    radar = messaging.new_message('radarState')
    radar.radarState.leadOne.present = True
    radar.radarState.leadOne.dRel = 30.0
    ev = messaging.new_message('onroadEvents', 1)
    ev.onroadEvents[0].name = 'steerTempUnavailable'
    ev.onroadEvents[0].immediateDisable = True

    msgs = {'carState': cs, 'selfdriveState': ss, 'controlsState': ctl, 'modelV2': model, 'radarState': radar}
    s = eventmarker.build_sample(msgs, 1.0, [(str(ev.onroadEvents[0].name), eventmarker.disable_kind(ev.onroadEvents[0]))],
                                 eventmarker.is_cancel(cs.carState.buttonEvents[0]), False)
    assert s.enabled and s.experimental and s.brake and s.lead and s.cancel
    assert abs(s.v_ego - 12.5) < 1e-6 and abs(s.model_curvature - 0.002) < 1e-6 and abs(s.curvature - 0.001) < 1e-6
    assert s.lead_distance == 30.0
    assert s.events == [('steerTempUnavailable', 'immediate')] and s.mono_ns == cs.logMonoTime
