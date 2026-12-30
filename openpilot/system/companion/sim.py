#!/usr/bin/env python3
"""A comma without a comma: the real phone link on a laptop, over a folder of sample drives and its own settings.

  python -m openpilot.system.companion.sim ~/simcomma --make-drives 3 --pair

The folder holds realdata/ (recordings), params/ (settings), companion/ (keys), runtime/ and state.json. Edit state.json
while it runs to start a drive, engage, warm the comma up and so on; the names are CommaState's. Needs only Python and
the cryptography package, plus this repository and opendbc_repo on PYTHONPATH.
"""
from __future__ import annotations

import argparse
import dataclasses
import json
import os
import random
import time
from pathlib import Path
from typing import Any

from openpilot.system.companion.companiond import Daemon, addresses
from openpilot.system.companion.screen import read_status, request
from openpilot.system.companion.state import PORT, CommaState

PARKED = {'started': False, 'engaged': False, 'voltage_mv': 12600, 'temp_c': 41.0, 'memory_pct': 38, 'network': 'wifi',
          'longitudinal': True, 'pcm_cruise': False, 'model': {'phase': 'ready', 'name': 'Sample model', 'active': False},
          'versions': {'version': '1.0-sim', 'branch': 'ev6-unified', 'commit': '0000000000'}}


class FileParams:
  """openpilot's Params on a plain folder: one file a setting, with whole numbers and 0/1 for switches."""

  def __init__(self, folder: Path):
    self.folder = folder
    folder.mkdir(parents=True, exist_ok=True)

  def _read(self, key: str) -> str | None:
    try:
      return (self.folder / key).read_text()
    except FileNotFoundError:
      return None

  def get(self, key: str) -> Any:
    raw = self._read(key)
    try:
      return None if raw is None else int(raw)
    except ValueError:
      return raw

  def get_bool(self, key: str) -> bool:
    return self._read(key) == '1'

  def put(self, key: str, value: Any, block: bool = False) -> None:
    tmp = self.folder / f'.{key}.tmp'
    tmp.write_text(str(value))
    os.replace(tmp, self.folder / key)

  def put_bool(self, key: str, value: bool, block: bool = False) -> None:
    self.put(key, '1' if value else '0')

  def remove(self, key: str) -> None:
    (self.folder / key).unlink(missing_ok=True)


def make_drives(root: Path, count: int, segments: int = 3, scale: float = 0.02, media: Path | None = None, seed: int = 1) -> None:
  """Sample drives with real names and made-up bytes, about scale times the real size. media may hold real sample video."""
  rng = random.Random(seed)
  now = time.time()  # noqa: TID251
  sizes = {'fcamera.hevc': 37e6, 'ecamera.hevc': 37e6, 'qcamera.ts': 1.9e6, 'rlog.zst': 5e6, 'qlog.zst': 0.4e6}
  events = root.parent / 'starpilot-events.jsonl'
  with open(events, 'a') as journal:
    for d in range(count):
      drive = f'{d + 16:08x}--{rng.getrandbits(40):010x}'
      start = now - (count - d) * 26 * 3600
      for n in range(segments + d):
        seg = root / f'{drive}--{n}'
        seg.mkdir(parents=True)
        end = start + 60 * (n + 1)
        for name, size in sizes.items():
          sample = media / name if media else None
          (seg / name).write_bytes(sample.read_bytes() if sample and sample.is_file() else rng.randbytes(int(size * scale)))
          os.utime(seg / name, (end, end))
      kinds = ('bookmark', 'hard_brake', 'steer_override')
      journal.write(json.dumps({'segment': f'{drive}--1', 'kind': kinds[d % 3], 'wall_time': start + 80}) + '\n')


def read_state(path: Path) -> CommaState:
  known = {f.name for f in dataclasses.fields(CommaState)}
  raw = json.loads(path.read_text())
  return CommaState(**{k: tuple(v) if k == 'alerts' else v for k, v in raw.items() if k in known})


def main() -> None:
  p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
  p.add_argument('folder', type=Path)
  p.add_argument('--port', type=int, default=PORT)
  p.add_argument('--host', default='127.0.0.1', help='0.0.0.0 lets a real phone on this network connect')
  p.add_argument('--address', action='append', help='address to put in the pairing code (10.0.2.2 for an emulator)')
  p.add_argument('--make-drives', type=int, default=0)
  p.add_argument('--segments', type=int, default=3)
  p.add_argument('--scale', type=float, default=0.02)
  p.add_argument('--media', type=Path)
  p.add_argument('--pair', action='store_true', help='open pairing at once and print the code')
  args = p.parse_args()

  root = args.folder / 'realdata'
  root.mkdir(parents=True, exist_ok=True)
  if args.make_drives and not any(root.iterdir()):
    make_drives(root, args.make_drives, args.segments, args.scale, args.media)
  params = FileParams(args.folder / 'params')
  if params.get('OpenpilotEnabledToggle') is None:
    params.put_bool('OpenpilotEnabledToggle', True)
  state_path = args.folder / 'state.json'
  if not state_path.exists():
    state_path.write_text(json.dumps(PARKED, indent=1))

  runtime = args.folder / 'runtime'
  daemon = Daemon(params, root, root.parent / 'starpilot-events.jsonl', args.folder / 'companion', runtime, host=args.host,
                  port=args.port, name='Simulated comma', find_gateway=lambda: None,
                  find_addresses=lambda: args.address or (['127.0.0.1'] if args.host == '127.0.0.1' else addresses()))
  print(f'listening on {args.host}:{daemon.port}', flush=True)
  if args.pair:
    request('pair', runtime)
  shown, state = None, CommaState()
  try:
    while True:
      try:
        state = read_state(state_path)
      except (OSError, ValueError, TypeError):
        pass  # being edited: keep the last one
      daemon.step(state)
      pairing = (read_status(runtime) or {}).get('pairing')
      if pairing != shown:
        shown = pairing
        if pairing:
          print(f'pair {pairing["qr"]}', flush=True)
      time.sleep(0.1)
  except KeyboardInterrupt:
    daemon.close()


if __name__ == '__main__':
  main()
