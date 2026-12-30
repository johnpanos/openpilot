# EV6 HDA II cluster/HUD CAN: what the driver sees, and what our long emulation drops

Data: 21 stock moving segments (routes O, K, M, P, Q, R; safety param 0x7891) and 13 long segments
(26--5..12, 35--45..49; 0x7895) extracted with `hud/extract_hud.py` into `hud/npz/` (rx buses 0-2, plus openpilot
`sendcan` stored as bus 10+x). Findings were then cross-checked over all 818 segments with the shared cache
(`cc.py`): 218 segments with stock 0x161/0x162 on bus 1, and 617 segments with emulated 0x161/0x162 (bus 129).
Times below are seconds from the segment's first road-encode index (`hud/timeline.py`). Bits are
little-endian, numbered like the DBC (`hyundai_canfd.dbc` CCNC_0x161/0x162 already holds most names).

Limits of the stock data. Stock SCC was engaged only on route M segs 3-8, at 40-63 km/h, with almost no lead
car. Stock LFA/HDA never drove the lane view, HDA was never available (no highway), and openpilot navigation was
never active (every `navInstruction` is empty). So lane lines, surround cars, the HDA icon and nav-driven fields
have **no stock reference in these logs**; see the experiments section.

## 1. Decoded fields

| bus | addr | field (DBC name) | bits | scale | meaning | evidence | conf |
|---|---|---|---|---|---|---|---|
| 1 | 0x161 | SETSPEED_SPEED | 200:8 | 1 | set speed in display units (mph); 255 = cruise main off | 07-6 t=5.7-12.4: steps 29→38 as vCruise goes 47→61 km/h; 07-5 40 = 64 km/h | high |
| 1 | 0x161 | SETSPEED | 208:4 | 1 | 0 off, 1 standby, 3 engaged | crosstab with carState.cruiseState over 24.7k frames | high |
| 1 | 0x161 | SETSPEED_HUD | 181:3 | 1 | 0 off, 1 standby, 2 engaged, 3 engaged + gas override; during override it blinks 3↔0 at 1 Hz | 07-3 t=57.9-59.7 and 07-4 t=0-4.6: 3/0 alternation every 0.5 s with gasPressed=1; 639 of 648 "3" frames have gas pressed | high |
| 1 | 0x161 | TARGET | 66:3 | 1 | 1 = engaged gap marker drawn; blinks 1/0 with SETSPEED_HUD during override | same events | high |
| 1 | 0x161 | TARGET_DISTANCE | 69:11 | 0.1 m | desired following distance, copied from 0x1a0 bits 192:11; about 5 m + 1.12 s·v at the default gap; 204.6 = n/a | 07-4: 18.4 m at 43 km/h, 24.3 m at 62.5 km/h, identical to 0x1a0 192:11 at every sample, with no lead present | high |
| 1 | 0x161 | DISTANCE_CAR / DISTANCE_SPACING | 189:3 / 192:4 | 1 | own-car / spacing graphic: CAR 0 off, 1 standby, 2 engaged; SPACING 1 while TARGET is shown | crosstabs | high |
| 1 | 0x161 | DISTANCE | 196:4 | 1 | gap bars: 2 engaged, 4 standby in our data (gap button never pressed on a stock drive) | 07-5 t=41.2 disengage: 2→4 | low |
| 1 | 0x161 | DISTANCE_LEAD | 184:5 | 1 | 1 = lead car in the gap graphic (cruise main on) | only 6 frames, 07-5 t=51-52, same frames as 0x162 LEAD=1 | med |
| 1 | 0x161 | LFA_ICON (and 0x1e0 bit 47) | 224:4 | 1 | 1 = LFA standby (white) | 07-8: LFA button at t=13.3 → 1 from 14 to 21, second press at 20.6 → 0 | med |
| 1 | 0x161 | ALERTS_3 | 139:5 | 1 | 8 for 2-4 s right after SCC engages (popup) | 07-3 t=58, 07-4 t=0-2, 07-6 t=6-10, 07-7 t=8-12, each right after engagement | low-med |
| 1 | 0x161 | ALERTS_5 | 152:5 | 1 | 4 for about 4 s after SET/+ while SCC did not engage | 07-8 t=6-10 after accelCruise at 5.4 with en=0 | low |
| 1 | 0x161 | FCA_ICON, LKA_ICON, DAW_ICON | 24:3, 30:3, 240:3 | 1 | 1 only during system-fault episodes (with FAULT_* = 1) | all 818 segs: FCA_ICON=1 ⇔ FAULT_FCA=1 (3713/3713 frames); routes K, S, T, U | med |
| 1 | 0x162 | SPEEDLIMIT | 32:8 | 1 | speed-limit sign shown (mph); 0 none, 255 unavailable. A relay of camera 0x1fa ISLW_SpdCluMainDis (same value in about 97 % of time-aligned frames; it changes within about 50 ms of 0x1fa) | 07-5 t=40.4: 0x1fa 40→25 and 0x162 40→25 within 10 ms; 07-3 t=49.9 → 35; 07-4 t=18.7 35→40 | high |
| 1 | 0x162 | SPEEDLIMIT_FLASH | 28:4 | 1 | 2 normal, 4 overspeed (0x1fa ISLA_SpdWrn=1), 1 ISLA unavailable | 07-5 t=40.4-43: limit drops to 25 at 39 mph → 4; 07-6 t=3-10 | high |
| 1 | 0x162 | SIGNS | 40:8 | 1 | extra sign = 0x1fa ISLA_AddtnlSign; **8 = STOP sign**; 16, 2, 19 also seen | 24-3 t=13-18 (frame t=14 shows a STOP sign), 24-2 t=3-46 (STOP signs at t=6 and 39), 28-0 t=19-24 (STOP painted on the road at t=21). 16 at 07-5 t=35-40 after a yellow warning diamond (night, unreadable) | high (8), low (others) |
| 1 | 0x162 | LEAD_DISTANCE | 69:11 | 0.1 m | range to the lead vehicle, identical to 0x1a0 ACC_ObjDist; sent even with SCC off; 204.6 = none | 24-2: t=6 11.8 m (white car about 12 m ahead), t=39 3.6 m (CR-V right ahead), t=16 204.6 (no car in lane) | high |
| 1 | 0x162 | LEAD | 64:5 | 1 | 1 = lead icon shown (cruise main on, standby); values while engaged with a lead were not observed | 6 frames, 07-5 t=51-52 | med |
| 1 | 0x162 | FAULT_FCA/LSS/SLA/DAW/HBA/LCA/DAS/ESS | 216-249, 3 bits each | 1 | cluster "system check" warnings; LEAD_LATERAL=65 and SPEEDLIMIT=255/FLASH=1 at the same time | route K segs 8-11: toggle together with 0x12a LKA_SysWrn=15, 0x160 bit 102, 0x1e0 bits 24/26, 0x1ea, 0x345 bits 30/35 | med |
| 1 | 0x1fa | ISLW_SpdCluMainDis | 33:8 | 1 | camera traffic-sign speed limit (source of 0x162 SPEEDLIMIT) | above; present in long routes (30/35/45/25/40 mph) | high |
| 1 | 0x1fa | ISLA_SpdWrn / ISLA_AddtnlSign | 124:2 / 149:5 | 1 | overspeed flag / extra sign (8 = STOP) | above | high |
| 1 | 0x12a | LKA_SysIndReq | 38:3 | 1 | steering-wheel lamp: 1 standby, 2 active, 4 fault | crosstab with en; route K faults → 4 | high |
| 1 | 0x12a | LKA_RcgSta | 27:3 | 1 | 3 = lanes recognised, only while stock SCC/LFA is active | 07-4 t=4-60, 07-6 t=14-39 | med |
| 1 | 0x1e5 | bits 30:2, 32:3, 80:1 | | 1 | reverse/rear state: 2, 2, 1 while in reverse gear | gear crosstab: bits 30:2 = 2 in 1295 of 1500 reverse frames and in 30 of about 23k other frames | high (state), low (meaning) |
| 1 | 0x1e5 | bit 88 | | 1 | mostly 1 while stopped | scan + per-seg | med |
| 1 | 0x2d2 | longitude | 23:41 signed | 360/2^41 deg | head-unit GPS longitude | matches gpsLocationExternal to about 1e-4 deg (07-4) | high |
| 1 | 0x371 | UTC date/time | bytes 0-1 year, then month, day, hour, minute, second | 1 | head-unit clock | `(date bytes) 33` = 2026-12-09 (time) | high |

Decoder: `hud/hud_decode.py` (`decode(addr, payload)`), all the fields above.

## 2. Stock vs our emulation (the 14 replaced frames)

Across all 617 long segments, the emulated **0x162 never changes** (template `…2227 00 00 00 00 c0ff 00…`),
and the emulated 0x161 only varies the set-speed group, HDA_ICON and LFA_ICON. Per feature:

| feature on cluster/HUD | stock source | our emulation | fix |
|---|---|---|---|
| Speed-limit sign (ISLA) | 0x162 SPEEDLIMIT/FLASH/SIGNS = relay of 0x1fa | always 0: **no speed-limit sign while long is active** | copy 0x1fa ISLW_SpdCluMainDis → SPEEDLIMIT, ISLA_SpdWrn → FLASH (4 vs 2), ISLA_AddtnlSign → SIGNS. 0x1fa is still on bus 1 in long routes. |
| Lead-car range in the ADAS view | 0x162 LEAD_DISTANCE (+ LEAD) | 204.6 / 0 forever | LEAD_DISTANCE = radar lead dRel (0.1 m), LEAD=1 when a lead is present (value while engaged with a lead not yet observed: try 1, then 2) |
| Lead car in the gap graphic | 0x161 DISTANCE_LEAD | 0 forever | set to 1 with a lead (create_ccnc already has a 0/1/2 rule but the EV6 path doesn't use it) |
| Target-gap marker | TARGET=1, TARGET_DISTANCE = desired gap (m), DISTANCE_SPACING=1 | TARGET=3, TARGET_DISTANCE=204.6, DISTANCE_SPACING=3 | send TARGET=1, SPACING=1 and the desired distance (for example 5 m + T_follow·v, or the planner's desired distance) |
| Gas-override blink | SETSPEED_HUD 3↔0 and TARGET 1↔0 at 1 Hz | not reproduced | toggle with gasPressed at 1 Hz |
| **FCA_ICON** | 0 normally, 1 only during FCA faults | **1 in every emulated frame** | send 0. Likely an amber FCA warning lamp the template carries over (medium confidence; check the cluster) |
| LFA lane-recognition | 0x12a LKA_RcgSta=3 when lanes recognised | 0 | derive from 0x1b5 FR_CMR_03 lane quality or the model's lane probabilities |
| Post-engage popup | ALERTS_3=8 for 2-4 s | 0 | optional |
| Reverse state | 0x1e5 bits 30/32/80 | static (0) | mirror gear R; may affect the rear cross-traffic display |
| Lane lines / surround cars / BCW arrows / HDA / NAV / SLA icons in the 0x161/0x162 lane view | **never set by stock in these logs** (no stock LFA lane view, no highway) | emulation sends HDA_ICON 1/2 and LFA_ICON 2, nothing else | needs a stock reference drive (section 4) |
| Blind spot mirror lamps | 0x1ba OSMrrLamp_Lt/RtIndSta 0/1/2, BCW_*IndSta | already relayed (0/1/2 seen in long) | none needed |
| Everything else in 0xcb, 0x160, 0x1da, 0x1ea, 0x200, 0x345, 0x38c | static in stock except during route-06 faults (0x160 bit 102, 0x1ea bits 26/28/32/34, 0x345 bits 30/35) | static | none for the HUD |

## 3. Navigation and head-unit frames

- **No turn-by-turn frame was found.** Checks: (a) every 8/16-bit field (LE and BE) of every address on buses
  0-2 in 73 segments was tested for a countdown proportional to distance driven. Only radar tracks, counters and
  GPS lon/lat drift matched. (b) Presence check: no bus-1 address appears only during part of a drive except
  UDS traffic and the sporadic 0x4b8-0x4bf (mux with ffff, values about 0x07c6-0x07d0), 0x465 (one burst,
  24-3 t=36-49), 0x123 and 0x4d5. (c) An ASCII scan found no road names. Caveat: we have no ground truth that
  the car's own navigation was ever guiding. openpilot nav was off on every route.
- Working hypothesis: on the 2025 ccNC platform the cluster and the infotainment form one integrated
  controller, so turn arrows and distances are rendered internally and never reach ECAN. The HUD may also be
  fed over a video link. If so, nav turns for openpilot would have to come from the phone or openpilot nav,
  not from CAN.
- Head-unit frames identified: **0x2d2** GPS longitude (41-bit signed @23, 360/2^41 deg, 10 Hz), **0x332**
  same layout at 5 Hz (less fresh), **0x371** UTC date/time (1 Hz), **0x2d3** carries a speed-like field
  (r=0.9998 with GPS speed; layout unresolved). Latitude was not located (try 0x2d1/0x2d4/0x333/0x334).
- Map data for ADAS exists: 0x1fa ISLW_SpdNaviMainDis (the camera's nav-fused limit) and FR_CMR_01
  `FR_CMR_ReqADASMapMsgVal`. ADASIS-like candidates (slow, many distinct values, not yet decoded): 0x3f0,
  0x3f5 (fields at 80:8, 200:7, 232:5), 0x31a, 0x352/0x353/0x354 (look like float32 pairs), 0x55, 0x4fa
  (ASCII mux in bytes 28-31, probably a VIN or version string), 0x2dc (12 mux pages, constant within a drive,
  so probably static data).
- Blind spot / BCW: 0x1ba (ADAS_CMD_50_50ms) BCW_*IndSta and OSMrrLamp_*IndSta give the mirror lamps (2 =
  flashing warning with the blinker), already relayed by the emulation. The 0x161 BCA_/LCA_ icons and arrows
  were 0 in every stock frame, so they belong to the lane view (section 4).

## 4. Suggested next experiments

1. **Stock lane-view drive** (most valuable): a stock route (0x7891, openpilot lateral off) on a highway with
   stock SCC + LFA + HDA engaged and navigation guiding, including lane changes with the blinker, a car in the
   blind spot, a lead car while engaged, and gap-button presses. That gives LANELINE_*, LANE_*,
   LEAD_LATERAL/LEFT/RIGHT, LCA/BCA icons, HDA_ICON/NAV_ICON/SLA_ICON, DISTANCE and LEAD while engaged.
   Film the cluster/HUD with a phone, synced by a horn tap or a blinker.
2. Bench test in long mode: forward 0x1fa → 0x162 SPEEDLIMIT/FLASH/SIGNS, and set FCA_ICON=0; confirm on the
   cluster that the sign appears and any FCA lamp goes away.
3. Add LEAD/LEAD_DISTANCE/DISTANCE_LEAD and TARGET=1 + TARGET_DISTANCE in long and watch the gap graphic.
4. Nav: drive with head-unit guidance active and run `countdown.py` / `canq.py coincide` against manual
   turn timestamps. If still nothing, the guidance is not on ECAN.

## Files

- `hud/HUD_FINDINGS.md` (this report), `hud/hud_decode.py` (decoder for the confirmed fields)
- Scripts: `extract_hud.py`, `lib.py`, `bitvar.py`, `timeline.py`, `fieldsum.py`, `leadcmp.py`, `countdown.py`,
  `classify_qlogs.py` (results in `qlog_classify.json`, `countdown_results.json`, `addr_inventory.json`), `frame.py`
- Frames: `frames/24-2_t006.0_lead.jpg` (LEAD_DISTANCE 11.8 m), `frames/24-2_t039.0_lead.jpg` (3.6 m),
  `frames/24-2_t016.0_lead.jpg` (204.6 = none), `frames/24-3_t014.0_signs8.jpg` (STOP sign, SIGNS=8),
  `frames/28-0_t021.0_signs8.jpg` (STOP painted on the road), `frames/07-5_t033.2_sign_crop.jpg` (warning sign before SIGNS=16)
