"""companiond against openpilot's real messages and settings, and what happens to openpilot when it is gone."""
import time
import unittest

import openpilot.cereal.messaging as messaging
from opendbc.car.structs import car
from openpilot.common.params import Params
from openpilot.common.test import OpenpilotTestCase
from openpilot.selfdrive.selfdrived.alertmanager import set_offroad_alert
from openpilot.system.companion.companiond import OpenpilotState
from openpilot.system.companion.settings_list import Settings, settings
from openpilot.system.companion.state import hold_reason
from openpilot.system.manager.ancillary import ANCILLARY_PROCESSES
from openpilot.system.manager.process_config import managed_processes


class TestCompaniond(OpenpilotTestCase):
  def read(self, started: bool, enabled: bool | None):
    services = ['deviceState', 'peripheralState'] + (['selfdriveState'] if enabled is not None else [])
    pm = messaging.PubMaster(services)
    source = OpenpilotState(self.params)
    time.sleep(0.1)
    state = None
    for _ in range(5):
      for service in services:
        msg = messaging.new_message(service)
        if service == 'deviceState':
          msg.deviceState.started = started
          msg.deviceState.maxTempC = 51.5
          msg.deviceState.networkType = 'wifi'
        elif service == 'peripheralState':
          msg.peripheralState.voltage = 12500
        else:
          msg.selfdriveState.enabled = enabled
        pm.send(service, msg)
      state = source.read()
    return state

  def setup_method(self):
    self.params = Params()
    self.params.clear_all()

  def test_parked(self):
    CP = car.CarParams.new_message(openpilotLongitudinalControl=True, pcmCruise=False)
    self.params.put('CarParamsPersistent', CP.to_bytes(), block=True)
    set_offroad_alert('Offroad_TemperatureTooHigh', True, '99C')
    state = self.read(False, None)
    self.assertEqual((state.driving, hold_reason(state), state.network, round(state.voltage_mv)), ('parked', None, 'wifi', 12500))
    self.assertTrue(state.longitudinal and not state.pcm_cruise)
    self.assertIn('99C', state.alerts[0])
    self.assertTrue(state.versions['version'])

  def test_driving_and_engaged(self):
    self.assertEqual(self.read(True, False).driving, 'driving')
    self.assertEqual(self.read(True, True).driving, 'engaged')

  def test_selfdrived_not_heard_counts_as_engaged(self):
    self.assertEqual(self.read(True, None).driving, 'engaged')

  def test_nothing_heard_counts_as_engaged(self):
    source = OpenpilotState(self.params)
    self.assertEqual(source.read().driving, 'engaged')

  def test_settings_work_on_the_real_store(self):
    s = Settings(self.params)
    state = self.read(False, None)
    for setting in settings():
      if setting.type == 'toggle' and setting.visible(state) and setting.lock != 'comma_only':
        before = s.row(setting, state)['value']
        self.assertEqual(s.write(setting.key, not before, before, lambda: state)['value'], not before)
    self.assertEqual(s.write('JetlinkLink', 1, 0, lambda: state)['value'], 1)
    self.assertEqual(self.params.get('JetlinkLink'), 1)

  def test_openpilot_does_not_need_it(self):
    self.assertIn('companiond', managed_processes)
    self.assertIn('companiond', ANCILLARY_PROCESSES)


if __name__ == '__main__':
  unittest.main()
