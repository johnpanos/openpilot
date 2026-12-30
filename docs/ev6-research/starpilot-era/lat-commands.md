# EV6 HDA II steering commands: stock ADAS ECU vs our emulation, and how the MDPS responds

Data: all 818 segments in the cc.py cache, resampled at 100 Hz (`latc.build`). "Stock" means frames on bus 1 from the
real ADAS ECU. "Ours" means frames openpilot sent (bus 129) in long mode (0x7895).
Confidence tags: **H** high, **M** medium, **L** low.

## 0. How much stock data there is (read this first)

- No stock-mode segment (129 segments, 0x7891) contains a bus-129 0xCB, so every stock 0xCB came from the real ECU.
  openpilot never sent lateral in stock mode. **H**
- Stock ECU steering (`ADAS_ActvACILvl2Sta == 2`) happens on **one route only**, `drive M`, segments 4-7.
  It covers **3 engagements and 12,377 frames (124 s)**:
  | segment/time | duration | how it ended |
  |---|---|---|
  | 4/4.45 s to 5/41.08 s | 97 s | brake (cruise cancelled) |
  | 6/14.10 s to 6/39.28 s | 25 s | brake |
  | 7/46.68 s to 7/48.72 s | 2 s | brake |
- Conditions covered: speed 10.9-17.5 m/s, |steering angle| ≤ 7 deg (straight or near-straight), driver torque up to
  ±514, three driver lane changes with the blinker on.
  **Not covered: low speed, sharp turns, gas pressed during active steering, or the ECU's own lane changes.**
  Every stock-vs-ours comparison below is therefore limited to 11-17 m/s on near-straight roads.
- Ours: 205 segments with steering active, 888k frames, 143 activations. In 2-10 m/s turns with |cmd| > 20 deg there are 15.6k frames.

## 1. Field map

### 0xCB LFA_ALT (ADAS_CMD, 100 Hz, bus 1)
Only bits 28-29, 32-45 and 48-55 are ever non-zero, in both stock and ours. ADAS_ActvACISta @24, FCA_ESA_* and every
other bit are always 0. Our bit layout matches stock. **H**

| field | meaning | stock values | ours | evidence / conf |
|---|---|---|---|---|
| ADAS_ActvACILvl2Sta @28:4 | 0 = system fault or not ready, 1 = standby, 2 = steering request | 1 standby, 2 active. 0 only while 0x12A shows the fault state (SysInd 4, SysWrn 15; route `drive K`), and then the angle is 0 | 1/2 only (panda allows only 1/2) | H |
| ADAS_StrAnglReqVal @32:14 s 0.1 | requested angle, same sign and frame as carState angle | **standby:** repeats the measured angle about 80 ms late and **clamps it to ±119.9 deg** (97.7% of frames with \|meas\| > 125 read exactly ±119.9). **Active:** largest step 0.7 deg/frame, 100 ms-window rate p99 8 deg/s, max 24 deg/s (highway) | standby: the measured angle, up to ±360 (no 119.9 clamp). Active: up to 2.2 deg/frame (220 deg/s) at low speed, max 175 deg | H |
| ADAS_ACIAnglTqRedcGainVal @48:8 ×0.004 | torque-reduction gain: how much authority the angle controller gets (see §2) | 0 in standby. On activation it ramps **+0.004 per ECU cycle** (frame jitter gives 0/+0.008 pairs) to **0.848** in 2.13 s. It drops with \|driver torque\|, mostly −0.016/frame. **At deactivation the ECU sets lvl = 1 first, then ramps the gain down −0.1/frame to 0 over 5-9 frames** | the same ramp (+0.004, cap 0.848), down −0.014/frame, and 0 on the same frame as lvl 1 (panda rejects gain ≠ 0 with lvl 1) | H |

### 0x12A LFA (status only, 100 Hz)
Stock states (from a cross-tab of every stock frame):

| state | Lvl2Sta | LKA_SysIndReq @38 | LKA_RcgSta @27 | OnOffEquip2 @72 | SysWrn @60 | bit 78 | ELK_SysFlrSta @85 / ELK_SymbDisp @90 / Info_PedtrnDst @84 |
|---|---|---|---|---|---|---|---|
| standby (LFA on, not engaged) | 1 | 1 | 0 | 0 | 0 | 0 | 0 / 1 / 0 |
| **engaged and steering** | 2 | 2 | **3** | 0 | 0 | 0 | 0 / 1 / 0 |
| **engaged but gas held (not steering)** | 1 | **2** | 0 | 0 | 0 | 0 | 0 / 1 / 0 |
| LFA switched off (25 segments) | 1 | 0 | 0 | 1 | 0 | **1** | 0 / 1 / 0 (sometimes 3 / 2 / 6) |
| system fault / unavailable (6 segments of one route) | 0 | 4 | 0 | 3 | 15 | 0 | 3 / 2 / 6 |

- LKA_RcgSta = 3 switches **on the same frame** as Lvl2Sta = 2, in all 6 transitions. It is an "ACI active" echo, not lane
  recognition. We always send 0. **H** on the correlation, **L** on whether any ECU uses it (the MDPS activates without it).
- While the driver held the gas, stock showed SysInd = 2 (green LFA) with Lvl2Sta = 1. Ours drops SysInd to 1 during gas. This is cosmetic. **H**
- Bit 78 = 1 together with OnOff2 = 1 and SysInd = 0 means LFA was switched off by the user. **M**
- LKA_HndsoffSnd, LKA_StrSnd, LKA_SysWrn, ActToiSta, StrTqReqVal (−1024 = 0) and Damping_Gain stayed at 0 throughout all 124 s of stock steering. **H** (no hands-off events in the data)

### 0x1BA ADAS_CMD_50_50ms and 0x1E5 (blind-spot and corner sensors; not part of steering)
- 0x1BA BCA_Sta: 1 in D (also at standstill), 0 in P/R. Ours matches. BCW_IndSta = 1 and BCA_OnOffEquip2Sta = 2 always,
  in both stock and ours. **H**
- The DBC overlaps BCW_LtIndSta @31:2 and BCW_RtIndSta @32:2 on bit 32, so "Lt = 2 & Rt = 1" is really just bit 32.
  Stock set bit 32 for 17 frames in total, even though carState reported a blind-spot object for 709 frames.
  **Stock does not use 0x1BA as the blind-spot indicator.** Ours sets bit 32 in 34.9k frames across 200 segments, mostly
  with no blind-spot object. Worth checking against the current code, which may have changed since those drives. **M**
- 0x1E5 in reverse: stock sets bit 80 and bits 31:2 = 1 / 32:2 = 2. Ours left them at 0 in the logged versions (the current
  code adds `_create_ccnc_reverse_status`). Bit 88 is 1 in P/N/R and in about 17% of D time; its meaning is unknown and ours is always 0. **L**

## 2. How the MDPS responds (0xEA, bus 1)

| property | finding | conf |
|---|---|---|
| state | `MDPS_ADASAciActvSta_Lv2` is 1 or 2 only. It follows Lvl2Sta, **not the gain**: lvl 1→2 gives act 2 after 2-4 frames (mode 3) and 2→1 gives act 1 after 2-5 frames. This holds for both stock and ours, and all 143 of our activations were accepted. Stock's trailing gain after lvl 1 does not keep the MDPS active | H |
| other 0xEA status bits | identical between stock and ours in the active and standby states. Only bits 144/145 (the Lv2 state) differ | H |
| faults (`AciFltSig_Lv2`) | **4** = in Park (both stock and ours, harmless). **2** = 0xCB missing: set 0.52 s after the last 0xCB, cleared 24 ms after 0xCB returns (seen once, in park). **No fault and no `LkaFailSta` in 888k active frames, and `steerFaultTemporary` never set while active.** The MDPS never pushed back on our commands, including 175 deg commands and 220 deg/s steps | H |
| output torque model | fitted on our active frames (R² 0.73): `OutTq ≈ k·g·(cmd−meas) + 0.029·(1−g)·driverTq − 0.006·g·driverTq`. At low gain the MDPS falls back to ordinary power assist | M |
| stiffness k | **1.85-1.93 per deg below 10 m/s and 3.5-3.9 per deg above 10 m/s.** The MDPS is about half as stiff at low speed, so the same gain needs about twice the angle error for the same torque | M |
| latency | lvl to act takes about 30 ms. Angle tracking (gain ≥ 0.8, \|tq\| < 60) best-fit delay is 140 ms (0-2 m/s), 160 ms (2-5), 120 ms (5-10) and 180 ms (10-20). Residual error after the delay is 0.65-0.83 deg RMS. Stock gives the same tracking within noise (0.6-1.0 deg RMS) but its delay can't be resolved at those small amplitudes | M |
| tracking vs gain (ours, 2-10 m/s, \|cmd\| > 20) | median \|err\|: g ≥ 0.8: 1.1 deg; 0.7-0.8: 1.4; 0.6-0.7: 2.8; 0.5-0.6: 4.6; 0.3-0.5: 13.7; < 0.3: 26.6 | H |
| saturation and rate | output torque while active reaches 25-27 (p99.9 18-20 at low speed) against 61 in manual driving. The fastest wheel motion with gain ≥ 0.8 and quiet hands was 56 deg/s. A hard cap and slew limit **could not be measured**: large errors never occur with quiet hands and high gain | L |

## 3. Stock gain and angle vs ours in matched situations

**Gain law at 11-17 m/s.** Running our `angle_torque_reduction_gain` on the stock torque and speed traces reproduces the
stock gain with **MAE 0.011**. The residual is about 0 for torque that helps and for torque that opposes, so stock uses
|torque| (it is symmetric). Stock steady targets are 0.848 below about 100, about 0.6 on the 150-250 shelf, 0.54 at
300-400 and 0.47 at 400-600. **Our curve is the stock curve in this range.** **H**
Below 11 m/s our curve is an extrapolation (bp1 75, bp2 125, shelf 0.45 at 2 m/s) **with no stock evidence**. **H** on the lack of evidence.

**Gas.** In all 3 stock activations the driver engaged cruise while pressing the gas. The ECU showed the green LFA
(SysInd 2) but held Lvl2Sta = 1 (no steering) for 4.4, 8.4 and 38 s. Steering started **30 ms after each gas
release**. So **stock does not start steering while the gas is pressed** (**H**, 3 of 3). Whether stock *cuts* active
steering when the gas is pressed mid-engagement was **never observed**: gas was 0 in all 12,377 active frames. Ours drops to
lvl 1 / gain 0 on every gas press, and the gain then re-ramps for 2.1 s.

**Brake.** Stock ends steering on brake: lvl 2→1 on the brake frame, the cruise cancels 1-3 frames later, and the gain decays −0.1/frame. **H**

**Driver torque and lane changes.** Stock stays at lvl 2 through the blinker and through driver-forced lane changes, with
torque up to 514 and gain down to 0.40-0.44. Stock **lets its target follow the driver**: with |tq| > 150 its command
moves about 40% of the way to the measured angle in 0.5 s (slope 0.40) and |cmd−meas| stays ≤ 2.8 deg (p90). Ours at
11-17 m/s: slope 0.17, p90 error 3.5-5.4 deg. **Ours at 2-10 m/s: slope 0.02 (it never yields)**, with error 16-28 deg
(median) at 150-400 torque. **M**: stock's yielding may partly be its lane planner reacting rather than an explicit rule.

**Where ours loses at low speed** (openpilot requesting lateral, 2-10 m/s, |meas| > 20 deg, 17.9k frames):
- off because the gas is pressed: **30%**
- active, gain < 0.5: **40%**
- active, gain 0.5-0.7: 10%
- active, gain ≥ 0.7: 18%
- off for other reasons: 2%

Also:
- For |cmd| ≥ 60 deg, gain ≥ 0.7 almost never happens (1%; 0% above 80 deg). The largest measured angle ever reached with gain ≥ 0.7 is 58 deg. Every sharp turn runs on driver torque. **H**
- Only **35% of low-speed activations (91, 68 of them after gas release) reach gain 0.8 within 6 s.** 47% of the low-gain
  turning frames come from activations that never got there. The driver is already steering (|tq| about 70-140 in the
  first second), so the ramp stalls on the shelf. **H**
- Reactivation into a turn can jump the command at up to 220 deg/s (p90 of the first 0.5 s) while the gain is still near 0.
  Example: route J seg 51 at 11.7 s, the command goes from +1 to −69 deg in 0.25 s at 2.7 m/s, then the driver holds
  +200..340 against it. **M** (based on examples)
- Some of the torque is a real disagreement (route J seg 17 at 48-54 s: the model wants +50 deg, the driver holds −30 deg at −400). No gain change fixes that. **H**

## 4. Recommended changes (in order of expected effect)

1. **Keep steering through gas presses once lateral is active** (lvl 2, gain continuous; do not reset to 0). This is
   worth about 30% of low-speed turning time, and earlier error attribution put it at 58% of the error.
   - Needs: `lateral_request_allowed` (ordinary path refuses `gasPressed`) and panda `hyundai_canfd.h`'s
     `ccnc_ev_long` `steer_req` check (`!gas_pressed`).
   - Risk: this goes beyond observed stock behaviour (stock is only shown to *defer activation* on gas). Upstream
     openpilot does keep lateral on gas. The MDPS cannot tell and will not fault.
   - Lower-risk variant: keep the gas cut, but when steering resumes start from the last gain, not 0, capped at the
     current torque target. This is not stock-like either: stock always starts at 0.004.
2. **Low-speed gain curve: stop lowering the torque thresholds below 11 m/s.** Hold the stock-measured 11 m/s values
   (bp1 125, bp2 150, shelf 0.6, bp3 275) down to 2 m/s and keep the floor as it is.
   - Counterfactual on the recorded torque: low-speed-turn frames with g < 0.5 fall from 67% to 39%, and mean gain rises from 0.42 to 0.55.
   - The real effect should be larger, because less authority loss means less driver torque. The MDPS is half as stiff
     below 10 m/s, so it needs the gain more there, not less.
   - Risk: the driver needs about 50 more torque units to reduce authority at low speed. Stock's low-speed curve is unknown. **M/L**
3. **Faster activation ramp at low speed**, e.g. +0.01/frame (0.85 in 0.85 s).
   - Together with item 2: gain ≥ 0.7 share goes from 22% to 35% and g < 0.5 from 67% to 28%.
   - Risk: not stock (stock uses 0.004 at highway speed), and the MDPS reaction to fast gain steps has not been measured. Pair it with item 4. **L/M**
4. **Shape the command at (re)activation.** Start from the measured angle (already done) and limit the command rate to
   about 90-120 deg/s while g < 0.6, instead of 220 deg/s.
   - Stock never exceeded 24 deg/s (100 ms window), but only on the highway.
   - Goal: stop the yank that makes drivers grab the wheel, which then keeps the gain low. **L**
5. **Yield the target toward the measured angle under sustained opposing torque**, like stock: when |tq| > about 150
   and the torque opposes (cmd − meas), move the command toward the measured angle at about 0.8/s. Re-assert at the
   normal rate limit when the torque drops.
   - This cuts the 20-80 deg stored errors and the fights where the driver disagrees. It does not add authority.
   - Risk: it could mask a genuine model request. Do not yield when the torque helps. **L/M**
6. Cosmetic and parity items, cheap and low risk:
   - Clamp the standby echo to ±119.9 deg.
   - Send `LKA_RcgSta = 3` while active.
   - Keep `LKA_SysIndReq = 2` during a gas override (stock does).
   - The gain tail after lvl 1 is not needed: the MDPS ignores it, and panda forbids it.
7. Leave as is: the up rate (0.004), the 0.848 ceiling, and the ≥ 11 m/s curve (all match stock). The down rate (−0.014
   vs stock −0.016) can optionally go to −0.016.

## 5. Stock data needed to close the gaps

Record in stock mode (0x7891, LFA on, HDA2 engaged, plain rlogs):
1. **Low-speed curves:** at least 20 intersection and roundabout turns at 2-10 m/s with LFA actively steering and hands
   light. This gives the stock gain curve below 11 m/s, the command rate and angle limits in sharp turns, and the largest
   active |cmd| (does it also cap at 119.9?).
2. **Gas mid-engagement:** while LFA is actively steering (lvl 2), press the gas for 2-3 s, once at about 15 m/s and once
   in a slow curve. Does lvl drop to 1? Does the gain ramp restart?
3. **Re-activation inside a curve:** brake or gas then release mid-turn. What is the stock start-up angle and gain profile?
4. **Light hands vs firm hold** in a constant curve, to separate passive-hand torque from override in the gain law.
5. **Hands-off timeout** (LKA_HndsoffSnd, SysWrn) and, if equipped, an HDA2 automatic lane change with no driver torque.
6. Re-decode the hands-on sensor: `HOD_Dir_Status @18:3` read 0 ("hands off") in 75% of manual low-speed driving with
   a median |tq| of 173, so it is **not** a usable hands-on signal as decoded. **H**

## Scripts (this folder)
- `latc.py`: field decode plus `build(segs, src)` for the 100 Hz table, and `load_ours()`.
- `build_ours.py`: builds the table for all long segments into `ours/`. `stock_tl.npz` / `stock_all.npz` are the stock tables.
- `gainsim.py`: our gain law plus a simulator.
- Analysis scripts: `x12a.py` (0x12A states), `bsm.py` / `bsm2.py` (0x1BA / 0x1E5), `stockov.py` / `oursov.py`
  (yielding under torque), `signed.py` (torque-sign symmetry), `fit.py` / `epsmodel.py` (MDPS model), `slew.py` /
  `big.py` (rate and large angles), `since.py` / `react.py` / `onset.py` / `phase.py` / `passive.py` (low-speed
  attribution), `cf.py` (gain counterfactuals), `episode.py N` (episode timelines).
