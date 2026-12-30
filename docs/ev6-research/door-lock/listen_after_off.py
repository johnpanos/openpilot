#!/usr/bin/env python3
"""Listen to every CAN bus for a few minutes after the car is off. Runs on the comma. Never sends.

The panda stays in SILENT mode: it does not transmit and does not acknowledge. openpilot is stopped while this runs,
because only one program can own the panda, and is always started again. NOT YET RUN ON A DEVICE.

  /usr/local/venv/bin/python listen_after_off.py [seconds]     output: /data/door_listen_<time>.npz
"""
import subprocess
import sys
import time

import numpy as np

SECONDS = min(int(sys.argv[1]) if len(sys.argv) > 1 else 300, 600)
UNLOCKED, DRIVER_DOOR = (22, 28, 30), 24


def bit(dat: bytes, n: int) -> int:
  return dat[n // 8] >> (n % 8) & 1


def openpilot(action: str) -> None:
  subprocess.run(['sudo', 'systemctl', action, 'comma'], check=True)


def car_is_off() -> bool:
  import openpilot.cereal.messaging as messaging
  sm = messaging.SubMaster(['deviceState', 'pandaStates'])
  end = time.monotonic() + 5
  while time.monotonic() < end:
    sm.update(100)
  return bool(sm.seen['deviceState'] and sm.seen['pandaStates'] and len(sm['pandaStates']) and not sm['deviceState'].started and
              not any(p.ignitionLine or p.ignitionCan for p in sm['pandaStates']))


def listen() -> list[tuple[float, int, int, bytes]]:
  from opendbc.car.structs import CarParams
  from panda import Panda
  rows: list[tuple[float, int, int, bytes]] = []
  with Panda(cli=False) as p:
    p.set_safety_mode(CarParams.SafetyModel.silent)
    start, beat, shown, last = time.monotonic(), 0.0, 0.0, None
    while (now := time.monotonic()) - start < SECONDS:
      if now - beat > 0.5:  # without a heartbeat the panda goes back to power save after 2 s
        health = p.health()
        if health['ignition_line'] or health['ignition_can']:
          print('The car was turned on. Stopping.')
          break
        p.send_heartbeat(False)
        p.set_power_save(0)
        beat = now
      frames = p.can_recv()
      rows += [(now - start, bus, addr, bytes(dat)) for addr, dat, bus in frames]
      for addr, dat, bus in frames:
        if bus == 1 and addr == 0x411 and len(dat) == 8:
          state = ('unlocked' if any(bit(dat, b) for b in UNLOCKED) else 'locked', 'door open' if bit(dat, DRIVER_DOOR) else 'door closed')
          if state != last:
            print(f'{now - start:6.1f} s  {state[0]}, driver {state[1]}')
            last = state
      if now - shown > 10:
        recent = [r[1] for r in rows if r[0] > now - start - 10]
        print(f'{now - start:6.0f} s  frames in the last 10 s, by bus: {[recent.count(b) for b in range(3)]}')
        shown = now
    p.set_power_save(1)
  return rows


def main() -> None:
  if not car_is_off():
    sys.exit('The car is not off, or openpilot gave no clear answer. Nothing was changed.')
  openpilot('stop')
  try:
    time.sleep(3)
    rows = listen()
  finally:
    openpilot('start')
  out = f'/data/door_listen_{int(time.time())}.npz'
  np.savez_compressed(out, t=np.array([r[0] for r in rows]), bus=np.array([r[1] for r in rows]), addr=np.array([r[2] for r in rows]),
                      dat=np.array([r[3].hex() for r in rows]))
  print(f'{len(rows)} frames saved to {out}')


if __name__ == '__main__':
  main()
