"""How the comma's screen and companiond talk: small files in RUNTIME. Light to import, for the UI."""
from __future__ import annotations

import json
import os
import time
from pathlib import Path
from typing import Any

RUNTIME = Path('/dev/shm/companion')
STATUS_NAME, CHANGED_NAME = 'status.json', 'settings-changed'


def read_status(runtime: Path = RUNTIME, max_age_s: float = 5.0) -> dict[str, Any] | None:
  """For the comma's screen: the latest status, or None when the service is not running."""
  try:
    status = json.loads((runtime / STATUS_NAME).read_text())
    return status if time.monotonic() - float(status['monotonic']) < max_age_s else None
  except (OSError, ValueError, KeyError, TypeError):
    return None


def request(what: str, runtime: Path = RUNTIME) -> None:
  try:
    (runtime / what).touch()
  except OSError:
    pass


def settings_changed_at(runtime: Path = RUNTIME) -> int:
  """Changes whenever the phone changed a setting."""
  try:
    return os.stat(runtime / CHANGED_NAME).st_mtime_ns
  except OSError:
    return 0
