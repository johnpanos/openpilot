"""The fork's Jetlink checks, from jetlink's testing kit (jetlink_repo/docs/porting.md, "The fork's tests")."""
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from jetlink.openpilot.testing import check_adapter, check_fallback, check_seam

from openpilot import jetlink_adapter

ROOT = Path(__file__).resolve().parent.parent


class JetlinkAdapterTest(unittest.TestCase):
  def setUp(self):
    # link_on() reads the setting as a file: never the device's or a developer's own
    tmp = tempfile.TemporaryDirectory()
    self.addCleanup(tmp.cleanup)
    env = patch.dict(os.environ, {'PARAMS_ROOT': tmp.name, 'OPENPILOT_PREFIX': 'jetlink_test'})
    env.start()
    self.addCleanup(env.stop)

  def test_the_adapter(self):
    assert check_adapter(jetlink_adapter, heavy=('openpilot.common.params', 'openpilot.common.swaglog', 'openpilot.cereal')) == []

  def test_the_modeld_seam(self):
    assert check_seam(ROOT / 'openpilot' / 'selfdrive' / 'modeld' / 'modeld.py') == []

  def test_the_fallback(self):
    hooks = ('should_run', 'status', 'reason', 'prepare', 'handed_over', 'state', 'shutdown_step', 'runtime',
             'swap_events')
    assert check_fallback(jetlink_adapter._NoJetlink('jetlink is missing'), hooks, link_on=jetlink_adapter.link_on) == []
