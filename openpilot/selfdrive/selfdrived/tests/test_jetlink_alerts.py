"""What the driver sees and hears when Jetlink's big model joins, leaves and comes back, through the real selfdrived."""
from types import SimpleNamespace
from typing import Any
from unittest.mock import patch

from jetlink.openpilot.events import HANDBACK_S, OFFER_S, SWITCHING_S, SwapEvents
from jetlink.openpilot.hooks import SwapTracker

from opendbc.car.car_helpers import interfaces
from opendbc.car.hyundai.values import CAR
from opendbc.car.structs import car
from openpilot.cereal import log
from openpilot.common.realtime import DT_CTRL
from openpilot.common.test import OpenpilotTestCase
from openpilot.selfdrive.selfdrived import selfdrived
from openpilot.selfdrive.selfdrived.events import ET, EVENTS
from openpilot.selfdrive.selfdrived.selfdrived import BIG_MODEL_ON_SECONDS, SelfdriveD

AudibleAlert = log.SelfdriveState.AudibleAlert
EventName = log.OnroadEvent.EventName

JETLINK_EVENTS = (EventName.bigModelAvailable, EventName.bigModelLinkLost, EventName.bigModelOn)
READY = "Big Model Ready"
LOST = "Big Model Lost"
ON = "Big Model On"


class TestJetlinkAlerts(OpenpilotTestCase):
  def setup_method(self):
    self.state = 'none'      # the joining model's state, from modeld's record
    self.cruise = False      # the car's cruise control, which engages and disengages openpilot
    hooks: Any = SimpleNamespace(runtime=lambda: SimpleNamespace(state=self.state),
                                 _net=lambda name, default, fn, *args: fn(*args))
    with patch.object(selfdrived, 'HOOKS', SimpleNamespace(swap_events=lambda dt: SwapTracker(SwapEvents(dt), hooks, dt))):
      CP = interfaces[CAR.KIA_EV6_2025].get_non_essential_params(CAR.KIA_EV6_2025)
      self.sd = SelfdriveD(CP)
    self.sd.initialized = True
    self.sd.startup_event = None
    self.sd.jetlink_swaps._every = 1   # read the state every tick

    sm = self.sd.sm
    for s in sm.data:
      sm.alive[s] = sm.valid[s] = sm.freq_ok[s] = sm.seen[s] = True
    sm.data['extrinsicsCalibration'] = log.ExtrinsicsCalibration.new_message(calStatus='calibrated')
    sm.data['deviceState'] = log.DeviceState.new_message(freeSpacePercent=50)
    sm.data['deviceMotion'] = log.DeviceMotion.new_message(posenetOK=True, inputsOK=True)
    sm.data['vehicleParameters'] = log.VehicleParameters.new_message(valid=True)
    self.model(big=False)
    self.enterContext(patch.object(self.sd, 'data_sample', self.data_sample))
    self.published = []
    self.enterContext(patch.object(self.sd, 'pm', SimpleNamespace(send=self.send)))

  def send(self, service, msg):
    if service == 'selfdriveState':
      self.published.append(msg.selfdriveState)

  def model(self, big):
    self.sd.sm.data['modelV2'] = log.ModelDataV2.new_message(big=big)

  def data_sample(self):
    self.sd.sm.frame += 1
    for sensor in self.sd.sensor_packets:
      self.sd.sm.recv_frame[sensor] = self.sd.sm.frame
    self.sd.sm.data['carControl'] = car.CarControl.new_message(enabled=self.sd.enabled, latActive=self.sd.active)
    CS = car.CarState.new_message(canValid=True, gearShifter='drive', vEgo=20.)
    CS.cruiseState = car.CarState.CruiseState.new_message(available=True, enabled=self.cruise)
    return CS

  def run_s(self, seconds):
    """Step the loop, and return what it published each tick."""
    self.published = []
    for _ in range(round(seconds / DT_CTRL)):
      self.sd.step()
    return self.published

  def engage(self):
    self.cruise = True
    self.run_s(DT_CTRL)

  @staticmethod
  def shown_s(published, text):
    return sum(ss.alertText1 == text for ss in published) * DT_CTRL

  @staticmethod
  def starts(published, sound):
    """How often soundd would start this sound: it restarts one on a change to it."""
    sounds = [ss.alertSound for ss in published]
    return sum(b == sound and a != sound for a, b in zip([AudibleAlert.none, *sounds], sounds, strict=False))

  def join(self):
    self.state = 'running'
    self.model(big=True)

  def leave(self):
    self.state = 'joining'
    self.model(big=False)

  def test_never_stops_or_blocks_an_engagement(self):
    for event in JETLINK_EVENTS:
      assert set(EVENTS[event]) == {ET.PERMANENT}

  def test_silent_without_a_phone(self):
    self.engage()
    out = self.run_s(10)
    assert self.sd.enabled
    assert all(ss.alertText1 == '' for ss in out), {ss.alertText1 for ss in out}

  def test_lost_while_engaged(self):
    self.join()
    self.run_s(5)
    self.engage()
    self.run_s(1)
    assert self.sd.enabled

    self.leave()
    out = self.run_s(10)
    assert all(ss.enabled and ss.active for ss in out)   # the small model drives on
    assert HANDBACK_S <= self.shown_s(out, LOST) <= HANDBACK_S + 0.2
    assert self.starts(out, AudibleAlert.prompt) == 1

  def test_ready_while_engaged_then_the_switch(self):
    self.engage()
    self.run_s(1)
    self.state = 'ready'
    out = self.run_s(60)
    assert all(ss.enabled for ss in out)
    assert OFFER_S <= self.shown_s(out, READY) <= OFFER_S + 0.2   # once per readiness
    assert self.starts(out, AudibleAlert.prompt) == 1

    # disengage, and it switches
    self.cruise = False
    self.run_s(0.1)
    assert not self.sd.enabled
    self.join()
    out = self.run_s(SWITCHING_S)
    assert self.shown_s(out, ON) == 0
    assert not out[-1].engageable
    out = self.run_s(5)
    assert BIG_MODEL_ON_SECONDS <= self.shown_s(out, ON) <= BIG_MODEL_ON_SECONDS + 0.2
    assert out[10].engageable
    assert self.starts(out, AudibleAlert.prompt) == 1

  def test_ready_goes_away_on_the_switch(self):
    self.engage()
    self.state = 'ready'
    self.run_s(1)
    self.cruise = False
    self.run_s(0.05)
    self.join()
    out = self.run_s(0.9)
    assert self.shown_s(out, READY) <= 0.1

  def test_engaging_during_the_on_alert_plays_the_engage_sound_alone(self):
    self.join()
    out = self.run_s(SWITCHING_S + 0.5)
    assert out[-1].alertText1 == ON
    self.cruise = True
    out = self.run_s(4)
    assert out[-1].enabled
    assert self.starts(out, AudibleAlert.engage) == 1
    assert self.starts(out[2:], AudibleAlert.prompt) == 0
    assert self.shown_s(out[2:], ON) == 0

  def test_lost_while_not_engaged_says_nothing(self):
    self.join()
    self.run_s(SWITCHING_S + 0.5)
    self.leave()
    out = self.run_s(6)
    assert self.shown_s(out, LOST) == 0
    assert self.shown_s(out[20:], ON) == 0   # nor that the big model is still on
