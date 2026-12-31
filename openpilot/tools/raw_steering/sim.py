#!/usr/bin/env python3
"""A simulated EV6 for the raw steering test: the real controller, the real panda code, and a steering rack fitted to recordings.

The rack's numbers are guesses above strength 0.95 and at tight angles. It is here to prove the path and the measuring, not to
predict the car. simulate() returns a Recording that goes through the same analysis as a drive.
"""
import argparse
import json
import math
from dataclasses import dataclass

import numpy as np

from opendbc.car import structs
from opendbc.car.hyundai.carcontroller import CarController
from opendbc.car.hyundai.carstate import CarState
from opendbc.car.hyundai.ev6_raw_steering import RawSteering
from opendbc.car.hyundai.tests.test_ev6_long_profile import wind_cp
from opendbc.car.hyundai.values import DBC
from opendbc.safety.tests.libsafety import libsafety_py
from opendbc.safety.tests.test_hyundai_ev6_hda2_long import DRIVE_GEAR, TestHyundaiEv6Hda2Long
from openpilot.tools.raw_steering.analysis import BLOCKED, ECHO, SENDCAN, WIRE, Recording

FAULT_DEG_IN_100MS = 28.0  # the three recorded dropouts moved 28.1 or more


@dataclass
class Rack:
  dead: int = 4                # frames
  lag: float = 0.08            # s
  reach: float = 0.30          # share lost for each (1 - strength) / strength
  left_right: float = 0.0      # extra reach to the left
  noise: float = 0.0
  shake: float = 0.0           # column torque while the wheel moves
  seed: int = 0

  def __post_init__(self):
    self.rnd = np.random.default_rng(self.seed)
    self.angle = 0.0
    self.last = 0.0
    self.line = [0.0] * self.dead
    self.sent: list[float] = []
    self.fault = 0
    self.torque = 0.0
    self.phase = 0.0

  def step(self, active: bool, command: float, strength: float) -> None:
    self.sent = (self.sent + [command] if active else [])[-11:]
    if len(self.sent) == 11 and abs(self.sent[-1] - self.sent[0]) >= FAULT_DEG_IN_100MS:
      self.fault = 15
    self.fault = max(self.fault - 1, 0)
    self.line.append(command if active and not self.fault else self.angle)
    target = self.line.pop(0)
    if active and not self.fault:
      g = max(strength, 0.2)
      target *= 1 - 0.012 - self.reach * (1 - g) / g + (self.left_right if target > 0 else 0.0)
    self.last = self.angle
    self.angle += (target - self.angle) * 0.01 / (self.lag + 0.01)
    self.phase += 2 * math.pi * 5.5 * 0.01
    self.torque = self.shake * math.sin(self.phase) * min(abs(self.angle - self.last) * 100 / 60, 1) + self.rnd.normal(0, 10)

  @property
  def wheel(self) -> float:
    return round(self.angle + self.rnd.normal(0, self.noise), 1) if self.noise else round(self.angle, 1)


class Gate:
  """The takeover owner's answer once the car is ours. Its own tests cover the rest."""
  handed_off = True

  def can_emit(self, now_ns, sources_current):
    return True

  def note_emitted(self, frames, now_ns):
    pass


class Panda(TestHyundaiEv6Hda2Long):
  """The real panda code, fed with the simulated car's own messages."""

  def runTest(self):
    pass

  def __init__(self):
    super().__init__()
    self.setUpClass()
    self.setUp()
    self.t = 0
    self._rx_checked_msgs()
    self.safety.set_controls_allowed(True)

  def car(self, speed: float, angle: float, brake: bool, i: int) -> None:
    self.t += 10_000
    self.safety.set_timer(self.t & 0xFFFFFFFF)
    self._rx(self._speed_msg(speed))
    self._rx(self._angle_meas_msg(angle))
    if i % 2 == 0:
      self._rx(self._user_brake_msg(brake))
      self._rx(self._gear_msg(DRIVE_GEAR))

  def send(self, address: int, data: bytes, bus: int) -> bool:
    return bool(self._tx(libsafety_py.make_CANPacket(address, bus, data)))


def _motor_frame(rack: Rack) -> bytes:
  d = bytearray(24)
  torque = int(round(rack.torque)) + 4095
  d[10:12] = (torque & 0x1FFF).to_bytes(2, 'little')
  d[16:18] = (int(round(rack.angle * 10)) & 0xFFFF).to_bytes(2, 'little')
  d[18] = 0x01 | (2 << 4) if rack.fault else 0x02
  return bytes(d)


def simulate(suite: str, rack: Rack | None = None, runs: int | None = None, tamper=None, events=None, speed_error: float = 0.0, raw_type=RawSteering):
  """tamper(i, frame) may change a steering frame between the controller and the panda. events(i, raw) may return what the driver does:
  a dict with torque, brake. Returns the recording and the RawSteering."""
  CP = wind_cp()
  cc, cs, panda = CarController(DBC[CP.carFingerprint], CP), CarState(CP), Panda()
  rack = rack or Rack()
  cc.long_gate = Gate()
  lateral = cc.wind_lateral
  raw = lateral.raw = raw_type(lateral.VM, lateral.params)
  raw.arm(suite)
  raw.lane_ready = raw.lane_clear = True
  lateral.recovery.clock = lambda: now
  steer = {k: ([], []) for k in (SENDCAN, ECHO, BLOCKED, WIRE)}
  motor, wheel, touch, speeds, records = ([], []), ([], []), ([], []), ([], []), []
  out = cs.out
  out.canValid = True
  out.gearShifter = structs.CarState.GearShifter.drive
  out.cruiseState.available = True
  done = 0
  for i in range(200_000):
    now = 1_000_000_000 + i * 10_000_000
    t = now / 1e9
    test = raw.test
    if test is None or raw.locked or (runs is not None and done >= runs):
      break
    did = (events(i, raw) if events else None) or {}
    speed = test.speed + speed_error
    out.vEgo = out.vEgoRaw = speed
    out.steeringTorque = rack.torque + did.get('torque', 0.0)
    out.steeringPressed = cs.update_steering_pressed(abs(out.steeringTorque) > 250, 5)
    out.brakePressed = bool(did.get('brake', False))
    out.steeringAngleDeg = rack.wheel
    cs.angle_steering_angle = round(rack.angle, 1)
    cs.angle_steering_fault = rack.fault > 0
    if not raw.running and not raw.wanted and not did.get('brake') and i % 50 == 0:
      raw.press()
    panda.car(speed, cs.angle_steering_angle, out.brakePressed, i)
    if not out.brakePressed:
      panda.safety.set_controls_allowed(True)
    was = raw.running
    CC = structs.CarControl.new_message(enabled=not out.brakePressed, latActive=not out.brakePressed, longActive=not out.brakePressed)
    CC.actuators.steeringAngleDeg = 0.3 * math.sin(i / 70)
    _, sends = cc.update(CC.as_reader(), cs, now)
    active = False
    for address, data, bus in sends:
      if address != 0xCB:
        continue
      steer[SENDCAN][0].append(t + 0.001)
      steer[SENDCAN][1].append(bytes(data))
      data = tamper(i, bytes(data)) if tamper else bytes(data)
      accepted = data is not None and panda.send(address, data, bus)
      if data is not None:
        steer[ECHO if accepted else BLOCKED][0].append(t + 0.004)
        steer[ECHO if accepted else BLOCKED][1].append(data)
      if data is not None and not accepted:
        lateral.recovery.observe([(now, [(address, data, bus + 0xC0)])], cc.frame)
      if accepted:
        active = data[3] >> 4 == 2
        angle = (data[4] | data[5] << 8) & 0x3FFF
        rack.step(active, (angle - 0x4000 if angle >= 0x2000 else angle) / 10, data[6] / 250)
      else:
        rack.step(False, 0.0, 0.0)
    if raw.record:
      records.append((t + 0.0012, json.loads(json.dumps(raw.record))))
    done += was and not raw.running
    if not raw.running and raw.suite.lot:
      rack.angle *= 0.9  # the driver straightens the wheel
    for series, value in ((motor, _motor_frame(rack)), (wheel, bytes(3) + (int(round(rack.wheel * 10)) & 0xFFFF).to_bytes(2, 'little') + bytes(11))):
      series[0].append(t + 0.009)
      series[1].append(value)
    speeds[0].append(t)
    speeds[1].append(speed)
    if i % 10 == 0:
      touch[0].append(t)
      touch[1].append(bytes((0, 0, 3 if did.get('torque') else 0, 0, 0, 0, 0, 0)))
  def pack(series, width):
    return np.array(series[0]), np.frombuffer(b''.join(series[1]), np.uint8).reshape(-1, width)
  return Recording(records, {k: pack(v, 24) for k, v in steer.items()}, pack(motor, 24), pack(wheel, 16), pack(touch, 8),
                   (np.array(speeds[0]), np.array(speeds[1]))), raw


if __name__ == "__main__":
  parser = argparse.ArgumentParser(description=__doc__)
  parser.add_argument('suite')
  parser.add_argument('output')
  args = parser.parse_args()
  from openpilot.tools.raw_steering.generate_report import write_report
  recording, _ = simulate(args.suite, Rack(noise=0.05, shake=60))
  write_report(recording, args.output, f'simulated car, {args.suite}')
