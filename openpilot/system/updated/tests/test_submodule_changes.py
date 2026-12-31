import re
import subprocess
import tempfile
import unittest
from pathlib import Path

from openpilot.system.updated import updated


def git(folder, *args):
  subprocess.run(["git", "-c", "protocol.file.allow=always", "-c", "user.name=t", "-c", "user.email=t@t", *args], cwd=folder, check=True, capture_output=True)


class TestSubmoduleChanges(unittest.TestCase):
  def test_files_changed_by_hand_in_a_submodule_dont_stop_an_update(self):
    source = Path(updated.__file__).read_text()
    command = next(line for line in source.splitlines() if '"submodule", "update"' in line)
    args = re.findall(r'"([^"]+)"', command)[1:]  # what the updater really runs
    with tempfile.TemporaryDirectory() as d:
      module, main, comma = Path(d, 'module'), Path(d, 'main'), Path(d, 'comma')
      for repo in (module, main):
        repo.mkdir()
        git(repo, "init", "-q", "-b", "b")
      (module / 'steering.py').write_text('old')
      git(module, "add", ".")
      git(module, "commit", "-qm", "old")
      git(main, "submodule", "add", "-q", str(module), "car")
      git(main, "commit", "-qm", "old")
      git(d, "clone", "-q", "--recursive", str(main), str(comma))
      (comma / 'car/steering.py').write_text('changed by hand')
      (module / 'steering.py').write_text('new')
      git(module, "commit", "-qam", "new")
      git(main / 'car', "pull", "-q", "origin", "b")
      git(main, "commit", "-qam", "new")
      git(comma, "fetch", "-q", "origin")
      git(comma, "checkout", "-q", "--force", "--no-recurse-submodules", "origin/b")
      git(comma, *args)
      self.assertEqual((comma / 'car/steering.py').read_text(), 'new')


if __name__ == "__main__":
  unittest.main()
