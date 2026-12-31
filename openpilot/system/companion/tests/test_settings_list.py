"""The phone's list and the comma's own settings pages must not drift apart."""
import re
import unittest
from pathlib import Path

from openpilot.common.basedir import BASEDIR
from openpilot.system.companion.settings_list import ACTION, NOT_SHARED, READONLY, SECTIONS, SPEED_MAX_KPH, SPEED_MIN_KPH, settings

PAGES = Path(BASEDIR) / 'openpilot/selfdrive/ui/mici/layouts/settings'
SHARED_PAGES = ('driving.py', 'experiments.py', 'jetlink.py', 'developer.py', 'device/device_layout.py')
# Used by those pages, but no setting: requests, caches and conditions.
NOT_SETTINGS = {'CalibrationParams', 'LiveTorqueParameters', 'LiveParametersV2', 'LiveDelay', 'OnroadCycleRequested', 'AlwaysOnDMLock',
                'RecordFrontLock'}


def param_keys() -> set[str]:
  return set(re.findall(r'^\s*\{"(\w+)", \{', (Path(BASEDIR) / 'openpilot/common/params_keys.h').read_text(), re.M))


class TestSettingsList(unittest.TestCase):
  def test_every_setting_on_the_pages_is_listed(self):
    listed = {s.key for s in settings()}
    keys = param_keys()
    for page in SHARED_PAGES:
      used = set(re.findall(r'"(\w+)"', (PAGES / page).read_text())) & keys
      missing = used - listed - set(NOT_SHARED) - NOT_SETTINGS
      self.assertFalse(missing, f'{page}: add these to settings_list.py, or to NOT_SHARED with a reason')

  def test_listed_keys_exist(self):
    made_up = {'ResetCalibration', 'JetlinkPhase', 'JetlinkModel', 'NetworkType', 'Version'}
    for s in settings():
      if s.key not in made_up:
        self.assertIn(s.key, param_keys())
      if s.lock_key:
        self.assertIn(s.lock_key, param_keys())

  def test_rows_are_well_formed(self):
    rows = settings()
    self.assertEqual(len({s.key for s in rows}), len(rows))
    for s in rows:
      self.assertIn(s.section, {i for i, _ in SECTIONS})
      self.assertEqual(s.type == ACTION, s.run is not None)
      self.assertEqual(s.type == READONLY, s.read is not None and s.write is None)
      self.assertTrue(s.type != ACTION or s.confirm, 'an action asks first')

  def test_speed_limits_are_the_cars(self):
    from openpilot.selfdrive.car.cruise import V_CRUISE_INITIAL, V_CRUISE_MAX
    self.assertEqual((SPEED_MIN_KPH, SPEED_MAX_KPH), (V_CRUISE_INITIAL, V_CRUISE_MAX))


if __name__ == '__main__':
  unittest.main()
