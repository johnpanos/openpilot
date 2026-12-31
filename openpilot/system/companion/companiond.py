#!/usr/bin/env python3
"""Runs the phone link on the comma. Optional by design: openpilot drives on if it dies (manager/ancillary.py).

The comma's screen talks to it through files in RUNTIME: it reads status.json, and creates 'pair', 'cancel' or
'forget-<phone id>' to ask for something.
"""
from __future__ import annotations

import fcntl
import json
import os
import shutil
import signal
import socket
import struct
import subprocess
import threading
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

from openpilot.system.companion.drives import Drives
from openpilot.system.companion.pairing import Identity, Phones, write_private
from openpilot.system.companion.screen import CHANGED_NAME, RUNTIME, STATUS_NAME
from openpilot.system.companion.server import Server, Service
from openpilot.system.companion.settings_list import Settings, Store
from openpilot.system.companion.state import HELLO_PORT, PORT, CommaState, StateHolder

STATE_DIR = Path('/data/companion')
HELLO_S = 3.0
STATUS_S = 1.0


def gateway() -> str | None:
  """The default gateway: the phone, when the comma is on the phone's hotspot."""
  try:
    with open('/proc/net/route') as f:
      for line in f.readlines()[1:]:
        fields = line.split()
        if fields[1] == '00000000' and int(fields[3], 16) & 2:
          return socket.inet_ntoa(struct.pack('<L', int(fields[2], 16)))
  except (OSError, ValueError, IndexError):
    pass
  return None


def addresses() -> list[str]:
  """This comma's IPv4 addresses, Wi-Fi first."""
  found = []
  with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
    for _, name in socket.if_nameindex():
      if not name.startswith(('wlan', 'wl', 'eth', 'en')):
        continue
      try:
        packed = fcntl.ioctl(s.fileno(), 0x8915, struct.pack('256s', name[:15].encode()))  # SIOCGIFADDR
      except OSError:
        continue
      found.append((not name.startswith('wl'), socket.inet_ntoa(packed[20:24])))
  return [ip for _, ip in sorted(found)]


class Daemon:
  """Ties the server to the state source, the screen's requests and the hello."""

  def __init__(self, params: Store, log_root: Path, events_path: Path, state_dir: Path = STATE_DIR, runtime: Path = RUNTIME,
               host: str = '0.0.0.0', port: int = PORT, name: str = 'comma',
               find_gateway: Callable[[], str | None] = gateway, find_addresses: Callable[[], list[str]] = addresses):
    runtime.mkdir(parents=True, exist_ok=True)
    os.chmod(runtime, 0o700)
    self.runtime = runtime
    self.log_root = log_root
    self.find_gateway, self.find_addresses = find_gateway, find_addresses
    self.holder = StateHolder()
    self.service = Service(Identity(state_dir), Phones(state_dir), Drives(log_root, events_path),
                           Settings(params, runtime / CHANGED_NAME), self.holder, self._storage, name=name, port=port)
    self.server = Server(self.service, host, port)
    self.port = self.server.server_address[1]
    self.service.pairing.port = self.port
    self._udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    self._udp.setblocking(False)
    self._pairing: dict[str, Any] | None = None
    self._next_hello = self._next_status = 0.0
    self._rate = (time.monotonic(), 0, 0.0)
    for old in runtime.iterdir():  # requests from before this process are stale
      old.unlink(missing_ok=True)
    self.server.start()

  def _storage(self) -> tuple[int, int]:
    try:
      usage = shutil.disk_usage(self.log_root)
      return usage.free, usage.total
    except OSError:
      return 0, 0

  def _requests(self) -> None:
    for request in list(self.runtime.iterdir()):
      if request.name == 'pair':
        if not self.holder.get().started:
          self._pairing = self.service.pairing.open(self.find_addresses())
      elif request.name == 'cancel':
        self.service.pairing.close()
      elif request.name.startswith('forget-'):
        self.service.forget(request.name.removeprefix('forget-'))
      else:
        continue
      request.unlink(missing_ok=True)
      self._next_status = 0.0

  def _write_status(self, now: float) -> None:
    then, total, _ = self._rate
    if now - then >= 2.0:
      self._rate = (now, self.service.transfers.total, (self.service.transfers.total - total) / (now - then))
    if not self.service.pairing.active:
      self._pairing = None
    connected = set(self.service.streams.values())
    hold = self.service.hold()
    status = {'monotonic': now, 'pairing': self._pairing, 'hold': hold,
              'copying': hold is None and self.service.transfers.copying, 'rate_bps': round(self._rate[2]),
              'phones': [{**p, 'connected': p['id'] in connected} for p in self.service.phones.list()]}
    write_private(self.runtime / STATUS_NAME, json.dumps(status).encode())

  def _hello(self) -> None:
    if self.service.streams or not self.service.phones.list():
      return
    gw = self.find_gateway()
    if gw is None:
      return
    try:
      self._udp.sendto(json.dumps({'comma': 1, 'port': self.port}).encode(), (gw, HELLO_PORT))
    except OSError:
      pass

  def step(self, state: CommaState) -> None:
    self.holder.set(state)
    if state.started:
      if self.service.transfers.copying:
        self._next_status = 0.0  # the screen should not go on saying "copying"
      self.service.transfers.cut()
      if self.service.pairing.active:
        self.service.pairing.close()
    now = time.monotonic()
    self._requests()
    if now >= self._next_status:
      self._next_status = now + STATUS_S
      self._write_status(now)
    if now >= self._next_hello:
      self._next_hello = now + HELLO_S
      self._hello()

  def close(self) -> None:
    self.server.stop()
    self._udp.close()


class OpenpilotState:
  """Reads CommaState from openpilot's messages and settings."""

  SLOW_S = 2.0

  def __init__(self, params: Any):
    import openpilot.cereal.messaging as messaging
    self.params = params
    self.sm = messaging.SubMaster(['deviceState', 'peripheralState', 'selfdriveState'])
    self._voltage: float | None = None
    self._last = time.monotonic()
    self._next_slow = 0.0
    self._slow: dict[str, Any] = {}
    self._versions: dict[str, str] | None = None

  def _car(self) -> dict[str, Any]:
    raw = self.params.get('CarParamsPersistent')
    if raw is None:
      return {}
    import openpilot.cereal.messaging as messaging
    from opendbc.car.structs import car
    CP = messaging.log_from_bytes(raw, car.CarParams)
    longitudinal = self.params.get_bool('AlphaLongitudinalEnabled') if CP.alphaLongitudinalAvailable else CP.openpilotLongitudinalControl
    return {'longitudinal': bool(longitudinal), 'pcm_cruise': bool(CP.pcmCruise), 'alpha_long_available': bool(CP.alphaLongitudinalAvailable)}

  def _model(self) -> dict[str, Any] | None:
    from openpilot import jetlink_adapter
    s = jetlink_adapter.hooks().status()
    return None if s is None else {'phase': str(s.phase), 'name': s.model or s.default_model or '', 'active': bool(s.active)}

  def _alerts(self) -> tuple[str, ...]:
    from openpilot.selfdrive.selfdrived.alertmanager import OFFROAD_ALERTS
    found = []
    for key in OFFROAD_ALERTS:
      alert = self.params.get(key)
      if alert:
        found.append(str(alert.get('text', key)).replace('%1', str(alert.get('extra') or '')))
    return tuple(found)

  def _ssd(self) -> dict[str, Any] | None:
    from openpilot.system.extstorage.extstorage import read_status as read_ssd
    s = read_ssd()
    return None if s is None else {k: s.get(k) for k in ('state', 'message', 'pending_segments', 'free_bytes', 'total_bytes')}

  def _get_versions(self) -> dict[str, str]:
    from openpilot.common.version import get_build_metadata
    build = get_build_metadata()
    return {'version': build.openpilot.version, 'branch': build.channel, 'commit': build.openpilot.git_commit[:10]}

  def _refresh_slow(self) -> None:
    def safe(fn: Callable[[], Any], default: Any) -> Any:
      try:
        return fn()
      except Exception:
        from openpilot.common.swaglog import cloudlog
        cloudlog.exception('companiond: could not read part of the state')
        return default
    if not self._versions:
      self._versions = safe(self._get_versions, {})
    self._slow = {**safe(self._car, {}), 'model': safe(self._model, None), 'alerts': safe(self._alerts, ()), 'ssd': safe(self._ssd, None),
                  'versions': self._versions, 'release': self.params.get_bool('IsReleaseBranch')}

  def read(self) -> CommaState:
    self.sm.update(200)
    now = time.monotonic()
    dt, self._last = now - self._last, now
    if now >= self._next_slow:
      self._next_slow = now + self.SLOW_S
      self._refresh_slow()
    peripheral = self.sm['peripheralState']
    if self.sm.seen['peripheralState'] and peripheral.voltage > 0:
      k = min(1.0, dt / 45.0)
      self._voltage = peripheral.voltage if self._voltage is None else self._voltage + k * (peripheral.voltage - self._voltage)
    device = self.sm['deviceState']
    if not self.sm.seen['deviceState'] or not self.sm.alive['deviceState']:
      return CommaState(**self._slow)  # hardwared is silent: started and engaged, as far as anyone may assume
    # Before selfdrived has spoken in this drive, and when it goes silent, count as engaged.
    selfdrive_known = self.sm.seen['selfdriveState'] and self.sm.alive['selfdriveState']
    return CommaState(started=device.started, engaged=device.started and (not selfdrive_known or self.sm['selfdriveState'].enabled),
                      voltage_mv=self._voltage, thermal=str(device.thermalStatus) if str(device.thermalStatus) in ('overheated', 'critical') else 'ok',
                      temp_c=device.maxTempC, memory_pct=device.memoryUsagePercent, network=str(device.networkType),
                      metered=device.networkMetered, **self._slow)


def wait_after_a_crash(stop: threading.Event, mark: Path = Path('/dev/shm/companiond-started'), pause_s: float = 30.0) -> None:
  """The manager starts a dead process again at once. If the last start was moments ago, wait first: never a busy loop."""
  try:
    recent = time.monotonic() - float(mark.read_text()) < pause_s
  except (OSError, ValueError):
    recent = False
  if recent:
    stop.wait(pause_s)
  try:
    mark.write_text(str(time.monotonic()))
  except OSError:
    pass


def main() -> None:
  from openpilot.common.hardware.hw import Paths
  from openpilot.common.params import Params
  from openpilot.common.swaglog import cloudlog
  from openpilot.system.extstorage.eventmarker import EVENTS_NAME

  os.nice(19)
  subprocess.run(['ionice', '-c2', '-n7', '-p', str(os.getpid())], capture_output=True)
  stop = threading.Event()
  signal.signal(signal.SIGTERM, lambda *_: stop.set())
  signal.signal(signal.SIGINT, lambda *_: stop.set())

  wait_after_a_crash(stop)
  if stop.is_set():
    return
  params = Params()
  log_root = Path(Paths.log_root())
  source = OpenpilotState(params)
  daemon = Daemon(params, log_root, log_root.parent / EVENTS_NAME)
  cloudlog.event('companiond started', port=daemon.port)
  while not stop.is_set():
    daemon.step(source.read())
  daemon.close()


if __name__ == '__main__':
  main()
