# Driving-data findings, round 2 (2026-12-13, all 617 long-mode segments)


## 1. Emulated-frame cadence vs the ESC latch (healthy)
- 0xCB (100 Hz): 99.99 % of gaps <= 16 ms; worst outside one event 70 ms. 0x1A0 / 0x161 the same.
- The only pause > 0.1 s: 3.0 s in route L seg 28 t=32 (joystick toggle), which latched the ESC (STATIC_STARTUP.md).
- So the latch risk is in mode switches and restarts, not in normal load.

## 2. Steering "overrides" are mostly hand weight, not corrections
- 721 steering-pressed episodes (>= 0.3 s) in 2.58 h of active lateral = 280 per hour.
- Lane centring is fine. Median lane-centre offset under openpilot is within about 0.10 m at every speed, the same as manual driving.
- Highway, by direction:
  - 461 left-torque presses barely move the car: median lateral change 0.01 m over 2 s, only 13 % > 0.3 m, about 1.4 deg of steering, median 0.6 s long. That is hand weight crossing the steering-pressed threshold.
  - 95 right-torque presses are real corrections: 38 % move the car > 0.3 m.
- Each press still counts as driver steering, which lowers the steering motor's torque gain (LAT_COMMANDS.md). Hand-weight presses therefore reduce steering authority for no reason.
- Long low-speed holds are in override_episodes.json (route AB segs 17-19: 20-30 s of about -290 torque in slow traffic).

## 3. Stops are slow and creep (confirms LONG_COMMANDS.md)
- 17 clean openpilot stops with no pedal use.
  - From 2 m/s to standstill: median 5.2 s, p90 8.1 s, worst 14.3 s.
  - Crawling below 0.6 m/s: median 2.7 s, worst 7.6 s.
  - Final gap to the lead: median 5.6 m, minimum 2.5 m.
- Worst cases:
- Restarts behind a lead that pulls away: in 4 of 8 openpilot moved on its own after a median 1.2 s (p90 1.7 s); in the other 4 the driver pressed the gas.

## 4. Lane changes
- 41 lane changes started under openpilot, all between 9 and 34 m/s. None had the blind-spot warning on.
- The lane-change state lasts a median 4.9 s.
- StarPilot's drivingModelData goes straight from laneChangeStarting to off; it never logs a "finishing" state.
- Driver torque is present for about a third to a half of each change.
- A lane-line-jump completion detector is NOT reliable. It flagged route L seg 13 t=50 as "not crossed", but the camera shows a completed left lane change. Completion needs another method (model path, or camera-based checking).

## Tooling added
- The cancache "model" table holds drivingModelData lane lines (leftY/rightY/probs, device frame: y right), lane-change state/direction, desiredCurvature and desiredAccel.
- Scripts: overrides.py (override episodes, plus override_episodes.json).
