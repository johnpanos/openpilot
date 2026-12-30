# EV6 HDA II camera-bus arrays 0x235-0x248 (A) and 0x360-0x366 (B)

Source: 818 segments in the memmapped cache (`from cc import Cache`), comma four, 2026 Kia EV6 HDA II.
Decoder: `camera_decode.py` (`decode(addr, payload)`, `objects_at(frames)`, `lanes_at(frames)`, `line_y(line, x)`).
Analysis scripts: `s01_*.py` to `s52_*.py`. s11 then s12 write `/tmp/atab.npz` / `/tmp/afeat.npz`, which s13-s20 and s50 read. `s40_rlog_extract.py` (list in `rl_segs.txt`, 64 segments) writes `/tmp/rl/*.npz` from rlogs, which s42 and s49 read. `overlay.py SEG T out.jpg` draws both arrays and the radar on a road-camera frame. Follow-up results are in the section **Follow-up: open items** at the end.
Bit numbering: DBC little-endian (`@1`), bit = 8*byte + bit-in-byte. Bytes 0-1 are the CRC16 and byte 2 is the counter in every frame.

## Summary

| | What it is | Confidence |
|---|---|---|
| **A** 0x235-0x248 | The **front camera's vision object list**: one object per frame and up to 20 objects, filled from 0x235 upwards. **0x230** (bus 2, 16 B, same rate) is its header, and byte 3 of 0x230 is the object count. | high |
| **B** 0x360-0x366 | The **front camera's lane model**: cubic polynomials for the ego left/right lines (0x360), the next lines out (0x361), and the left/right road edges (0x363/0x364). 0x362 holds per-line metadata (valid, quality, type, colour, view range). 0x365/0x366 are always constant (unused). | high (geometry), medium (metadata) |

Evidence that A is camera-only (not corner radar, and not fused objects):
- It has a vision taxonomy: car, truck, pedestrian, cyclist and two-wheeler, with typical widths and lengths. Pedestrians get placeholder values (length 1.2 m and heading pi in 100 % of samples).
- It has an azimuth field and an azimuth-rate field. The azimuth fits atan(dy / (dx + 1.8 m)), so it is measured from a sensor about 1.8 m behind the distance origin. That is the windshield.
- Only 33 % of objects coincide with an MRR35 track. Range error grows with distance, from ±0.4 m at 10 m to ±2 m at 60 m and ±10 m beyond 100 m, the way vision range error does. Lateral error stays at about 0.3 m.

## Array A: object list (one object per frame)

Frames 0x235 to 0x248 are slots 0 to 19. Occupancy over all drives: slot0 0.88, slot1 0.71, 0.54, 0.40, 0.28, 0.18, 0.13, 0.08, 0.04, 0.02, and about 0 from slot 10 up. On average there are 3.7 objects per step and at most 15. Each slot carries a track ID that is unrelated to the slot number, so objects move between slots. Bytes 24-31 are always 0.
**Empty slot:** byte 3 == 0. The rest of the payload is then a fixed template (`00000000000080f30300e80308f4f13f3a01189431`).

| Field | Bits (start\|len) | Decode | Unit | Meaning | Evidence | Conf. |
|---|---|---|---|---|---|---|
| status | 24\|8 (byte 3) | enum | – | 0 empty; **0x23** normal (91 %); **0x2d** CIPV, moving (4.7 %, 97 % in the camera ego lane, median dx 50 m); **0x28** CIPV / in-path, stationary or stopped (4.2 %, 81 % ego lane, median dx 4.7 m, includes pedestrians); **0x24** in-path stationary object that is not the CIPV, almost only with ego stopped (0.1 %, 92 % ego lane, vEgo < 0.5 91 %); **0x09** VRU (pedestrian/cyclist) crossing close (dx 7 m, \|vy\| 3.7 m/s, 0.01 %). 0x28 + 0x2d appear together in 1.6 % of steps (two flagged objects) | s47/s48 (865 k objects, lanes from 0x360), frames `frames/enum_b3_24.jpg`, `frames/enum_b3_09.jpg` | high (0x23/0x28/0x2d), medium (0x24/0x09) |
| cipv | 27\|1 | bit | – | In-path / CIPV flag (bit 3 of byte 3; set for 0x28, 0x2d, 0x09) | See the CIPV comparison below | medium-high |
| age | 32\|8 | raw | cycles | Increments by 1 per 33 Hz cycle from creation, saturates at 255 | seg drive J-89 t=23-30: ID 12 goes 9 to 255 | high |
| id | 40\|8 | raw | – | Track ID. It stays the same while the object changes slot | The same ID keeps a continuous dx/dy while moving among slots 0-3 | high |
| motion | 48\|3 | enum | – | 2 = moving (99 % speed > 1 m/s), 3 = stationary (91 % \|speed\| < 0.5, mostly parked), 1 = standing/stopped (78 % pedestrians), 4 = stationary vehicle in or near traffic lanes (stopped car; 32 % ego lane, vEgo < 0.5 83 %), 5 = slow / starting (median speed 1.2 m/s) | s47 | medium |
| (spare) | 51\|1 | always 0 | | | | |
| class | 52\|4 (byte 6 >> 4; values 1-5 seen) | enum | – | **1 truck/bus** (median width 2.4 m, length 8.7 m), **2 car** (1.7 × 4.3 m, 89 %), **3 two-wheeler** (0.6 × 1.95 m, mostly parked), **4 cyclist** (0.55 m wide, moving 1.7-4.8 m/s), **5 pedestrian** (0.55 m, length fixed at 1.2, heading fixed at pi) | Video: `frame_c1.jpg` (class 1 = pickup with ladder rack), `frame_c4.jpg` (class 4 = cyclist), `frame_c5.jpg` (class 5 = pedestrians) | high (1, 2, 4, 5), medium (3) |
| direction | 56\|3 | enum | – | **3 preceding** (heading within 0.3 rad of pi 96 %), **4 oncoming** (heading near 0 92 %, all on the left), **7 crossing** (heading about 4.5 rad), 0 none/stationary, **1 alongside** (dx 2 m, adjacent lane, same speed), **2 overtaking** (dx 5 m, adjacent lane, vx +4 m/s), **5 cut-in** (93 % enter the ego lane within 1.5 s, 92 % moving toward the lane centre), **6 cut-out** (66 % moving away from the centre) | s47/s48 cut-in ground truth from the camera's own lanes; video `frames/enum_cutin.jpg` (car merging from the right, dir 5), `frames/enum_crossing.jpg` (intersection traffic, dir 7) | high (3/4/7), medium-high (5), medium (1/2/6) |
| moving flag | 59\|1 | bit | – | 1 for objects with speed > 1 m/s (98 %) | – | medium |
| orientation? | 60\|2 | enum | – | 0 for 84 %; 1 = heading about 2.45 rad, 2 = side view (heading about 4.5), 3 = heading about 3.8: probably the visible face / angle class of vehicles that are not aligned with the lane (75-91 % outside the ego and adjacent lanes) | s20, s47 | low-medium |
| b7 bits 6-7 | 62\|2 | enum | – | 0 = pedestrians and side-on vehicles, 1 = mostly stationary vehicles, 2 = mostly moving same-direction vehicles (82 % heading about pi). A visible-face or measurement-type code; not resolved | s48 | low |
| **dx** | **64\|12** | **raw × 0.05** | m | Longitudinal distance from the **front bumper** (the camera sits ~1.8 m behind it) | Against associated radar tracks: slope 0.04986, offset +0.1 to +0.4 m, r = 1.000. Near-field bias against the bumper-mounted radar is −0.2..+0.3 m (< 10 m), not the −1.8 m a camera origin would give; azimuth fits atan(dy/(dx+1.8)) | high |
| (spare) | 76\|2 | always 0 | | | | |
| **dy** | **78\|12** | **(raw − 2048) × 0.05** | m | Lateral position, **left positive** (same sign as MRR35 LAT_DIST and openpilot yRel) | Against radar LAT_DIST: x0 = 2045.7, median \|err\| 0.21 m. Video: right-side truck dy = −4.5 | high |
| **vx** | **91\|12** | **raw × 0.05 − 100** | m/s | Relative longitudinal velocity (negative = closing) | Against radar REL_SPEED: r = 0.998. Stationary objects read −vEgo (seg …89 t=20: −4.3 vs vEgo 4.3) | high |
| **vy** | **104\|10** | **raw × 0.05 − 25** | m/s | Relative lateral velocity, left positive | Against d(dy)/dt per track: slope 0.0508, x0 = 500.3, r = 0.82. ID 12 crossing at about 2 m/s reads raw 538 (+1.9) | high |
| ax | 115\|9 signed | raw × 0.05 | m/s² | Relative longitudinal acceleration. In practice it mostly tracks −aEgo (r = 0.77 with 0.2 s lag, even for moving objects); it does not follow the target's own acceleration (r = 0.01 against radar d(vRel)/dt + aEgo) | s44: scale bounds 0.048 (σ ratio) to 0.062 (reverse regression) | medium-low |
| **speed** | **125\|12** | **raw × 0.05 − 100** | m/s | Speed over ground along the heading, ≥ 0 | Preceding cars: median \|vx + vEgo − speed\| = 0.07. Against radarState vLead r = 0.99. Oncoming car (stopped ego) reads vx −8.75, speed +8.75 | high |
| azimuth rate | 138\|12 | (raw − 2048) × 0.001 | rad/s | Bearing rate | Against d(azimuth)/dt per track: 0.001006 rad/s/LSB, x0 = 2044.9, r = 0.82 | medium |
| **heading** | **151\|10** | **raw × 0.01** (0…2pi); decoder returns raw × 0.01 − pi | rad | Object heading. Raw pi = same direction as ego, 0/2pi = oncoming, about 3pi/2 = crossing | Fits the direction enum (above). Pedestrians always 314 | medium-high |
| **width** | **161\|6** | **raw × 0.05** | m | Object width | Medians: car 1.70, truck 2.40, pedestrian 0.55, two-wheeler 0.60 | high |
| (spare) | 167\|1 | 0 | | | | |
| **length** | **168\|8** | **raw × 0.05** | m | Object length | Car 4.3, truck 8.7 (up to 12.75), two-wheeler 1.95, pedestrian 1.2 (placeholder) | medium-high |
| **azimuth** | **176\|14** | **(raw − 8192) × 0.02** | deg | Bearing seen from the camera, left positive | Against atan2(dy, dx): r = 0.989, x0 = 8192 (objects > 20 m). Against atan2(dy, dx + 1.8 m): median err +0.06°, MAE 0.75° (2-15 m), 0.11° (> 30 m) | high |
| (spare) | 190\|2 | 0 | | | | |

The spare zero bits sit between the 12- and 10-bit fields at 76-77, 90, 103, 114, 124, 137, 150, 167 and 190-191, so the field boundaries are unambiguous.

**0x230 (header, bus 2, 16 B, sent first in each A cycle):** byte 3 = number of objects in A (r = 0.999, exactly equal 99.1 %). **byte 6 bit 7 = night / low-light mode** (1 in 99.8 % of night segments, 0 in 100 % of day segments, mixed at twilight). byte 5 is always 2. Byte 4 (0-5) correlates with the number of valid lane lines in 0x360/0x361 (r = 0.87) but is not equal to it. Byte 6 bits 0-6 (3-10, changes every 2-3 frames) and byte 7 (0/1, 1 % of frames, mostly daytime) are unresolved. Decoded by `decode(0x230, payload)`.

### A against MRR35 radar tracks (`s21_radar_match.py`, every 3rd segment, 10 Hz, 576 k object samples)
Association gate: \|Δd\| < max(2.5 m, 10 %), \|Δy\| < 1.5 m, \|Δvx\| < 2.5 m/s. Radar tracks counted only with STATE 3/4.

| range | camera objects | matched to a radar track | d err (radar − cam) median (p5..p95) | \|dy err\| p50 / p90 | \|vx err\| p50 |
|---|---|---|---|---|---|
| 0-10 m | 90.9 k | 48 % | +0.30 (−1.40..+2.10) | 0.25 / 1.05 | 0.07 |
| 10-20 m | 112.5 k | 40 % | +0.80 (−1.65..+2.10) | 0.30 / 0.95 | 0.07 |
| 20-40 m | 183.3 k | 23 % | +0.65 (−2.45..+2.75) | 0.35 / 1.10 | 0.14 |
| 40-60 m | 79.2 k | 38 % | +0.60 (−3.05..+4.10) | 0.30 / 0.95 | 0.23 |
| 60-100 m | 68.7 k | 29 % | +2.05 (−5.3..+7.0) | 0.40 / 1.00 | 0.43 |
| 100-205 m | 41.3 k | 21 % | +2.10 (−10.8..+12.1) | 0.55 / 1.20 | 0.84 |

- Match rate overall is 33 %: cars/trucks 33 %, pedestrians 33 %, two-wheelers 20 %, moving objects 48 %, **CIPV-flagged 86 %**. Most unmatched camera objects are parked or stationary cars. MRR35 seldom keeps those as STATE 3/4 tracks.
- Moving radar tracks inside ±25° and 80 m: 54 % have a camera object (0-20 m 69 %, 20-40 m 50 %, 40-60 m 57 %, 60-80 m 47 %). The radar carries 13 valid tracks per step against 3.7 camera objects.
- **CIPV against the openpilot radarState lead** (`s29_lag.py`, 181 k steps at 20 Hz):
  - Presence: radar lead present 59.7 %, camera CIPV present 38.6 %, both 35.4 %, radar lead without CIPV 24.3 %, CIPV without radar lead 3.2 %.
  - When both are present: dRel − dx median +0.25 m. \|err\| p50/p90 is 0.75 / 3.95 m; by range the median is −0.20 m below 10 m, +0.30 m at 10-25 m, +0.55 m at 25-50 m and +2.0 m at 50-100 m. \|yRel − dy\| p50/p90 is 0.20 / 0.55 m and \|vRel − vx\| p50/p90 is 0.10 / 0.77 m/s.
- **Latency:** see Follow-up item 5. Range is synchronous with the raw MRR35 tracks (best shift 0 ± 40 ms); vx lags MRR35 REL_SPEED by about 0.2-0.35 s, and openpilot's radarState by about 0.3-0.4 s. In the highway overlay, an oncoming car at −77 m/s relative is drawn about 15 m behind its image position, which fits that velocity/prediction lag plus the video frame alignment.

## Array B: lane lines and road edges

Each line is a cubic in a **right-positive** frame, with x in metres ahead of the **windshield camera** (s43: after removing a 0.12 s model lag, the heading-dependent offset against the model, whose origin is the comma device, gives an origin −0.27 / +0.09 m from the device, i.e. at the camera and not at the bumper):
`y_right(x) = c0 + c1·x + c2/2·x² + c3/6·x³`.
c0 has the sign of the model's leftY/rightY. A positive c2 bends right; this StarPilot build's `controlsState.curvature` has the same sign: it is −calc_curvature, so it reads negative while steeringAngleDeg is positive (left).
Encodings shared by every line (the invalid value is a fixed sentinel, and the centre is about sentinel / 2 except for c0):

| field | width | decode | unit | invalid raw |
|---|---|---|---|---|
| c0 offset | 12 u | (raw − 3000) × 0.01 | m | 3000 |
| c1 heading | 12 u | (raw − 2047) × 0.0008 | rad | 4094 |
| c2 curvature | 18 u | (raw − 127942.5) × 2e-6 | 1/m | 255885 (0x3e78d) |
| c3 curv. rate | 22 u | (raw − 1072386) × 2e-8 | 1/m² | 2144772 (0x20ba04) |

| Frame | Layout (start\|len) | Content |
|---|---|---|
| **0x360** | c0 L 24\|12, c0 R 40\|12, c1 L 64\|12, c1 R 96\|12, c2 L 128\|18, c2 R 160\|18, c3 L 192\|22, c3 R 224\|22 | **Ego left / right line.** All other bits are 0. Valid 88.7 % (L) / 84.2 % (R) of the time at v > 5 m/s. |
| **0x361** | same as 0x360 | **Next line out on the left / right** (median c0 −4.52 / +4.95 m) |
| **0x363** | c3 128\|22, c2 160\|18, c1 192\|12, c0 224\|12 (fields in reverse order) + header bytes 3-15 | **Left road edge** (c0 median −4.65 m, 1-99 %: −10.8..−1.7). Valid 80 %. Video: lies on the concrete median barrier. |
| **0x364** | same as 0x363 | **Right road edge** (c0 median +4.45 m). Valid 66 %. |
| 0x363/0x364 header | byte 3: edge track ID; byte 4: age (counts up, 255 = saturated, like A); byte 5: confidence 0-99 % (0 for 40 % of valid edges; r = 0.55 with speed); byte 7 low nibble: side (1 = left in 0x363, 2 = right in 0x364, constant); byte 7 high nibble: edge type 1-4 (3 most common); 80\|11: view-range start × 0.01 m (0 for half; 2.2-20 m otherwise); 91\|5: small flag 0-2; bytes 12-13 (16 bits, repeated in 14-15): view-range end × 0.01 m (r = 0.80 with speed, max 80.00 m) | medium (ID/age/side/range), low (type/flag) |
| **0x362** | L quality 24\|6, R quality 32\|6 (15-20 typical when valid, else 0; occasionally up to 38; meaning not resolved); L type 40\|3, R type 44\|3; L colour 48\|2, R colour 52\|2; **L valid 56\|2, R valid 60\|2 (3 = valid, r = 0.99 with 0x360 validity)**; 64\|4, 68\|4 (0-8, r = +0.60 / −0.44 with speed; unresolved); **LL valid 72\|2, RR valid 76\|2 (r = 0.99 with 0x361)**; **L/R view-range end 80\|11, 96\|11 × 0.1 m** (median 63 m, p95 112 m, r = 0.82 with speed; 50.0 m is a frequent default); 112\|7, 128\|7: almost always 0 (nonzero with large heading / low model probability; view-range start?); LL/RR view-range end 144\|11, 160\|11; LL/RR 176\|8, 192\|8 (mostly 0) | Line metadata. **Type** (video-checked, `frames/type_*.jpg`): **0 = dashed** (also 82 % / 64 % of crossed-line samples during lane changes), **1 = solid**, **5 = short wide dashes (lane-drop / merge line, right side)**; 2 and 4 rare and unconfirmed (4 seen on a solid yellow line beside a construction barrier). **Colour:** 1 = white, 2 = yellow (video: solid yellow left line = type 1 colour 2), 0 = unknown. Day (type,colour) counts, left line: (1,2) 1671, (0,1) 1610, (1,1) 634, (4,2) 333, (5,1) 71; right line: (0,1) 2867, (5,1) 1532, (1,1) 1242 |
| 0x365, 0x366 | constant | Unused. Checked over all 812 segments that carry them (937 k frames each): bytes 3-31 never change (`00…0004ba20008de70300fe0f0000b80b0000`, i.e. an invalid road-edge frame). |

### B against ground truth
- **Against the camera's own FR_CMR_03_50ms (0x1B5, bus 1) lane signals** (long-mode segments, both lines quality ≥ 2):
  - c0: r = 0.987 (L) / 0.989 (R), slope 0.00995 / 0.00988, x0 3003 / 2995, median \|err\| 4-5 mm.
  - c1: r = 0.95 / 0.97.
  - c2: r = 0.998 / 0.997.
  - c3: r = 0.78 / 0.80 (0x1B5 quantises at 4e-9).
  - So B carries the same lane model as 0x1B5, at full resolution and with more lines.
- **Against the openpilot model** (all segments, 20 Hz, prob > 0.8, no lane change; `s31_evalB.py`):

  | | bias (model − cam) | \|err\| p50 | p90 | p99 | r |
  |---|---|---|---|---|---|
  | left c0 | +0.051 m | 0.056 | 0.143 | 0.30 | 0.87 |
  | right c0 | −0.058 m | 0.064 | 0.160 | 0.39 | 0.87 |

  - Lane width: camera 3.53 m against model 3.41 m (\|diff\| p50 0.11, p90 0.25). The camera puts both lines about 5 cm further out, probably because it measures line centres or the outer edge.
- **Curvature:** the (L+R)/2 c2 against controlsState.curvature gives r = 0.916, \|err\| p50 9e-5 and p90 5e-4 1/m, and a slope of 1.015 on curves with \|k\| > 0.003.
- **Lane changes:** in 33 of 44 model lane changes (laneChangeState = 2), the crossed-side c0 jumps by more than 2 m within 8 s (median jump 3.47 m, the line hand-over). Example: seg drive V-20 t≈46.5, where the left line goes −3.6 to −0.1 m, 0.1 s after the model.
- Video: `verify_curve.jpg` (left-hand curve at night, all six polylines follow the road) and `verify_highway.jpg` (left line on the yellow line, left edge on the median barrier, right outer line on the next lane).

## Verification frames (in this folder)
- `verify_highway.jpg`: drive W-47 t=19.0. Boxes are A objects (red = CIPV), white ticks are A azimuths, cyan × are MRR35 tracks, green/blue are 0x360/0x361 lines, magenta are 0x363/0x364 edges. The CIPV box sits on the lead car, and an adjacent car at 50 m, dy −8 is on the right.
- `verify_curve.jpg`: drive V-24 t=13.0. A left curve; the two leads at dy +7 and +10 sit on cars that are themselves radar-confirmed.
- `verify_cyclist.jpg`: drive X-3 t=50.4. The cyclist is class 4 at 5.8 m, dy −1.9; an oncoming car at 41.8 m reads direction 4 with heading ±pi.
- `frame_c1/c4/c5.jpg`: class checks (truck, cyclist, pedestrians). `frame_c3.jpg`: class 3 at night. Nothing is clearly visible at the reported spot, so class 3 stays medium confidence.
- The projection uses comma four intrinsics (f = 1141.5, 1344 × 760), an assumed 1.3 m camera height and a 1.8 m camera set-back with no device calibration. Box and line placement is therefore approximate.

## Using it in openpilot
- **Second object list:** dx/dy/vx (and the vy/ax extras) can be merged like radar points. Use `id` as the track key, and fold the class/size into a vision-plausibility check for radar leads. Points to watch:
  - Range is as fresh as the radar, but vx lags by about 0.2-0.35 s (filtered), and ax mostly mirrors −aEgo.
  - Range bias about +0.5 m (camera short) at 10-50 m, and range noise of several metres beyond 60 m.
  - Stationary objects are well represented (parked cars, pedestrians), where MRR35 often drops them.
  - The `cipv` flag is a cheap independent lead selector. It agrees with radarState 86 % of the time when set.
- **Camera lanes:** 0x360 gives ego-lane c0-c3 at 20 Hz. It is valid about 85 % of the time and stays within about 6 cm of the model at p50. 0x361 and 0x363/0x364 add the adjacent lines and the road edges.


## Follow-up: open items (status, evidence, confidence)

### 1. Scales: resolved
- **Lane heading c1 = (raw − 2047) × 0.0008 rad** (high). Four references (s23, s42):
  - Kinematic dc0/dt = v·c1 gives 0.000802 (r = 0.73, 74 k samples). It depends only on the c0 scale, which is solid, and on vEgo. **This is the trusted one.**
  - 0x1B5 heading fields: 0.000804 / 0.000821 (r = 0.95 / 0.97).
  - Model lane-line heading from a quadratic fit of the modelV2 polyline over 0-23 m: 0.000667, r = 0.73. Too low, because the model polylines are smoother and straighter than the camera's.
  - Yaw relation dc1/dt = v·c2 − yawRate (cameraOdometry yaw; carState.yawRate is always 0 in these logs): 1/slope 0.0018, r = 0.38. Too noisy to use.

  The earlier 0.00077-0.00088 range came from an unsmoothed version of the kinematic fit.
- **Curvature c2 = 2e-6 1/m per LSB** (high): model polyline curvature 1.985e-6 (r = 0.90), vehicle curvature 1.96e-6 / slope 1.015, 0x1B5 1.95e-6.
- **Curvature rate c3 = 2e-8 1/m² per LSB** (medium-high).
  - Kinematics dc2/dt = v·c3 gives 2.13e-8 (r = 0.73), and 2.14e-8 (r = 0.77) on spiral transitions with \|c3\| > 300 LSB.
  - The model cubic coefficient (0-48 m) gives 2.17e-8 (r = 0.43).
  - 2e-8 also matches the c2 encoding pattern: half-range = sentinel × 10⁻ⁿ, scale = 2 × 10⁻ⁿ.
  - The 0x1B5 CrvtrDrvtv field fits half of that, which suggests its DBC factor (4e-9) is off by ×2.
  - The decoder now uses 2e-8; it used 1e-8 before.
- **Object ax = raw × 0.05 m/s², signed 9 bits** (medium-low, s44).
  - Against matched MRR35 tracks, ax follows −aEgo (r = 0.70; 0.77 with ego accel 0.2 s earlier). It barely follows the radar REL_ACCEL (r = 0.49) and not the target's absolute accel (r = 0.01).
  - So ax is a relative acceleration whose target-acceleration part is nearly zero; the camera does not estimate the target's acceleration usefully.
  - The scale is bounded between 0.048 and 0.062. 0.05 is the round value in that interval.

### 2. Geometry origin: resolved (medium-high)
- **Objects: dx is from the front bumper.**
  - Against the bumper-mounted MRR35, the median range bias is −0.2..+0.3 m below 10 m. A camera origin would give about −1.8 m.
  - The bias rises with range (+0.6 m at 40 m, +2 m at 60-100 m), so it is a scale or range-estimation error rather than an offset.
  - The azimuth field is measured from a point 1.8 m behind the dx origin: atan(dy / (dx + 1.8)) fits with median error 0.06° below 15 m. That point is the windshield camera, so the camera–bumper distance is about 1.8 m.
- **Lanes: polynomial x origin is the camera, not the bumper** (s43).
  - Shifting the camera c0 by +0.12 s minimises its error against the model (a fixed relative lag between the two).
  - After that, the residual against heading gives an origin −0.27 m (L) / +0.09 m (R) from the comma device, whose model frame also starts at the windshield.
  - A bumper origin would show about −1.8 m. With x measured from the camera, a line at the bumper is at line_y(x = 1.8).
- dy uses the car centreline in both arrays: the c0 lane centre bias is about 0 (L +0.05, R −0.06 m against the model).

### 3. Metadata: mostly resolved
- **0x362** (table above): valid (high), colour 1 white / 2 yellow (high, video), type 0 dashed / 1 solid (high, video and lane-change crossings), type 5 short wide dashes (medium, one video), types 2/4 unconfirmed (low). View-range end × 0.1 m (medium: r = 0.82 with speed, plausible range). The quality field is unresolved: 15-20 with odd values up to 38, and no relation to the model probability.
- **0x363/0x364 header** (table above): track ID, age, confidence %, side nibble, view range start/end in 0.01 m (medium); edge type values 1-4 not identified on video (low).
- **0x230:** byte 3 = count (high), byte 6 bit 7 = night mode (high, from solar elevation of 812 segments), byte 5 constant 2. Byte 4 (lane-related count?), byte 6 bits 0-6 and byte 7 remain open.
- **0x365 / 0x366:** never change in any of the 812 segments (937 k frames each): **resolved, unused**.

### 4. Enums in A: mostly resolved
Full tables are in the A bit map above (s47 over 866 k objects in every 2nd segment; lanes from the camera's own 0x360 polynomials evaluated at dx + 1.8 m, available for 29 % of objects within 80 m).
- **Cut-in is encoded:** direction = 5.
  - 93.5 % of those objects are in the ego lane 1.5 s later, and 92 % move toward the lane centre. The base rate for adjacent-lane objects is 1.9 %.
  - 0x2d objects in an adjacent lane also enter the ego lane 40 % of the time. The CIPV flag is set early for cut-ins.
  - Video: `frames/enum_cutin.jpg`, an SUV crossing the right line at 11 m.
- **Cut-out:** direction = 6 (66 % moving away).
- **No explicit lane-assignment field was found.** No byte 7 or byte 3 value separates the left, ego and right lanes; only the in-path flag (bit 3 of byte 3) does.
- Video checks:
  - Crossing (dir 7, side-on cars at an intersection): `frames/enum_crossing.jpg`.
  - 0x24 (parked car straight ahead while ego is stopped in a parking lot): `frames/enum_b3_24.jpg`.
  - 0x09: `frames/enum_b3_09.jpg` shows a cyclist at az −52°, outside the comma camera's view, so it is not verifiable.
  - Oncoming: `verify_cyclist.jpg`.
  - Stopped lead (0x28, mot 4): `frames/q_cipv_noradar2.jpg`.
- Open: byte 7 bits 6-7, the exact orientation bits, the motion value 5.

### 5. Timing: resolved
From rlog logMonoTime (`s49_timing.py`, 64 segments):

| frames | period | std | p1 / p99 |
|---|---|---|---|
| A (0x230 + 0x235-0x248) | 30.0 ms (33.3 Hz) | 2.6 ms | 20 / 40 ms |
| B (0x360-0x366) | 50.0 ms | 2.6 ms | 40 / 60 ms |
| radar MRR35 | 50.0 ms | – | – |
| 0x1B5 | 50.0 ms | – | – |

- Jitter is 10 ms quantised (a 10 ms scheduler); no cycle was dropped (no gap over 1.5× the period).
- 0x230 always arrives first, and the 20 A slots of one cycle spread over about 20 ms (p99 32 ms). B's 7 frames spread over about 40 ms. Group a snapshot by cycle, not by arrival.
- **Latency against MRR35** (CIPV matched to the nearest radar track at 100 Hz, 46 k samples while \|d vRel/dt\| > 1 m/s²):
  - Camera range: best at a 0 ms shift (MAE 0.80 m, rising to 0.83 m at ±40 ms).
  - Camera vx: best when the camera is taken 200-360 ms later (MAE 0.72 against 0.88 unshifted).
  - So range is timely (within about ±40 ms of the radar), and the velocity estimate lags by about 0.25 s.
- B against the openpilot model: the model's leftY matches camera c0 from 0.12 s later. That is relative, because the model has its own latency.

### 6. Behaviour and quality: resolved (with sample sizes)

**Detection range per class** (s50; `/tmp/atab.npz`, every 4th segment, 33 Hz). Objects first appear at age about 9 (the confirmation delay).

| class | first detection dx p50 / p90 | approaching (vx < −3 m/s) p50 / p90 | any sample p95 / max |
|---|---|---|---|
| car | 37 / 87 m | 38 / 97 m | 108 / 205 m |
| truck | 57 / 115 m | 84 / 129 m | 155 / 205 m |
| pedestrian | 22 / 47 m | 28 / 53 m | 46 / 108 m |
| cyclist | 23 / 46 m | 22 / 53 m | 58 / 90 m |
| two-wheeler | 37 / 55 m | – | 61 / 146 m |

**Day against night** (solar elevation > 6° / < −6°, v > 5 m/s):

| | objects per step | pedestrians per step | P(CIPV \| radar lead < 60 m) | radar match of moving objects | left line valid | \|model − c0\| p50 |
|---|---|---|---|---|---|---|
| day | 5.0 | 0.144 | 0.976 | 0.505 | 0.909 | 3.9 cm |
| night | 3.7 | 0.058 | 0.969 | 0.435 | 0.900 | 3.8 cm |

- Lead and lane performance hardly change at night. Fewer pedestrians and fewer distant objects are reported.
- The class mix shifts at night: two-wheelers 0.4 % (day) against 2.9 % (night), possibly misclassified reflectors or posts.

**False positives:**
- I checked 4 day samples of moving objects older than 30 cycles, within 40 m, with no radar match. All 4 are real objects:
  - a box truck in the right lane (`frames/q_fp2.jpg`, radar points spread along the trailer);
  - an oncoming car (`frames/q_fp1.jpg`);
  - two side/crossing cars.
- Unmatched objects are mostly radar-association misses: long vehicles, oncoming or crossing cars, and the 0.25 s velocity lag. No clear phantom was found, though 4 samples cannot rule out a rare one.

**Track ID stability:**
- ID runs: median 0.7 s and p90 7.1 s. 41 % of runs are under 0.5 s; these are short-lived far detections.
- Inside a track, position jumps (> 3 m / 15 % or > 1.5 m lateral between frames) occur in 0.2 % of frame pairs.
- Fragmentation: 14 % of tracks longer than 1 s are continued by a new ID at the same place within 0.6 s. Merge by position if continuity matters.

**CIPV against the openpilot lead** (day, v > 3 m/s, 17.3 k steps):
- Radar lead < 40 m without a camera CIPV: 2.0 %. Camera CIPV without a radar lead: 7.1 %.
- On video:
  - `frames/q_radarlead_nocipv1.jpg`: openpilot picks a car at yRel −3.6 on a right-hand curve; the camera puts it outside the lane. Camera plausible.
  - `frames/q_radarlead_nocipv2.jpg`: openpilot picks an SUV in the left lane (yRel +5); the camera does not. **Camera right.**
  - `frames/q_cipv_noradar2.jpg`: a car stopped at a red light 43 m ahead; openpilot has no lead (stationary radar target); the camera flags it (mot 4). **Camera right.**
  - `q_cipv_noradar1`: the camera flags a cyclist 12 m ahead in the lane; openpilot has no lead.
- In this small sample the camera was right in every disagreement.

### 7. Bus behaviour: resolved (high)
- **Panda forwarding:**
  - In both long and stock mode, every A/B/0x230 frame received on bus 2 is retransmitted by the panda onto bus 0. The rlog has a src 128 TX echo with the same count as src 2 (2.31 M against 2.31 M A frames in 64 segments).
  - The CAN cache does not keep src 128 echoes, so they do not show in it.
  - In **stock** mode the panda also forwards the MRR35 tracks 0x3A5.. from bus 0 to bus 2 (src 130). In long mode it does not.
  - The camera's accuracy against radar is no better in stock than in long (s51: \|d err\| p50 0.65 / 1.45 / 2.45 m stock against 0.65 / 1.00 / 2.15 m long), so the camera does not fuse those radar tracks. **A is camera-only.**
- **Sporadic native bus 0 copies** (the cache's 102 k frames): they are the harness relay passthrough.
  - They appear in the first about 5-11 s of segment 0 of every route, before openpilot starts forwarding; src 128 starts at t = 10.9 s in drive J-0.
  - They also appear for the whole of the 47 `other:0x0` segments (pandaStates safety model `elm327`, relay closed). There 0x235 and the radar 0x3A5 appear identically on bus 0 and bus 2 (payload equality 100 %).
- Bus 1 0x235 / 0x360 (10 Hz, 812 segments) are **different ECAN messages** that share the IDs, not copies.
- **Stock ADAS ECU consumption** (s41, all 129 stock segments, 20 Hz):
  - The ECU's lead (0x1A0 SCC_CONTROL ACC_ObjDist / ObjRelSpd on bus 1, mirrored into 0x162 LEAD_DISTANCE) follows the **radar**: \|ACC_ObjDist − nearest radar track\| p50 0.35 m against 1.45 m for camera CIPV dx; relative speed error 0.08 against 0.30 m/s.
  - When the camera has a CIPV with no radar track near it (5.4 k steps), the ECU reports a lead only 2.8 % of the time, and never at the camera's range.
  - However, 91.6 % of ECU-lead steps also have a camera CIPV. The camera list is consistent with being a confirmation input to the ECU's radar-ranged lead, but no ECAN output was found that carries camera-only information.
  - Partially resolved (medium): ADAS ECU lead = radar-ranged, camera-confirmed.

## Still open
- A: byte 7 bits 6-7 (visible-face / measurement code?), orientation bits 4-5 exact meaning, motion value 5, the 0x24 / 0x09 semantics beyond the descriptions above.
- 0x230: byte 4, byte 6 bits 0-6, byte 7.
- B: 0x362 quality field, line types 2/4, nibbles 64\|4 and 68\|4, view-range start fields; edge type values in 0x363/0x364.
- The ADAS ECU's use of the camera list: only indirect (confirmation) evidence.
