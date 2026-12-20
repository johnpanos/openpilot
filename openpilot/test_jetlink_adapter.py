"""The fork's Jetlink checks, from jetlink's testing kit (jetlink_repo/docs/porting.md, "The fork's tests")."""
from pathlib import Path

import pytest

from jetlink.openpilot.testing import check_adapter, check_fallback, check_seam

from openpilot import jetlink_adapter

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(autouse=True)
def params_root(tmp_path, monkeypatch):
  # link_on() reads the setting as a file: never the device's or a developer's own
  monkeypatch.setenv('PARAMS_ROOT', str(tmp_path))
  monkeypatch.setenv('OPENPILOT_PREFIX', 'jetlink_test')
  yield tmp_path


def test_the_adapter():
  assert check_adapter(jetlink_adapter, heavy=('openpilot.common.params', 'openpilot.common.swaglog', 'openpilot.cereal')) == []


def test_the_modeld_seam():
  assert check_seam(ROOT / 'openpilot' / 'selfdrive' / 'modeld' / 'modeld.py') == []


def test_the_fallback():
  hooks = ('should_run', 'status', 'reason', 'prepare', 'handed_over', 'state', 'shutdown_step', 'runtime',
           'swap_events')
  assert check_fallback(jetlink_adapter._NoJetlink('jetlink is missing'), hooks, link_on=jetlink_adapter.link_on) == []
