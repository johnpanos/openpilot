# EV6 HDA II longitudinal command frames: stock vs our emulation

Data: the cc cache (818 segments). "Stock" means bus 1 0x1A0 and bus 0 0x100/0x500 in stock-mode segments (0x7891), plus the
first ~5 s of every long-mode route, before the ADAS ECU is silenced. "Ours" means bus 129/128 in long-mode segments (0x7895).
Stock SCC was engaged only on drive M segs 3-8: 123 s in ACCMode 1 and 53 s in ACCMode 2, at 10.2-17.5 m/s, with no lead,
no stop, and aReq always between -0.70 and +1.10. Everything said here about stock engaged behaviour comes from that window.
Scripts are in this folder (see the end). All bit numbers are little-endian (DBC `start|size@1`).

**About cmd_diff.txt:** that file decoded the DBC's big-endian (`@0`) fields wrongly. Its "ZEROS_7 = 8/40", "JerkUpper 6",
"VSetDis 17" and "bits 100-102 / 152-156" are artifacts. The real byte values are given below.

## 1. 0x1A0 SCC_CONTROL field map (32 bytes, 50 Hz)

Every set bit in both datasets falls inside the fields below. Outside them, stock sets only bit 47 (fault frames) and bit 78 (51 frames).

| bits | field | encoding | stock values per state | ours (current code) | conf. |
|---|---|---|---|---|---|
| 0-15, 16-23 | CRC, counter | HKG CAN-FD | | ok (counter restarts at 0 at handover, see §4.12) | high |
| 24-34 | ACC_ObjDist | 0.1 m, 204.6 = none | 204.6 with no lead. **Also filled when not engaged** if a lead is present (radar dRel ±0.5 m) | lead only when enabled | high |
| 35-43 | ACC_ObjRelSpd | 0.1 m/s - 16.4, 34.6 = none | as above | same | high |
| 44-45 | SET_ME_3 | | always 3 | 3 | high |
| 46 | ObjValid (inverted) | 1 = no object | 0 with lead, else 1 | same | high |
| 47 | | | 1 only in fault frames (byte 5 = 0xFF) | 0 | high |
| 48-55 (byte 6) | const | | 0x64; 0xFF in fault frames (route T segs 0-2, in P) | 0x64 | high |
| 56-63 (byte 7) | ECU status | bit0 = OK | **0x01** normally. 0x07 in fault/unavailable episodes (drive K seg 8, drive T segs 0-2). 0x03 rarely (M seg 6 50.5 s, seg 8 13.6 s; mode 4/0, 1.7-11.5 m/s) | 0x01 (route N sent 0, and TCS.ACCEnable went to 3) | high for 0x01, low for bits 1-2 |
| 66 | MainMode_ACC | | 0 in mode 0. **1 in modes 1/2/4** | 1 whenever cruise is available, **including mode 0** | high |
| 68-70 | ACCMode | | 0 = off, 1 = active, 2 = gas override, 4 = paused after brake cancel (set speed kept) | 0/1/2; never 4 | high |
| 76 | CRUISE_STANDSTILL | | never set (no stock stop) | set with StopReq at standstill | n/a |
| 78 | | | 1 for 1.0 s right after stopping in mode 4 (M seg 8, 5.54-6.54 s) | 0 | low |
| 88-90 | DISTANCE_SETTING | | **2** in modes 1/2, **0** in modes 0/4 | **7** when enabled | high (value), low (meaning) |
| 96-103 (byte 12) | VSetDis | **mph** (= round(vCruise_kph × 0.6214), 99.6 %) | **0xFF** when off (mode 0). Set speed in modes 1/2/4 | 158 (=255 kph) or a stale set speed in mode 0; 0x00 in the very first frame | high |
| 105-107 | SET_ME_2 | | 4; 6 only in fault frames | 4 | high |
| 108-110 | SCC_ObjSta | | 0 (1 for 6 frames in mode 4 with a lead) | 2 with lead | low (no stock engaged lead) |
| 128-138 | **aReqValue** | 0.01 - 10.23 | = rate-limited aReqRaw (§2). 0 in modes 0/2/4 | = aReqRaw | high |
| 140-150 | **aReqRaw** | 0.01 - 10.23 | controller target. **Keeps running in mode 2** (override) | 0 in mode 2 | high |
| 152-158 (byte 19 & 0x7F) | **JerkUpperLimit** | 0.1 m/s³ | see §2 | see §2 | high |
| 160-166 (byte 20 & 0x7F) | **JerkLowerLimit** | 0.1 m/s³ | see §2 | see §2 | high |
| 168-173 (byte 21) | flag 0x3F | | 0x3F (all 6 bits) **exactly while aReqRaw sits at -0.70** after a gas-override release (M seg 4 4.52-6.58 s, seg 7 46.82-48.74 s) | never | medium (pattern), low (meaning) |
| 176-178 | OBJ_STATUS | | not engaged with a lead: **6** (57 %) or 0. Engaged with a lead: unknown | 2 with lead | low |
| 184 | StopReq | | never set | set while stopping/standing | n/a |
| 192-202 | desired distance | 0.1 m, 204.6 = none | modes 1/2: **5.0 + 1.11·v** m (resid. p99 0.13 m, gap 2, v 10-17.5 m/s). 204.6 when off. 204.7 in fault frames | 1.625·v, min 3.5 | high in range |

Bytes 10, 14, 15 and 26-31 are always 0. The DBC's ZEROS_*/NEW_SIGNAL_* overlaps don't exist in the data.

### State signatures (bytes 7/8/9/11/12/19/20/21, stock)
| state | stock (evidence) | ours |
|---|---|---|
| cruise off, P/not READY | `01 00 00 00 FF JU 0F 00` (JU from the speed table, 1.5 at rest) | `01 04 00 00 9E 1E 0A 00` |
| cruise "available", never set | same as off: stock has no mode-0/main-on state. Pressing the cruise button engages directly (M seg 3 57.78) | `04` + stale/158 set speed |
| engaged, cruising | `01 14 00 02 vset JU JL 00` | `01 14 00 07 vset ..` |
| gas override | `01 24 00 02 vset 0A 0F 00`, aReqValue 0, aReqRaw live (M seg 3 58.0 to seg 4 4.5) | `01 24 00 07 vset 0A 32 00`, aReqRaw 0 |
| override released, raw at -0.70 | mode 1 + byte 21 = 3F (M seg 4 4.52) | no equivalent |
| brake cancel | `01 44 00 00 vset JU 0F 00` (mode 4, set speed kept; M seg 5 41.10, seg 6 39.30, seg 7 48.74) | `01 04 00 00 vset 1E 0A 00` |
| cruise button in mode 4 | goes to mode 0, VSetDis FF. A second press engages at the current speed (M seg 6 4.46/5.62) | n/a |
| standstill hold | **no stock data** | `14 10 07 .. 00 00`, StopReq 1 |
| fault | b5..b7 `FF FF 07`, b13 0C, distance 204.7 (drive T segs 0-2) | never |

## 2. aReqValue, aReqRaw and the jerk fields (main finding)

- **Stock aReqValue = aReqRaw put through a rate limiter: +JU·dt when rising, -JL·dt when falling, every 20 ms frame.** Replaying
  the limiter from aReqRaw, JU and JL reproduces stock aReqValue to |err| p50 0.000, p99 0.009, max 0.039 (jerk2.py).
  Over 0.2 s windows, the limited slope / JU = 0.98-1.01. Examples: M seg 4 21.07-22.06 s (raw steps to +0.7, value climbs
  at 0.7 m/s³ = JU 0.7) and 4.66-5.06 s (falls at 1.5 m/s³ = JL 1.5). In 95.6 % of engaged frames value == raw.
- **The car follows aReqValue, not aReqRaw.** The fitted response is rms 0.056 on value vs 0.078 on raw (respfit.py).
- **Stock JU/JL schedule (engaged):**
  - aReq > 0: JU 0.6-0.7, JL 2.8-3.0. Slow going up, fast coming back down.
  - aReq < 0: JU 1.5-1.7, JL 1.5.
  - aReq ≈ 0: a mix of (0.6/0.7, 1.5/3.0).
  - The 0.6 vs 0.7 and 2.8/2.9/3.0 variants look speed-related (0.6/2.8 at ~17 m/s, 0.7/3.0 at 10-16 m/s); there's too little range to fit them.
- **Stock JU/JL when not engaged (modes 0, 4, and 2/override):** JL = 1.5. JU depends on speed: 1.5 at v<0.5, 1.4 at 0.5-2, 1.3 at 2-4,
  1.2 at 4-6.3, 1.1 at 6.5-8.3, 1.0 at ≥8.5 m/s (sharp steps, about 0.3 m/s of hysteresis). Override uses the same table (1.0 at 10+ m/s), JL 1.5 (3.0 in 6 % of frames).
- **Ours:** aReqRaw == aReqValue always. JU/JL **flicker frame-to-frame between 0.6 and 3.0 (JL 0.6↔5.0) in 13-20 % of
  engaged frames** in routes J, X and AC (stock: 0.4 %). This is the 3.0/5.0 "unsmoothed" path in PELongitudinalPolicy alternating with the 5-frame tuning update.
  During StopReq, JU/JL alternate (0,0) ↔ (0.5, 0.6-1.4). aReqValue steps by up to 0.36 per frame (routes X and AC, right after override release)
  and up to 3.32 (route J). Stock never steps by more than 0.06 per frame.
- **Does the car use the jerk fields?** Probably yes (medium confidence). On route J, passing our aReqValue through *our own* JU/JL
  limiter before the response model cuts rms from 0.112 to 0.101. No fixed limiter (0.6-3.0) does better than 0.108 (limtest.py).
  Routes X and AC have too few fast steps to tell. An event-based check is noisy and shows the car sometimes exceeding the sent JL.
  Either way, stock always sends a value that already obeys its own limits, so the safe emulation is to do the same.

## 3. How the car responds

| aspect | finding | conf. |
|---|---|---|
| Acknowledge | TCS 0x175 ACC_REQ (bit 68) follows ACCMode 1/2 about 40 ms later (stock 41 ms, ours 33 ms). ACCEnable (bits 66-67) = 0 whenever byte 7 ≠ 0 and in D. With byte 7 = 0 (route N) it is 3 and the car never engaged | high |
| Powertrain | VCU **0x2B5 bit 46** = ACC torque control active: 1 in mode 1, 0 in override/paused. Same for stock and ours (ours 99.9 %) | high |
| Measured accel | TCS 32:11 (aBasis, 0.01-10.23) and 48:11 (−1024, 0.01 scale) both equal the measured accel (≈ aEgo). Neither is an echoed reference | high |
| Tracking | aBasis ≈ 0.93 × first-order-lag(aReqValue, τ 0.15-0.4 s) after a 0.20-0.32 s dead time, bias -0.02 m/s². Effective lag ≈ 0.5 s. Stock (rms 0.056) and ours (routes J 0.111, 2e 0.070, 35 0.067) match | high |
| Decel flags | TCS byte 9 bit 76 = ACC decel active (aReq ≲ -0.1). Bit 74 = stronger decel (aReq ≲ -0.5, probably brake lamp/friction). Bit 72 = standstill hold (hydraulic pressure 0x060 up to ~310 in our holds). The 0x060 pressure stays 0 while moving: decel is regen | high (76, 72), medium (74) |
| Gas override | TCS bit 80 = 1 in mode 2. VCU bit 46 drops (stock 0 ms, ours 92 ms p50 after our ACCMode 2: we flag first) | high |
| Brake | TCS DriverBraking (bit 81). Stock ECU cancels to **mode 4**, not mode 0 | high |
| Stopping (ours) | StopReq is asserted at 0.2-0.47 m/s **with aReq forced to 0** (`create_ccnc_acc_control` zeroes accel when stop_request). The car then creeps or holds speed: AC seg 56 52.7 s went 0.37→0.28→0.35 m/s and took 6 s to stop. On route J, standstill came 1.8-4.5 s after StopReq, or never before the driver intervened. Once stopped, TCS hold (bit 72) engages. Resume after StopReq drops: 0.6-1.0 s to 0.3 m/s | high (behaviour); stock reference missing |
| Startup handover | ECU's last frame at ~5.1-5.5 s, our first frame 0.4 s later. No TCS reaction | high |

## 4. Mismatches, most important first

1. **aReqValue not limited the way stock limits it, and JU/JL inconsistent with it** (§2). Stock: aReqValue = limit(aReqRaw, JU, JL) every frame.
   JU/JL are a smooth function of state: accel (0.6-0.7 / 2.8-3.0), decel (1.5-1.7 / 1.5), idle and override (speed table / 1.5). Ours: JU/JL flicker 0.6↔3.0
   (and 0↔0.5 when stopping), and aReq jumps up to 0.36-3.3 per frame. Fix: compute JU/JL deterministically, apply the same limiter
   to aReqValue, put the unlimited target in aReqRaw, and never send JU=JL=0. *Matters because the car appears to use JU/JL and follows aReqValue.*
2. **Stop with aReq = 0 + StopReq.** The car does not brake to a stop: it creeps for 2-6 s at about 0.3 m/s. Stock behaviour at a stop is unknown,
   but keeping a negative aReqValue (stock would rate-limit it at JL ≈ 1.5) until standstill, and only then requesting the hold, would fit
   what the car does with aReq.
3. **Override.** Stock keeps aReqRaw live during override (aReqValue 0) and sends JU = the speed table (1.0 at >8.5 m/s), JL 1.5. Ours sends raw 0, JU 1.0, JL **5.0**.
   On release, stock ramps aReqValue from 0 at the jerk limits (M seg 6 14.22: 0→+1.06 over 1.5 s). Ours has stepped by -0.36 in one frame.
   Stock also sets byte 21 = 0x3F while raw is held at -0.70 after release.
4. **Mode/main semantics.** Stock never sends ACCMode 0 with MainMode 1 (byte 8 = 0x04). Ours sends it in every not-engaged state.
   Stock values: off → `0x00`, VSetDis **0xFF**, DIST 0. After a brake cancel → **ACCMode 4** (`0x44`), set speed kept, DIST 0. Mode 4 → off on a cruise-button press.
   The ESC doesn't react differently (ACCEnable 0, ACC_REQ 0 either way), so this matters for the cluster/radar, not for control.
5. **VSetDis when not set**: stock 0xFF. Ours 158 (255 km/h in mph), a stale value, or 0x00 in the first frame.
6. **DISTANCE_SETTING**: stock 2 in modes 1/2, 0 otherwise. Ours 7.
7. **Desired-distance field (192:11)**: stock 5.0 + 1.11·v m at gap 2. Ours 1.625·v (min 3.5): 24.4 m vs 21.7 m at 15 m/s.
8. **Idle JU/JL**: stock JU from the speed table (1.5 at rest), JL 1.5. Ours 3.0 / 1.0.
9. **ACAN 0x100 byte 16 is a gear field**: stock P = 0x04 or 0x00 (READY state, not verified), R = **0x74**, N = 0x64/0x65, D = 0x55 (bit 128 = D r 0.98,
   bit 133 = R r 0.985, bit 134 = not-P r 0.998). Ours always 0x55, even in reverse (while byte 8-9 speed goes negative). Byte 20 bit 3 (0x08):
   stock 94 % in P, 33 % engaged, 2 % D idle. Ours never sets it. Meaning unknown (no correlation found).
   Bytes 12-13: stock valid in D idle at low speed. Ours always 0x1FFF.
10. **Lead object fields**: stock shows ObjDist/RelSpd/ObjValid=0 while *not* engaged, with OBJ_STATUS 6 / ObjSta 0. Ours only when enabled, with
    OBJ_STATUS 2 / ObjSta 2. Engaged-with-lead stock values are unknown.
11. **Handover**: our counter restarts at 0. There is a 0.4 s gap after the ECU's last frame, and our first frame has VSetDis 0, Main 1, JU 3.0, JL 1.0.
    The ECU's frames at that moment: `01 00 00 00 FF .. 0F 0F`. No car reaction was seen.
12. **0x500**: matches (byte 3 = floor(speed m/s), stock 91 %, ours 99.5 %; the rest is 0). Stock occasionally sends 127 in reverse.
13. Byte 7 = 1: correct, keep it.

## 5. Stock data that would resolve the unknowns
1. **Stock stop-and-go behind a lead**: approach, stop, hold for more than 3 s, resume (button and auto). This would give StopReq,
   CRUISE_STANDSTILL and aReq/JU/JL near 0 m/s, the hold, and the lead OBJ_STATUS/ObjSta while engaged.
2. **Stock decel beyond -0.7**: lead cut-in, or several SET- presses at once. Is -0.70 a cruise-only cap? What JU/JL does stock use for hard decel? Does byte 21 0x3F recur?
3. **Stock engaged at <10 m/s and >18 m/s**, to fit the JU/JL speed dependence and the headway formula.
4. **Cycle the gap setting** (1-4) while engaged, to decode DISTANCE_SETTING and the headway slope per gap.
5. **RES from mode 4**, and a cruise-button press at standstill, to cover the remaining mode transitions.
6. **ECU live in R/N/P, and not-READY → READY**, to confirm the 0x100 byte 16 encoding and the 0x04/0x00 P values.
7. **A controlled long-mode test**: identical aReq steps sent with JU/JL = 0.5 vs 3.0 (and no flicker). This would settle whether the ESC/VCU applies the jerk fields.

## Scripts (this folder; run with `StarPilot-full/.venv/bin/python -I`)
lc.py (helpers) · overview.py / states.py (bytes per state) · timeline.py / trace.py / resp_trace.py (stock traces) ·
jerk.py, jerk2.py, jerk3.py (limiter model, JU/JL tables) · respfit.py (response model) · limtest.py, jerkresp.py (does the car use JU/JL) ·
transitions.py · tcs_states.py, tcsbits.py, byte7.py, acklat.py (car response) · standstill.py, stops.py · headway.py · acan.py, acan2.py (0x100/0x500) ·
scan_long.json, scan_acan.json (scanfast output).
