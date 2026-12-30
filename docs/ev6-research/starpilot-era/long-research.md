# EV6 2025-26 HDA II — longitudinal research (step 1: passive CAN inventory)

Source: routes drive K (segs 5,8,9,11) and drive M (segs 3-7),
2026 Kia EV6 HDA II, StarPilot 7.0.3 + ev6-hda2-angle. Relay pass-through window
(first 10.6 s of route 7 seg 0, panda noOutput/elm327) excluded.

Buses: 0 = ACAN (ADAS ECU <-> front radar, camera side forwarded), 1 = ECAN, 2 = camera.

## ADAS ECU (0x730) frames openpilot long would have to replace on ECAN (bus 1)
All 14 addresses StarPilot's Ioniq 5 PE long replaces are present, valid HKG CRC + counter:
- templatable (static / few variants): 0x160, 0x1DA, 0x1EA, 0x38C, 0x1E0 LFAHDA_CLUSTER,
  0x1BA, 0x1E5 (blindspot front), 0x12A LFA (neutral status)
- must be generated: 0xCB LFA_ALT (steering to MDPS), 0x1A0 SCC_CONTROL, 0x161/0x162 (cluster),
  0x200 and 0x345 (8-byte, no HKG CRC, dynamic)
Templates (most common payload, bytes after CRC/counter): adas_ecu_candidate_frames.json

## Bus 0 (ACAN)
- 0x100 @100 Hz: ADAS ECU heartbeat (PE long emulates it)
- 0x395, 0x3a0, 0x3d0-0x3d4, 0x500: status frames, sender not yet attributed
- 0x3a5-0x3c4 @20 Hz: MRR35-format radar tracks (see below)

## Radar
KIA_EV6_2025 uses the MRR30 DBC (0x210-0x21f), which this car does not send ->
radarUnavailable=True. The car's radar speaks MRR35 (0x3A5 x32 on bus 0), which StarPilot
already parses for other cars. Validation: REL_SPEED + vEgo peaks at 0 m/s for stationary
clutter (62 % of 73,567 samples within +/-1 m/s), 18 valid tracks/cycle, 1.3-204 m.
No lead car was present on these drives, so lead accuracy is not yet checked.

## Open questions (need an active test, car parked)
1. Does 0x730 accept 10 03 / 28 01 01 on this FW (CV1 FBL6 1.00 1.03 250923)?
2. Which bus-1 / bus-0 frames actually stop when it goes quiet (confirms attribution)?
3. Do the MRR35 tracks (0x3a5-0x3c4) and 0x100/0x395/0x3a0/0x3d0 survive?
4. Does the MDPS accept LFA_ALT 0xCB from openpilot directly?

## Step 2 result: active ADAS ECU test (2026-12-08, parked, car READY)
Script: adas_ecu_quiet_test.py (panda elm327 param 1 — param 0 moves bus 1 to the OBD port).
- 10 03 to 0x730 on bus 1 (ECAN): positive response (ECU reachable, enters extended session)
- 28 01 01 (enable RX / disable TX): NRC 0x22 conditionsNotCorrect
- 28 03 01 (disable RX+TX, openpilot's production request): NRC 0x22 conditionsNotCorrect
- 28 00 01 (restore): also NRC 0x22 -> CommunicationControl is gated as a whole
- 10 01: positive. No frame stopped; everything present before/after.
Next hypothesis: ECU only allows 0x28 in a different vehicle state (e.g. ignition on, not READY).

## Step 2b: SUCCESS with car ON but not READY (Start pressed without brake)
- 10 03 + 28 03 01 accepted; ECU quiet 10 s under tester present; 28 00 01 + 10 01 restored; all frames back.
- Stopped while quiet (attribution confirmed = ADAS ECU 0x730): bus1 0xcb 0x12a 0x160 0x161 0x162 0x1a0
  0x1ba 0x1da 0x1e0 0x1e5 0x1ea 0x200 0x345 0x38c (exactly the 14 PE-replaced frames), bus0 0x100 0x500
  (bus2 copies are relay pass-through in elm327 mode).
- READY state -> NRC 0x22. So openpilot must silence the ECU at startup before READY (as upstream does at ignition).
- Dash showed a warning during the test.

## Step 3a: ACAN 0x100 decoded (EV6 is dynamic; PE's static heartbeat = same frame at rest)
24 bytes, HKG CRC + counter, 100 Hz, little-endian 16-bit fields:
| bytes | field | scale | source (r) |
|---|---|---|---|
| 4-5 | yaw rate, s16 | 0.01 deg/s | IMU_YawRtVal (0.9998) |
| 6-7 | steering angle, s16 | 0.1 deg | MDPS angle (0.9999), ~0.6 deg offset |
| 8-9 | vehicle speed, s16 (neg. in reverse) | 0.01 m/s | front wheel mean (0.9999) |
| 10-11 | 0 | | |
| 12-13 | 0x1FFF invalid; valid only at low speed with steering | ? | undecoded, PE keeps invalid |
| 14-15 | s16, yaw/lateral term | ~2.9 per deg/s | IMU yaw (0.998), not exact |
| 16-19 | 55 ff ff 00 (byte 17 rarely != ff around lane changes) | | |
| 20 | 0xA0 = cruise engaged & no gas; bit 3 (0x08) unexplained | | 100% agreement |
| 21-23 | 0 | | |
Values are filtered by the ADAS ECU (only 1-13% bit-exact), so the panda must range-check, not byte-compare.
Builder: ev6_acan_0x100.py — replay vs 23,994 stock frames: median err yaw 0.07 deg/s, angle 0.6 deg, speed 0.03 m/s.
0x500 (5 Hz, 16 bytes): byte 3 tracks speed (r=1.00), rest zero — not yet decoded.
