# What limits the EV6's steering in tight turns

Written Dec 30, 2026, for a 2025 Kia EV6 with HDA II and a comma four. Research only: nothing on the car or in any repository was changed.

> **Update, later on Dec 30, from the recordings.** In 83 tight turns below 25 mph, low steering strength came first in 38 and the 175 degree or side-force cap in only 1. About 90% of the low-strength time looked like a hand on the wheel. So strength ranks above the 175 degree stop in section 1, and my line that the fade is a small part was wrong for real tight turns. The step check held up: the steering let go 3 times at 11 to 12 mph, each after 280 to 350 deg/s. The change is in the `cap-and-ramp` folder. Section 7's delay estimate was 15 ms; the finished code measures 10 to 20 ms in simulation.

How to read it: **[M]** measured, **[D]** from a document, a parts list or source code, **[R]** reported by developers of other openpilot forks without published data, **[I]** worked out here from the other three. "The controller" is the computer on the steering motor (Kia calls the unit MDPS).

## 1. The answer

1. **Below about 14 mph the 175 degree stop holds the car back.** Two forks report that the controller faults if message 0xCB asks for more than about 175 degrees [R]. It is not a comfort setting. 175 degrees is about a 14 m radius; the car can turn at 5.8 m with the wheel at its stop [D, I]. Many street corners need more than 175 degrees.
2. **The roughness most likely comes from how the command changes, not how often it is sent.** The model gives a new angle 20 times a second. The build sends 100 messages a second, but five in a row hold the same target, so the angle goes out as steps [D]. Two forks report that the controller checks each message and objects to a change over 2.33 degrees [R]. This build allows 5 degrees [D]. That this causes the roughness you feel is an inference until a recording shows it.
3. **Data rate is not the limit.** 0xCB is a 10 ms message by design, and we send it every 10 ms [D]. The controller reports back every 10 ms [M, on an EV9]. Tesla's controller takes its angle at 50 a second, half our rate [D].
4. **The controller follows softly.** The wheel reaches 90 to 95% of the commanded angle, 0.10 to 0.25 s late [M, on this car, Dec 28].
5. **Above about 15 mph the 3.0 m/s² sideways limit binds instead of 175 degrees** [D, I]. That is a safety limit and should stay.
6. **Motor strength is very unlikely to be the limit.** A rolling tight turn needs roughly 40% or less of the force that the same motor makes to park [I]. The motor's rating was not found.

### Confidence

| Claim | Confidence | Why |
|---|---|---|
| Send rate is not the limit | High | Message definition, our code and a capture agree |
| 175 degrees is the controller's own limit on 0xCB | Medium to high | Two forks, no Kia document |
| The controller checks for 2.33 degrees per message | Medium | Two forks; neither says how it was found |
| Steps over that size cause the roughness | Medium to low | Fits the physics; not yet seen in a recording |
| Motor strength is not the limit | Medium to high | Sums below; no rating found |

## 2. From first principles: what a tight turn needs

Inputs: wheelbase 2.900 m [D], steering ratio 14.26 [D, openpilot], 2.67 turns lock to lock [D], 2,000 to 2,105 kg [D], rack travel 60 mm per turn (base EV6) [D].

**Angle.** Road wheel angle ≈ steering angle / 14.26, and radius ≈ 2.9 / tan(road wheel angle).
- 175 degrees: 12.3 degrees at the road wheels, about 13.5 m radius.
- Full lock, 480 degrees: Kia's figure is 5.8 m radius (11.6 m circle).

**Wheel speed.** For a smooth turn-in, peak speed is about 1.57 times the average.

| Move | Peak wheel speed |
|---|---|
| 120 degrees in 1.2 s | 157 deg/s |
| 175 degrees in 2.0 s | 137 deg/s |
| 175 degrees in 1.5 s | 183 deg/s |

A 2.33 degree step every 10 ms is 233 deg/s. So the controller's reported check is fast enough for a tight turn **if the command is spread evenly**. If the same motion arrives 20 times a second, 157 deg/s is a 7.9 degree jump each time.

**Force** [I: half the weight on the front, 55 mm total trail, 140 mm steering arm].

| Case | Rack force | Same, at the steering column |
|---|---|---|
| Rolling, 1 m/s² sideways | 0.44 kN | 4 Nm |
| Rolling, 2 m/s² | 0.89 kN | 8 Nm |
| Rolling, 3 m/s² | 1.33 kN | 13 Nm |
| Parking on dry ground | about 3.5 kN | about 34 Nm |

At 3 m/s² and 180 deg/s the mechanical power is about 40 W. Motors of this class are 400 to 800 W [D, Bosch]. These are estimates and could be off by a third or more; the margin is larger than that.

**Shake.** The steering wheel is a weight on a spring, the torsion bar in the torque sensor. With values from a Chalmers thesis (0.048 kg·m², 145 Nm/rad) it rings at about 8.7 Hz [I]. This car shows a 5 to 7 Hz shake of about ±300 sensor counts, or 1.5 Nm [M]. That is the same range, not proof. The driver-torque fade in our code starts at 75 to 125 counts (0.375 to 0.625 Nm). With hands off, accelerating the wheel at 450 to 580 deg/s² alone can produce that [I]. So steps in the command can look like your hands and lower our own strength.

## 3. The hardware

| Item | Finding | Kind |
|---|---|---|
| Type | Rack-mounted motor: "Rack Mounted MDPS3" | [D] Kia MY22 sheet |
| Drive | Belt, probably. The type field reads 2 (belt) on an EV9 and an Ioniq 5 PE. The EV6's own value has not been read | [M] on other cars |
| Part number | 57700-XG000 for 2025 to 2026 EV6; GT 57700-CV600; earlier 57700-CV000 | [D] Kia parts catalog |
| Motor | Brushless AC on the rack; parts code "MDPS-BLAC-RACK" | [D], wording inferred |
| Rack ratio | 60 mm per turn; the GT varies from 62 to 68 mm | [D] Hyundai Motor Group |
| Sensors | Column torque and angle, plus an angle worked out from motor position | [D] message fields |
| Supplier | Not found | |
| Motor torque, rack force, current, top speed | **Not found** | |

Class reference, not this car: Bosch lists 2 to 8 Nm motors, 400 to 800 W, 60 to 110 A.

**Where I looked for the ratings:** Kia's spec sheet, Kia and Hyundai parts catalogs, NHTSA bulletins and recall 24E-046, two Hyundai Ioniq 5 steering bulletins, HL Mando, Nexteer, and web searches for Mobis. Kia's own service manual (KGIS) needs a paid sign-in. It would add wiring, sensor specs, fault-code limits and perhaps the motor's current. A rack force rating is rarely in a service manual.

## 4. The messages

All are CAN FD on the car's E-CAN unless noted. That is bus 1 in this setup. "10|2" means start bit 10, 2 bits long, little-endian. Names are from the public opendbc files.

**Shared frame:** bytes 0 and 1 are a checksum, byte 2 is a counter from 0 to 255 that goes up by one each message.

**Checksum:** CRC-16, polynomial 0x1021, starting at 0. Run it over byte 2 to the end, then the low byte and the high byte of the address. XOR the result with 0x5F29 (8 bytes), 0x041D (16), 0x819D (24) or 0x9F5B (32). Store it low byte first. I ran this against a public EV9 capture and every message checked matched [M].

### 4.1 Commands to the controller

**0xCB (203), LFA_ALT, "ADAS_CMD_35_10ms". 24 bytes, every 10 ms. This is the one that steers.**

| Field | Bits | Scale | Meaning | We send |
|---|---|---|---|---|
| ADAS_ActvACISta | 24\|4 | | Level 1 / HDP state: 0 init, 1 inactive, 2 and 3 active | 0 always |
| ADAS_ActvACILvl2Sta | 28\|4 | | 1 inactive, 2 active | 2 or 1 |
| ADAS_StrAnglReqVal | 32\|14 signed | 0.1 deg | Requested steering angle | up to ±175.0 |
| ADAS_ACIAnglTqRedcGainVal | 48\|8 | 0.004 | Strength, 0 to 1.0 | up to 0.85, 0.95 at speed in newer code |
| FCA_ESA_ActvSta | 56\|2 | | Emergency steering | 0 |
| FCA_ESA_TqBstGainVal | 64\|8 | 0.004 | Emergency steering boost | 0 |
| bytes 9 to 23 | | | Not named | 0 |

Worked example, active, +120.0 degrees, strength 0.848, counter 0x10 (computed here, not captured):
`40 0b 10 20 b0 04 d4 00` then sixteen zero bytes.

The field definition lists 119.9 degrees as the factory cap for this request. We already ask for more than that.

**0x12A (298), LFA. 16 bytes, every 10 ms.** Lane-keeping status and an older torque request.

| Field | Bits | Scale | We send |
|---|---|---|---|
| LKA_RcgSta | 27\|3 | | 3 or 0 |
| LKA_SysIndReq | 38\|3 | | 2 or 1 |
| StrTqReqVal | 41\|11 | 0.0078125 Nm, about ±8 Nm | neutral |
| ActToiSta | 52\|2 | | 0 |
| ELK_SymbDisp | 90\|3 | | 1 |
| Damping_Gain | 104\|8 | "ADAS Damping Gain for MDPS" | **0** |

**0x110 (272), LKAS_ALT. 32 bytes, 10 ms, camera to the ADAS computer, on A-CAN.** In factory use the camera talks to the ADAS computer, which then talks to the controller. Angle is at 82|14, 0.1 deg, and strength at 96|8. The angle stops at 176.7 degrees: in an Ioniq 5 PE capture the wheel sat at 339 degrees and this field read exactly 176.7 [M]. This path would add about 2 degrees, so it is not a way past the stop.

### 4.2 What the controller sends back

**0xEA (234), MDPS, "MDPS_01_10ms". 24 bytes, every 10 ms.**

| Field | Bits | Scale | Meaning |
|---|---|---|---|
| MDPS_WrngLmpSta | 24\|3 | | Warning lamp |
| MDPS_Typ | 27\|3 | | 0 column, 1 dual pinion, 2 belt, 3 by wire |
| LkaToiActvSta | 48\|2 | | Torque path active |
| LkaToiFltSta / LkaFailSta | 52\|2 / 54\|2 | | Torque path faults |
| CurrModVal | 61\|3 | | Comfort or sport |
| MDPS_OutTqVal | 64\|12 | 0.1 Nm, offset -204.8 | Output torque at the column |
| MDPS_StrTqSnsrVal | 80\|13 | 0.005 Nm, offset -4095 counts | Your hands, plus the wheel's own weight moving |
| LoamModSta | 112\|2 | | Reduced-assist state |
| ADASAciActvSta | 120\|4 | | Level 1 angle state |
| MDPS_EstStrAnglVal | 128\|16 signed | 0.1 deg | Angle from the motor |
| **ADASAciActvSta_Lv2** | 144\|4 | | 1 inactive, 2 following our angle |
| **ADAS_AciFltSig_Lv2** | 148\|3 | | 0 none, 1 controller fault, 2 other fault, 3 both, 4 and up temporarily unavailable |

**0x125 (293), steering sensor. 16 bytes, 10 ms.** Angle at 24|16 signed, 0.1 deg. Speed at 40|8, 4 deg/s per count.

**Also used:** 0xA0 wheel speeds (10 ms), 0x175 stability control (20 ms), 0x1A0 cruise (20 ms), 0x362 lane suppression (50 ms). 0x165 and 0x16A belong to automatic parking and may use a different angle range. That is listed for understanding only: using a parking mode while driving would go around a safety limit, and I don't suggest it.

### 4.3 Timing

| Item | Value | Source |
|---|---|---|
| 0xCB design period | 10 ms | [D] message name |
| 0xCB as sent by openpilot | 10.02 ms average, 1.3 ms spread, longest gap 20.5 ms | [M] EV9, 3 s |
| 0xEA from the controller | 9.98 ms average, 1.0 ms spread, longest gap 19.5 ms | [M] EV9, 3 s |
| New angle from the model | 50 ms | [D] our code |
| Command to wheel, this car | 0.10 s at 10 to 22 mph, 0.15 s to 36, 0.20 s to 56, 0.25 s above | [M] Dec 28 |
| Model to car's actual turn | about 0.25 s | [M] Dec 28 |
| Strength ramp, our code | up 0.004 and down 0.014 per message; 0 to 0.85 takes 2.1 s | [D], [I] |
| Panda (comma's safety chip) send limit | about 120 messages a second | [D] our code |
| Controller timeout when 0xCB goes missing | **Not found** | |
| Controller's reaction to a step over 2.33 deg | **Not found**: fault, hold or clip | |

## 5. Every limit, in order

| Stage | Limit |
|---|---|
| Model | A new angle every 50 ms |
| Planner | 3.0 m/s² sideways, 5.0 m/s³ change of it |
| Steering code | ±175 degrees; steering is withdrawn if the wheel itself is past 175 degrees |
| Steering code | 5 degrees per message, or less at speed |
| Steering code | Smoothing of 0.2 s at 4 mph, falling to none at 10 mph |
| Steering code | Strength up to 0.85; lowered when the torque sensor passes 75 to 125 counts |
| Panda | Same 3.0 and 5.0 formulas; 360 degrees |
| Controller | About 175 degrees and 2.33 degrees per message [R] |

| mph | What binds | Tightest radius | Our largest step per message |
|---|---|---|---|
| 5 | 175 degrees | 13.6 m | 5.0 deg |
| 8 | 175 degrees | 13.7 m | 5.0 deg |
| 10 | 175 degrees | 13.8 m | 5.0 deg |
| 12 | 175 degrees | 13.9 m | 4.2 deg |
| 14 | 175 degrees | 14.0 m | 3.1 deg |
| 16 | 3.0 m/s² (145 deg) | 17.1 m | 2.3 deg |
| 18 | 3.0 m/s² (116 deg) | 21.6 m | 1.8 deg |
| 20 | 3.0 m/s² (95 deg) | 26.6 m | 1.4 deg |
| 25 | 3.0 m/s² (63 deg) | 41.6 m | 0.9 deg |
| 30 | 3.0 m/s² (46 deg) | 60.0 m | 0.6 deg |

Computed from the build's own formulas [I]; the script is `speed-limit-table.py`. Below about 16 mph we can send steps larger than 2.33 degrees. Between 10 and 16 mph there is no smoothing to soften them. That is where tight turns happen.

**How much the fade costs** [M, thin data: seconds, not minutes]: at 10 to 22 mph the wheel reached 95% of the command at full strength and 90% at strength 0.3 to 0.6. So the fade is a small part of the shortfall at low speed.

## 6. Are we missing anything?

| Difference | Matters? |
|---|---|
| No cap at 2.33 degrees per message | **Yes, most likely.** sunnypilot (experimental branch) and StarPilot both cap at 2.2 |
| No ramp between model updates | **Yes, most likely.** The target jumps every fifth message |
| Damping_Gain sent as 0 in 0x12A | **Unknown.** Other builds send 100 on some Hyundai and Kia cars. What the EV6's factory computer sends, and whether the controller reads it in angle mode, is not known. The panda blocks other values here today |
| ADAS_ActvACISta sent as 0, not 1 | Probably not, since steering works. Factory value unknown |
| Emergency steering boost at 0 | Correct. It should stay 0 |
| Bytes 9 to 23 of 0xCB at 0 | Unknown until a factory recording is read |

A sunnypilot developer measured model commands moving 0.2 to 0.4 degrees per message at low speed, against about 0.05 for the factory system, and saw overshoot and motor reversals (Mar 28, 2026; car not named) [R].

**Against Tesla:** comma's Tesla code accepts angles to 360 degrees, at 50 messages a second and up to 250 deg/s [D]. The Kia path stops at 175 degrees, takes 100 a second and about 233 deg/s. The large gap is the angle, not the speed or the data rate.

## 7. What I would try first

**Cap the change at 2.2 degrees per message, and ramp evenly across the five messages between model updates.** Both together.

Simulated turn, 120 degrees in 1.2 s at 12 mph, hands off, with two guesses for how fast the controller follows (4 and 6 Hz) [I]:

| Version | Largest step | Messages over 2.33 deg | Sensor peak, counts | Lowest strength | Delay |
|---|---|---|---|---|---|
| Today | 4.2 deg | 28 | 120 / 227 | 0.82 / 0.50 | 84 / 64 ms |
| 2.2 deg cap only | 2.2 deg | 0 | 109 / 190 | 0.84 / 0.73 | 93 / 72 ms |
| **Cap and ramp** | 1.6 deg | 0 | 80 / 89 | 0.85 / 0.85 | 100 / 79 ms |
| 0.1 s smoothing instead | 1.9 deg | 0 | 65 / 74 | 0.85 | 177 / 156 ms |

Ignore the script's 20 mph rows for step counts: they use a looser cap than the build has there.

Cap and ramp costs about 15 ms, or 0.1 m at 12 mph. A 0.1 s filter costs about 90 ms, or 0.5 m. The simulation (`turn-simulation.py`) uses thesis values for the steering wheel, not this car's, so trust the direction and not the exact numbers.

It will not make tighter turns possible. Past about 175 degrees the corner stays yours. It only tightens our limits, so the panda needs no change. Test it on recorded drives before the car.

## 8. What only the car can settle

**From drives already on the comma:**
1. Count 0xCB messages where the angle moves more than 23 counts from the one before, while active, at 4 to 18 mph. Then look at the next 200 ms of 0xEA: Lv2 state, Lv2 fault, output torque and motor angle. This tests the main claim.
2. Compare sensor torque and motor angle around each 50 ms update. A 20 Hz pattern would confirm the steps reach the wheel.
3. Read MDPS_Typ for belt or dual pinion.
4. Compare the peak output torque in tight turns with the peak while parking. That shows how much of the motor is used.
5. Time from our Lvl2 request going to 2 until the controller's Lv2 state goes to 2.
6. Period and spread of 0xCB and 0xEA on this car.

**From a factory drive, if no recording has one:** with openpilot off and the comma still recording every bus, drive with Kia's own Lane Following Assist or HDA II for about 10 minutes, with gentle curves at 10 to 40 mph. Hands on the wheel, as normal. Check that the recording contains 0xCB from the car. Then read:
- 0xCB bytes 3 to 8 and 9 to 23: state value, strength, largest angle and change per message
- 0x12A byte 13, Damping_Gain
- The order and timing of states when it engages and lets go

**Parked, two minutes:** car on, turn the wheel from stop to stop once slowly and once quickly while recording. Peak output torque gives a floor for what the motor can do.

**Don't test by sending more than 175 degrees or large steps on purpose.** A steering fault while moving is not worth the answer.

## 9. Not found

- Motor torque, current, rack force, top speed and supplier for the EV6
- Kia's own statement of the 175 and 2.33 degree limits
- What the controller does when a step is too large, and its timeout for a missing 0xCB
- What the EV6's factory computer puts in 0xCB and in Damping_Gain
- This car's motor type field

## 10. Sources

**Documents**
- Kia MY22 EV6 spec sheet: https://thedriven.io/wp-content/uploads/2022/02/KIA_MY22_EV6_Spec_Sheet_PR.pdf
- Hyundai Motor Group on the EV6 rack ratio: https://www.hyundaimotorgroup.com/en/story/CONT0000000000066513
- 57700-XG000: https://www.kiapartsnow.com/genuine/kia-gear-linkage-assy~57700xg000.html
- 2023 EV6 steering parts: https://www.kiapartsnow.com/parts-list/2023-kia-ev6/chassis/power_steering_gear_box.html
- Bosch electric steering overview: https://www.bosch.co.jp/tms2015/en/products/pdf/AS_Systemmappe_Servolectric_E_lowres_20150513.pdf
- Chalmers thesis with steering values: https://odr.chalmers.se/bitstreams/d91022c1-2f79-4fb8-a590-520939eb9239/download
- UN R79, where the 3 and 5 limits come from (not US law): https://villanyautosok.hu/wp-content/uploads/2019/05/r079r4e.pdf
- NHTSA recall 24E-046: https://static.nhtsa.gov/odi/rcl/2024/RCLRPT-24E046-8573.PDF

**Code, by repository and commit**
- Your opendbc at 5830ca03 and the installed steering file at 1825841b: `ev6_long_lateral.py`, `ev6_long_sender.py`, `hyundai_canfd.h`
- Your openpilot at 6ad410757: `controlsd`, `modeld`
- sunnypilot opendbc f1218774 (Oct 30, 2026): "the MDPS faults when LFA_ALT requests more than ~175 deg"
- sunnypilot opendbc 2e1f58c7 (Nov 7, 2026, experimental branch): "below MDPS 2.33 deg/frame step check"
- sunnypilot opendbc 4a9689be (Mar 28, 2026): low-speed command measurements
- StarPilot e5dde0e0e (Nov 16, 2026): "Limit direct HKG angle commands to the EPS step rate"
- comma opendbc, Tesla `values.py`: 50 Hz, 360 degrees, 5 degrees per message

**Measurements**
- Your car: the Dec 28 drive analysis. The low-speed part is short, about 0.2 minutes at 10 to 22 mph
- StarPilot's public test captures: EV9, 3 s; Ioniq 5 PE, 0.5 s
