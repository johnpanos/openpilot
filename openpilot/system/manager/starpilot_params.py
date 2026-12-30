"""Keep what StarPilot learned when a comma moves from StarPilot to this fork.

StarPilot stores the learned caches (camera calibration, vehicle parameters, torque, lateral delay) and the car-params
caches in an envelope: b"SPCACHE\\x01", a big-endian uint32 header length, a JSON header, then the exact Cap'n Proto
bytes upstream openpilot stores. Upstream readers can't parse the envelope (the UI crashed on CarParamsPersistent), so
manager unwraps them once at start. A value that does not unwrap to a valid message of the right kind is removed, so
the learner starts fresh, which is what would happen anyway.
"""
import json
import struct

import fastcapnp as capnp

from openpilot.cereal import log
from opendbc.car.structs import car

MAGIC = b"SPCACHE\x01"
MAX_HEADER_BYTES = 4096

# key -> (root, Event service or None)
KEYS = {
  "CarParamsCache": (car.CarParams, None),
  "CarParamsPersistent": (car.CarParams, None),
  "CarParamsPrevRoute": (car.CarParams, None),
  "CalibrationParams": (log.Event, "extrinsicsCalibration"),
  "LiveParametersV2": (log.Event, "vehicleParameters"),
  "LiveTorqueParameters": (log.Event, "lateralTorqueParameters"),
  "LiveDelay": (log.Event, "lateralDelay"),
}


def unwrap(key: str, raw: bytes) -> bytes | None:
  """The payload inside a StarPilot envelope, if it is a valid message of the kind upstream stores under key."""
  if key not in KEYS or len(raw) < len(MAGIC) + 4 or not raw.startswith(MAGIC):
    return None
  size = struct.unpack_from(">I", raw, len(MAGIC))[0]
  start = len(MAGIC) + 4
  if size > MAX_HEADER_BYTES or start + size >= len(raw):
    return None
  try:
    header = json.loads(raw[start:start + size])
  except ValueError:
    return None
  payload = raw[start + size:]
  if not isinstance(header, dict) or header.get("payload_bytes") != len(payload) or len(payload) % 8:
    return None
  root, service = KEYS[key]
  try:
    with root.from_bytes(payload) as msg:
      if service is not None and msg.which() != service:
        return None
      if service is None and not msg.carFingerprint:
        return None
  except (capnp.KjException, ValueError):
    return None
  return payload


def migrate(params) -> dict[str, str]:
  """Unwrap every StarPilot envelope in params; returns key -> 'converted' | 'removed' for the keys it touched."""
  done = {}
  for key in KEYS:
    raw = params.get(key)
    if not isinstance(raw, bytes) or not raw.startswith(MAGIC):
      continue
    payload = unwrap(key, raw)
    if payload is None:
      params.remove(key)
      done[key] = "removed"
    else:
      params.put(key, payload)
      done[key] = "converted"
  return done
