import unittest
from unittest.mock import PropertyMock, patch

from openpilot.common.test import OpenpilotTestCase
from openpilot.system.updated import updated


class TestUpToDate(OpenpilotTestCase):
  def check(self, branch, commit, branches, target="ev6-unified"):
    with patch.object(updated.Updater, 'target_branch', new_callable=PropertyMock, return_value=target), \
         patch.object(updated.Updater, 'get_branch', return_value=branch), \
         patch.object(updated.Updater, 'get_commit_hash', return_value=commit):
      updater = updated.Updater()
      updater.branches.update(branches)
      return updater.up_to_date

  def test_same_branch_and_commit(self):
    self.assertTrue(self.check("ev6-unified", "a" * 40, {"ev6-unified": "a" * 40}))

  def test_new_commit(self):
    self.assertFalse(self.check("ev6-unified", "a" * 40, {"ev6-unified": "b" * 40}))

  def test_another_branch_even_at_the_same_commit(self):
    self.assertFalse(self.check("ev6-stable", "a" * 40, {"ev6-unified": "a" * 40}))

  def test_target_missing_on_the_remote(self):
    self.assertFalse(self.check("ev6-unified", "a" * 40, {}))


if __name__ == "__main__":
  unittest.main()
