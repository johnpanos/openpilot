# Drive review, Dec 20 to 23, 2026

> **Corrected later on Dec 28.** The torque-filter replay in this report restarted strength from zero every minute, which skewed it.
> The filter does **not** make things worse above 56 mph (6.3% -> 5.5%, not 6% -> 8%). Also, B-43 (concrete barriers) was mostly a hand on the wheel, not shake.
> Use `proposal/1_TORQUE_FILTER.md` for the filter numbers.

Six drives had openpilot engaged: A, B, C, D, F, E. Total 320 engaged minutes (5.3 h).
Nothing was written to the drive. No driving code was changed. No changes are proposed yet; the list comes first.
Decel is in m/s². openpilot's limit is -3.5. Camera strips are in `frames/`, half-second traces in `traces/` (names in brackets).

## 0. Close calls

### Braking
| When | Speed | openpilot saw / asked | You | Likely cause |
|---|---|---|---|---|
| Dec 20 , B-55 [B2] | 34, then 23 mph | Red light, no car ahead. Braking began 4 s before you stepped in, asked up to -2.2 | Braked to -3.8, stopped in 17.6 m, just before the crosswalk | **Braked weakly.** Its last request needed about 24 m |
| Dec 20 , B-29 [B1] | 30 mph | Stopped queue around a right bend. Radar picked it up at 40 m, under half a second before you braked. Asked 0 | Braked to -3.1 | **Saw it late** |
| Dec 20 , C-19 [F6] | 34 mph | Roundabout ahead. Asked -0.2 | Braked to -2.0 | **Braked weakly**: did not slow for the roundabout |
| Dec 20 , B-53 [B8] | 65 mph | Exit ramp ending at a signal. Asked -0.9 | Braked to -2.6 | **Braked weakly** |
| Dec 20 , A-22 [F2] | 43 mph | Exit ramp ending at a junction. Asked -0.7 | Braked to -2.4 | **Braked weakly** |
| Dec 20 , A-14 [F1] | 71 mph | Slower traffic. Lead first held at 69 m as you braked. Asked -0.5 | Braked to -2.2 | **Saw it late** |
| Dec 23 , D-6 [F9] | 39 mph | Car near a stop sign. Lost it for about 1 s, asked 0 | Braked, peak -1.5 in the first 4 s | **Lost it, saw it late** |
| Dec 23 , D-103 [B3] | 57 mph | Traffic braked hard. Lead 42 m, asked the full -3.5 | Nothing | Handled. Smallest closing time 6.9 s. Already at the limit |
| Dec 23 , E-29 [B5] | 6 mph | openpilot was **off** | Braked to about -4.3 as a car crossed in front | Your own driving |

Milder: A-38 [F3] and D-4 [B9], both behind a lead with room to spare; you wanted more braking sooner.

### Turning
| When | Speed | What happened | Likely cause |
|---|---|---|---|
| Dec 20 , C-38 [B4] | 16 mph | Left signal on. openpilot swung left (asked 120 deg, wheel reached 88). You braked and steered hard right, around a median island | **Wrong path chosen.** It appears to have turned before the island |
| Dec 20 , C-18 [S1] | 30 mph | Left curve at night, 0.39 m over the double yellow for 4.5 s, seconds after an oncoming car | Late turn-in (weak steering), then it cut the inside |
| Dec 20 , C-18 [S2] and , C-20 [S4] | 33 mph | Right curves, 0.5 to 0.7 m over the line into the bike-lane buffer | **Path cuts the inside.** Car made 88 to 99% of the turn asked |
| Dec 20 , C-20 [S3] | 31 mph | Left curve, 0.35 m over the double yellow for 4 s | Same: 95% delivered |
| Dec 23 , D-24 [S6] | 60 mph | Left curve into a tunnel, 0.30 m over the left line | Same: 93% delivered |
| Dec 20 , B-43 [S7] | 20 mph | Curve between concrete barriers. Asked 46 deg, reached 36 | **Weak steering** (strength 0.56), partly your hand |
| Dec 23 , E-53 [B7] | 19 mph | During your right turn openpilot asked 60 deg left for about half a second. You overpowered it | **Wrong path chosen** |
| Dec 23 , E-40 [S5] | 60 mph | 0.33 m over the left line for 5.7 s | Your hand was pushing left |

### The torque-shake lead
Real, but it explains only part of the turning problem.
- The sensor shakes at 5 to 7 Hz, up to about +/-300, mostly with steeringPressed false. Strength falls 3.5 times faster than it recovers, so shake drags it down.
- Fits C-18 [S1] and B-43 [S7]: strength 0.66 and 0.56. In both, a steadier pull, likely a hand, is mixed in.
- Does not fit the right curves or the tunnel: strength was 0.85 to 0.95 and the car turned nearly as asked.
- Replaying StarPilot 1031153c's filter on your logs, share of turning time below 0.84 strength:
  10-22 mph 93% -> 63% (0.7 min); 22-36 mph 24% -> 13% (3.2 min); 36-56 mph 16% -> 15% (2.6 min); 56+ mph 6% -> 8% (78 min).
  Your real hold on the wheel still lowers strength the same. Replay cannot show how the car would respond.

## 1. Versions
Every engaged drive reads **212** at 40-44 mph (3.4 min in total; drive F had no time in that band). f53b7f7 was never on.
But 212 covers two versions, separated by byte 6 above 56 mph and by the angle added:

| Version | Drives | Above 56 mph | Engaged min |
|---|---|---|---|
| Original | A | 212, nothing added | 31 |
| First boost (e03361a) | B, C, D, F, E | 237, up to 8% added | 288 |

Driving models: Impala v1.3 on the phone (200 min) and the comma's built-in model (120 min). It switched mid-drive in 91 and 96.
Drive G (133 min) was never engaged.

## 2. Steering
Turn delivered / asked, steady curves, hands off. A small sensor offset made left read low and right read high; the last column removes it.

| Speed | Version | Left | Right | Offset removed | Minutes |
|---|---|---|---|---|---|
| 10-22 | boost | 92%* | 94%* | - | 0.2, 7 curves: too little to trust |
| 22-36 | boost | 93% | 98% | 96% | 0.3 |
| 36-56 | boost | 95% | 98% | 96% | 0.4 |
| 56+ | boost | 94-95% | 98% | 96.5% | 16.5 |
| 56+ | original | 86% | 85% | 85.5% | 1.4 |

*Looser curve rule. The original has too few curves below 56 mph. No band is over 100%.
- So the boost version is slightly under your 97% line, equally left and right.
- 20 line crossings deeper than 15 cm: **18 on the inside of the curve**, 1 on the outside (D-126, 68 mph, 0.17 m), 1 on a near-straight (C-23, 21 mph, 0.31 m).
- Jumpiness of the sent angle at 10-22 mph (deg/s, lower is smoother): A: 4.4 (2.6 min), B: 6.9 (0.6), C: 8.6 (0.6), D: 2.2 (3.2), E: 8.7 (0.3). The jumpier drives have under a minute each, so treat them as a hint.

## 3. Takeovers per engaged hour (5.34 h)
| Cause | Count | Per hour |
|---|---|---|
| You added steering in a curve | 48 | 9.0 |
| - of those, car really near the outside line | 4 (all on 83, original tune) | 0.8 |
| You held steering back | 15 | 2.8 |
| Late or weak braking (firm takeovers, checked one by one) | 9 | 1.7 |
| - braked weakly 6, saw it late 3 | | |
| Other firm braking: your own turn, exit or preference 8, wrong path 1 | 9 | 1.7 |
| Gentle brake takeovers (not sorted by cause) | 18 | 3.4 |
| Signals and lane changes | A | 15.5 |
| Other steering touches: hand weight, small moves | 31 | 5.8 |

All 9 late or weak cases were on Impala (2.7 per hour). That is not a fair model comparison: the built-in model drove almost only freeway.

## 4. Braking
Medians. "You" means openpilot was off.

| | Times | Gap when braking began | Closing time | Peak | Hardest |
|---|---|---|---|---|---|
| Behind a lead, 8-35 mph, openpilot | 12 | 27 m | 13.6 s | -1.3 | -2.1 |
| Behind a lead, 8-35 mph, you | 17 | 36 m | 10.2 s | -1.2 | -2.1 |
| Behind a lead, 56+ mph, openpilot | 7 | 56 m | 21.9 s | -1.4 | -3.4 |
| Full stops, no lead, openpilot | 4 | - | - | -1.7 | -1.9 |
| Full stops, no lead, you | 8 | - | - | -1.3 | -2.3 |
| Full stops, no lead, openpilot started and you finished | 3 | - | - | -2.5 | -3.8 |

- Behind a car it already sees, openpilot brakes about like you do. It usually had the lead 20 s or more before braking.
- The weak spot is stops with **no car ahead**: lights, ramp ends, roundabouts. There the driving model sets the braking, so the follow setting does not affect it.
- Follow setting while engaged: standard 266 min, aggressive 50, relaxed 3. Real gap above 34 mph: standard 1.79 s (122 min), aggressive 1.57 s (35 min).
- Gap behind a stopped car: 4.9 m typical.

## Not certain
- Lane positions come from the camera model; expect roughly 10 cm of error.
- Causes marked "wrong path" and hand vs shake are my reading of the traces and video.
- "You added steering" counts any push into the curve. 33 of the 48 were mid-lane and 11 were already near the inside line.

## Tests on the separate copy (openpilot-star-test)
| Step | Exit | Result | Dec 20 |
|---|---|---|---|
| scons | 0 | built | |
| test_runner | 0 | 1326 passed, 50 skipped, 1 expected failure | 1330 passed, 50 skipped |
| process replay | 0 | TEST SUCCEEDED | |
| opendbc car tests | 0 | 983 run, 315 skipped | 983, 315 skipped |

The 4 fewer passes are the 4 tests in test_ev6_bookmark.py, which the steps remove. No remaining test presses the star button, so the new is_star line is untested.
The last three ran at the same time in separate containers. Logs are in `test-logs/`.
