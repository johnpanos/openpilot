import json
import struct
import unittest

from openpilot.cereal import log
from opendbc.car.structs import car
from openpilot.system.manager import starpilot_params as sp


def envelope(payload: bytes, header: dict | None = None) -> bytes:
  header = header if header is not None else {"version": 1, "payload_bytes": len(payload)}
  encoded = json.dumps(header).encode()
  return sp.MAGIC + struct.pack(">I", len(encoded)) + encoded + payload


def calibration() -> bytes:
  msg = log.Event.new_message()
  msg.init("extrinsicsCalibration")
  msg.extrinsicsCalibration.validBlocks = 50
  msg.extrinsicsCalibration.rpyCalib = [0.0, -0.04, 0.005]
  return msg.to_bytes()


def car_params(fingerprint: str = "KIA_EV6_2025") -> bytes:
  CP = car.CarParams.new_message()
  CP.carFingerprint = fingerprint
  return CP.to_bytes()


class FakeParams:
  def __init__(self, values: dict):
    self.values = dict(values)

  def get(self, key):
    return self.values.get(key)

  def put(self, key, value):
    self.values[key] = value

  def remove(self, key):
    self.values.pop(key, None)


class TestStarPilotParams(unittest.TestCase):
  def test_unwraps_calibration_to_the_bytes_upstream_stores(self):
    payload = calibration()
    self.assertEqual(sp.unwrap("CalibrationParams", envelope(payload)), payload)

  def test_unwraps_car_params(self):
    payload = car_params()
    self.assertEqual(sp.unwrap("CarParamsPrevRoute", envelope(payload)), payload)

  def test_wrong_service_for_the_key_is_refused(self):
    self.assertIsNone(sp.unwrap("LiveDelay", envelope(calibration())))

  def test_bad_envelopes_are_refused(self):
    payload = calibration()
    self.assertIsNone(sp.unwrap("CalibrationParams", payload))  # upstream bytes: not an envelope
    self.assertIsNone(sp.unwrap("CalibrationParams", envelope(payload, {"payload_bytes": len(payload) + 8})))
    self.assertIsNone(sp.unwrap("CalibrationParams", envelope(payload, header=[])))
    self.assertIsNone(sp.unwrap("CalibrationParams", envelope(payload[:-3])))
    self.assertIsNone(sp.unwrap("CalibrationParams", sp.MAGIC + struct.pack(">I", 10**6) + payload))
    self.assertIsNone(sp.unwrap("CarParamsPersistent", envelope(car_params(""))))
    self.assertIsNone(sp.unwrap("UnknownKey", envelope(payload)))

  def test_migrate_converts_removes_and_leaves_upstream_values_alone(self):
    delay = log.Event.new_message()
    delay.init("lateralDelay")
    upstream_delay = delay.to_bytes()
    params = FakeParams({
      "CalibrationParams": envelope(calibration()),
      "CarParamsPrevRoute": envelope(car_params()),
      "LiveParametersV2": envelope(b"\x00" * 16),  # not a valid vehicleParameters event
      "LiveDelay": upstream_delay,
      "SomethingElse": envelope(calibration()),
    })
    done = sp.migrate(params)
    self.assertEqual(done, {"CalibrationParams": "converted", "CarParamsPrevRoute": "converted", "LiveParametersV2": "removed"})
    self.assertEqual(params.values["CalibrationParams"], calibration())
    self.assertEqual(params.values["CarParamsPrevRoute"], car_params())
    self.assertNotIn("LiveParametersV2", params.values)
    self.assertEqual(params.values["LiveDelay"], upstream_delay)
    self.assertTrue(params.values["SomethingElse"].startswith(sp.MAGIC))  # not one of the cache keys
    self.assertEqual(sp.migrate(params), {})  # idempotent


if __name__ == "__main__":
  unittest.main()
