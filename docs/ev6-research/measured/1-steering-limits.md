# What limits the EV6's steering in tight turns (Dec 30, 2026)

Source: raw CAN from all 145 routes on the drive (2,080 one-minute segments, 1,984 min, Dec 8 to 23). Drive mounted `ro,noload`; 0 sectors written.
Bus 0 = ACAN, 1 = ECAN, 2 = camera. Bits are little-endian (bit 0 = LSB of byte 0). CRC-16 in bytes 0-1 and counter in byte 2, except 0x2AF. CRCs matched on every sampled frame of the others.

## Answer
1. **Steering strength (0xCB byte 6) is the main limit.** openpilot lowers it when column torque rises. With |sent| >= 45 deg below 25 mph, it was under 0.75 for 225 of 232 s (97%).
2. **Most of that is a hand on the wheel (about 90%).** About 5% has no clear hand and looks like motor-driven shake at 5-6 Hz; 6% is the 2.1 s build-up after steering engages.
3. **The rack has its own command-speed limit, and openpilot 1.0 exceeds it.** All 3 dropouts followed a command moving 280-350 deg/s for 0.11-0.13 s.
4. **The wheel is not at its speed limit.** The motor alone reached 130 deg/s into a turn, matching the command.
5. **openpilot never sends more than 175 deg** and withdraws the request once the wheel is past that.

Not known: how the rack does above 90 deg at full strength. There are only 0.3 s of data at strength >= 0.7.

## 1. Drives (`tables/T1_drives.csv`)
Nothing newer than Dec 23: last route 0x96, last write Dec 23. **The Dec 28 torque filter is in no recording.**

| Software | Dates | Routes | Min | Steering min | Below 25 mph |
|---|---|---|---|---|---|
| StarPilot 7e622f1, 8809f9f, 66fc97f | Dec 8-14 | 48 | 692 | 155 | 26.2 |
| StarPilot 3d51d04 (gas keeps steering) | Dec 14-15 | 12 | 123 | 34 | 1.7 |
| StarPilot bcd6b21, c3ba457, abb2e1f | Dec 15-20 | 54 | 528 | 156 | 24.8 |
| openpilot 1.0 c44f097 + local edits | Dec 20-23 | 29 | 641 | 315 | 19.2 |

Two routes (29, 2d) had no readable version. All 1.0 routes report the same commit; the Dec 28 review found 0x83 had an earlier tune than 0x8b onward.

## 2. Messages (`T2_message_timing.csv`, `T2b_changing_fields.csv`)
| Address | Bus, sender | Len | Period | Lost frames | Fields that matter |
|---|---|---|---|---|---|
| 0xCB | 1, ADAS or openpilot | 24 | 10.000 ms | 1197 of 1.38 M (ADAS) | 28-31 state (1 standby, 2 active); 32-45 angle, s14 x0.1 deg; 48-55 strength, u8 x0.004 |
| 0x12A | 1, ADAS or openpilot | 16 | 10.000 | 1199 of 1.38 M | 27-29 lanes seen, 38-40 state. Status only |
| 0x110 | 2, camera | 32 | 10.007 | 161 of 12.0 M | 76-77 active; 82-95 angle s14 x0.1; 96-103 strength x0.004 |
| 0xEA | 1, rack | 24 | 10.000 | 1396 of 12.0 M | 64-75 motor torque x0.1 -204.8 Nm; 80-92 column torque, raw -4095; 128-143 angle s16 x0.1; 144-147 active state; 148-150 fault |
| 0x125 | 1, angle sensor | 16 | **10.047** | 1389 of 11.9 M | 24-39 angle s16 x0.1; 40-47 speed x4 deg/s |
| 0x35 | 1 | 32 | 10.000 | 1769 of 12.0 M | gear, pedal; nothing that follows steering |
| 0x175 | 1, brakes | 24 | 20.001 | 1250 of 6.0 M | nothing that follows steering |
| 0x4A | 1, motion sensor | 32 | 10.000 | 1402 of 12.0 M | 64-79 yaw x0.005 -163.84 deg/s; 80-95 side g |
| 0x100 | 0, ADAS or openpilot | 24 | 10.000 | 299 of 1.38 M | 48-63 wheel angle s16 x0.1 |
| 0x395 | 0, radar | 32 | 50.010 | 54 of 2.4 M | 76-91 follows wheel angle (r 0.85), not decoded |
| 0x2AF | 1, hands-on sensor | 8 | 100 | no counter | 16-18: 0 = off, 3-4 = firm hold (inferred) |

- Counters step by 1 and wrap at 255. Most breaks are at startup or car-off.
- **Jitter limit:** the panda hands frames over in batches about 10 ms apart, so received frames show 0-20 ms spacing that is not bus jitter. True bus jitter below about 10 ms can't be measured from these logs. Averages are exact.
- openpilot's own send jitter is 1.1 ms rms. While steering, 24 of 3.9 M 0xCB frames arrived over 25 ms after the one before, and none was lost. The panda blocked 261 active ones.
- 0xEA bits 148-150: 4 = not ready (parked or startup only), 2 = dropped out while steering.

## 3. The car's ADAS computer
**No drive has it steering by itself.** The camera asked for steering in 0 of 11.99 M 0x110 frames. The ADAS computer sent an active 0xCB for 45.8 s, only while relaying openpilot's 0x110: 6e (44.2 s, 42-44 mph, within 9 deg) and 67 (1.6 s, 12-15 mph, within 21 deg). There is no turn to compare.

What the relay shows (`T3_adas_vs_openpilot_fields.csv`):
- Angle and strength are repeated unchanged about 30 ms later. All other 0xCB bits are 0, as in ours. Both send at 100.0 Hz.
- 0x12A while steering is identical to ours.
- **Range differs:** in standby the ADAS computer clips its angle field to +/-119.9 deg even with the wheel past 300. openpilot sends up to 175 active and 360 in standby. The rack does follow past 120.
- **Held constant by us:** 0x100 bytes 10-13 (0, 0, FF, 1F) and the 0x12A standby bits. Both vary from the ADAS computer. No sign either affects steering, but this was not tested.
- **Left at zero, never seen non-zero from the car either:** 0xCB bits 24-27, 56-57, and 64-71 (torque boost for emergency steering).
- **Not sent by us:** nothing found. All 16 regular ADAS frames are replaced at the same rate (`T3_adas_frames_replaced.csv`).

## 4. Tight turns below 25 mph
83 turns with |requested| >= 45 deg. Every turn: `T4_tight_turns.csv`, plotted in `plots/P2_all_83_turns.pdf`. Four examples: `plots/P1_four_turns.png`.

A "real miss" is the wheel more than 5 deg and 10% behind the request from 0.15 s earlier, for 0.1 s. Cause at the first one:

| Cause | All 83 | openpilot 1.0 (19) |
|---|---|---|
| Strength low: cut by column torque | 21 | 7 |
| Strength low: still building after engaging | 17 | 6 |
| Command smoothed before sending (StarPilot's 0.2 s filter; 1.0 filters below 10 mph) | 21 | 3 |
| Request withdrawn (gas in old StarPilot, wheel past 175, rack dropout) | 13 | 2 |
| 175 deg / side-force cap | 1 | 0 |
| No real miss | 10 | 1 |

"First limit touched", whether or not it caused a miss: smoothing 37, strength 32, withdrawn 12, angle cap 1, rate cap 1. The CSV gives the order and times.

**Strength against miss**, no clear hand, |sent| >= 45, wheel 0.12 s later:

| Strength | Seconds | Typical miss | 90% within |
|---|---|---|---|
| 0.4-0.6 | 13 | 6.1 deg | 10.6 |
| 0.6-0.75 | 8 | 3.1 | 7.3 |
| 0.75+ | 5 | 1.4 | 2.3 |

**Delay, command to wheel** (forward-simulated fit, hands light, 90% range):

| Strength | Dead time | Smoothing | Total | Fit error |
|---|---|---|---|---|
| 0.84+ | 40 ms | 80 ms | 120 (110-140) | 0.17 deg |
| 0.70-0.84 | 20 | 100 | 120 (110-130) | 0.30 |
| 0.50-0.70 | 30 | 120 | 150 (130-170) | 0.60 |

Motor torque answers the command in 10-30 ms. The rack accepts or drops the request bit in 10-30 ms.

**Fastest wheel into a turn:** 130 deg/s by the motor alone (C-38, strength 0.60, command also 130). 445 deg/s with a hand helping (J-29).

### Rack dropouts (`P3_command_rate_dropout.png`, `T5_command_rate_runs.csv`)
| When | Speed | Command speed before | Sustained | Steering lost |
|---|---|---|---|---|
| C-19 t=11.68, Dec 20 | 12 mph | 279 deg/s | 0.13 s | 11.5 s |
| E-60 t=18.60, Dec 23 | 12 mph | 287 | 0.12 s | 4.4 s |
| E-60 t=23.11, Dec 23 | 11 mph | 352 | 0.11 s | 0.2 s |

- 0xEA 148-150 goes to 2 and 144-147 from 2 to 1. The fault field holds for 0.14-0.15 s. "Steering lost" is until the rack was active again; you were holding the wheel in the first two, which kept openpilot off for longer.
- Over any 0.10 s, the command moved 28.1 deg or more before each dropout and at most 27.5 anywhere else.
- **One exception:** E-60 t=23.29 ran 324 deg/s for 0.20 s without dropping, 0.18 s after a dropout.
- StarPilot's cap of 2.2 deg/frame (220 deg/s) held for up to 1.16 s with no dropout. openpilot 1.0 allows 5 deg/frame (500 deg/s). So the threshold is between 220 and about 280 deg/s, based on 3 events.

## 5. Would faster sending help?
**Very little, by calculation; it was never tested.** Every 0xCB on the drive was sent at 100 Hz.
- At 100 Hz a new angle waits 5 ms on average. 200 Hz would save about 2.5 ms of a 120 ms delay, or 0.3 deg at 130 deg/s.
- It does nothing for low strength, the 175 deg cap or the 2.1 s build-up.
- The step and strength limits are per frame. Doubling the rate without halving them would double the command speed and invite more dropouts.

| Measured | Inferred | Guessed |
|---|---|---|
| Strength, angles, delay, dropouts, rates | Hand or shake (column torque averaged over 0.3 s, plus 0x2AF, which misses a firm grip about 5% of the time) | The exact dropout threshold |
| ADAS relays 0x110 unchanged | Command speed causes the dropout (3 of 3, one exception) | Effect of 200 Hz |
| | | Turning ability above 90 deg at full strength |

## Recordings needed
1. **Factory steering.** openpilot off, ADAS computer left on (normal READY start), logging on. Turn on the car's own lane following on a curvy road, then its tightest curves. Need 0x110 on bus 2, 0xCB and 0x12A on bus 1, and 0xEA. 10 minutes would do. If 0x110 bits 76-77 never read 2, it was not steering.
2. **Full strength in tight turns.** Empty lot, 5-12 mph, hands off but ready, 90-175 deg both ways, 10 turns each. Needs strength held near 0.85 unless you clearly grab the wheel, which is a code change.
3. **Dropout threshold.** Same lot, command ramps of 60 deg at 220, 240, 260 and 280 deg/s, 5 each. Needs a test build. Expect dropouts.
4. **Send rate.** Only if 1-3 leave a gap: same ramps at 100 and 200 Hz with the per-second limits kept equal. Needs openpilot and panda changes.
