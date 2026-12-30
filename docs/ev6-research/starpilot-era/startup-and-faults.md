# EV6 HDA II: static ADAS-ECU frames, fault episodes, startup/READY sequence

Data: all 818 segments on the SSD (cache + index), plus qlog/rlog reads for a few segments (initData, pandaStates,
deviceState, onroadEvents). Bit numbers are little-endian bit indices (byte = bit // 8, bit-in-byte = bit % 8), the same
convention as `cmd_diff.txt`. "Ours" = bus 129 (frames openpilot sent). Scripts are in this folder (see the end).

## TL;DR

1. **The static templates are bit-exact with stock in normal operation**, both READY and ON-not-READY, with one exception:
   **0x1E5 bit 88** (stock: 1 whenever the car is at or near standstill, with speed hysteresis; ours: always 0). CRC,
   counter and rates (0x160 50 Hz, 0x1EA/0x200/0x1E0/0x1E5 20 Hz, 0x345/0x38C 5 Hz, 0x1DA 1 Hz) all match.
2. **The "fault episode" bits are ADAS-ECU fault/degraded flags.** There are two separate fault signatures:
   - **Type A** (route 6 segs 5, 8-12 only): short repeating LFA "System Fail" pulses during a stock-mode steering
     experiment in a parking lot at night. The trigger was not identified. It does not matter for long mode.
   - **Type B** (routes S, T, U): a latched fault present for the whole route. It shows up **after openpilot stopped
     while the car stayed powered after an ADAS-ECU takeover**. The ESC latches `TCS.ACCEnable = 3` ("SCC permanent
     fault, communication issue"), the front camera's 0x165 changes from 0x02 to 0x1B, and the ADAS ECU then reports
     FSS/FCA/LCA/ESS faults. Only a full power cycle clears it (with one unexplained case, route T).
3. **The same ESC latch happened once during a long drive**: route L seg 28, a 3.04 s stall of *all* emulated frames
   (joystickDebug toggled, commIssue). The ESC latched about 1.55 s into the gap, and openpilot showed "Cruise Fault:
   Restart the car to engage" until the car was power-cycled. This is the most important emulation finding: the ESC
   tolerates the 0.33-0.45 s takeover handoff, but not a gap of about 1.5 s or more.
4. **READY bit verified: 0x035 bit 30** (`ACCELERATOR` byte 3, 0x40), 100 Hz, valid CRC/counter. It is already used by
   `ioniq5pe_ready.py`. It agreed with 0x0F5[192:2]==3, 0x3D1[24:2]==3 and the other candidates on 100% of 234k samples,
   and it flipped on all 22 READY transitions in the data. A richer power state is in **0x3D1 byte 3** and **0x0F5[192:2]**
   (see the state table). `steerFaultTemporary` anti-correlates with READY because the MDPS reports
   `MDPS_ADAS_AciFltSig_Lv2 = 4` until READY.

## 1. Field map of the static frames

Baseline = our template = stock normal. "A" = type-A fault (route 6). "B" = type-B latched fault (routes S/20/33).
Byte values come from the modal payload in each class (`ftypes.py`). Bits are listed as added when the value goes from
the baseline to the fault value.

| frame | bits / bytes | normal | A | B | meaning (interpretation) | confidence |
|---|---|---|---|---|---|---|
| 0x160 | bit 102 (byte 12 0xA8→0xE8) | 0 | 1 | 1 | general "ADAS system fault present" | high (100% co-occurs with the other fault flags, both types) |
| 0x160 | bits 27, 28 (b3 0x00→0x18), 54 (b6 0x40), 98, 100 (b12 →0xFC), 115, 117 (b14 0x10→0x38) | 0 | 0 | 1 | SCC/FCA (ESC-dependent) unavailable, latched | medium (B only; B always has ESC ACCEnable=3) |
| 0x1EA | bits 26, 28 (b3 0x08→0x1C), 32, 34 (b4 0x00→0x05) | 0 | 1 | 1 | ADAS fault (generic; = `SET_ME_1C`/`NEW_SIGNAL_1` in the DBC) | high (co-occurrence), meaning medium |
| 0x200 | bit 28 (b3 0x0C→0x1C), bit 39 (b4 0x40→0xC0), bits 40, 42, 45 (b5 0x1A→0x3F) | 0 | 0 | 1 | forward safety / SCC subsystem fault (B only) | medium |
| 0x345 | bit 30 (b3 0x15→0x55), bit 35 (b4 0x00→0x08) | 0 | 1 | 0 | lane/LFA-side fault (A only) | medium |
| 0x1E0 | bits 24, 26 (b3 0x02→0x07) | 0 | 1 | 1 | cluster "LFA/HDA fault" indication | high (co-occurrence) |
| 0x1DA, 0x38C | all | static | static | static | no state content seen in 818 segments | high |
| 0x1E5 | **bit 88** (b11 bit 0) | 1 when v ≤ ~1.0 m/s, 0 when v ≥ ~1.6-1.9 m/s | n/a | n/a | low-speed/standstill flag with hysteresis (always 1 in P, mostly 1 in R) | high for behaviour (75,736 samples, 41 transitions), consumer unknown |
| 0x1E5 | bit 89 (b11 bit 1) | always 1 | | | constant (already in the template, b11 = 0x02) | high |
| 0x1E5 | bits 31, 33 (b3 0x80, b4 0x02), 80 (b10 bit 0) | 1 in reverse | | | reverse (already implemented on panos-ev6) | high |
| 0x1E5 | b4 0x11/0x04, b3 0x40 | rare (<0.1%), in reverse | | | probably rear/side-object events; ignore | low |
| context: 0x12A | LKA_SysWrn (60:4) = 15, b4 0x40→0, b7 0xF0, b9/b10/b11 | 0 | 15 ("System Fail") | 0, but b9 0x41, b10 0x60, b11 0x08 | LFA status | high |
| context: 0x162 | FAULT_* (3-bit each, value 1 = "CHECK_…") | 0 | FCA, LSS, SLA, DAW, HBA, LCA, DAS, ESS | FSS, FCA, LCA, ESS (+DAS in route U) | cluster "Check … system" messages | high (DBC) |
| context: 0x1A0 | byte 7 (SCC "byte 7") | 0x01 | 0x07 | 0x07 (also b5/b6 0xFF, b13 0x0C, b24 0xFF) | SCC status; our emulation sends 1, which is correct for no fault | high |
| context: 0xCB | ADAS_ActvACILvl2Sta (28:4) | 1 (INACTIVE) | drops 1→0 (INIT) 20 ms **before** every type-A onset | 1 | ADAS ECU re-initialises its LFA path | high |

Type A flags camera-dependent functions (LSS lane safety, SLA speed limit, DAW, HBA) plus FCA/LCA/ESS. Type B flags
the functions that need ESC braking (FSS = forward collision, FCA junction, ESS, LCA). That matches the ESC latch.

## 2. Fault episodes: root cause

### Type B: latched fault after openpilot stopped while the car stayed powered (high confidence on mechanism)

| route | context (t0_mono = device uptime at the first log frame) | state at start | ESC 0x175 byte 8 | camera 0x165 b3/b7 (bus 2) | ADAS fault |
|---|---|---|---|---|---|
| Z → **S** | route Z (long) ended with `deviceState.started → False` while panda ignition was still on and the car READY (16--21 t=22.9). 17 starts 81 s later on the same boot (t0_mono 1380 s). This was an openpilot stop/restart, not a power cycle | READY | 0x0D | 1B/07 | whole route |
| 17 → 18 | fresh boot (t0_mono 45 s), so the car was power-cycled | READY | 0x01 | 02/02 | none |
| AD → **U** | route AD (long) log truncated with the car READY. 33 starts 13 s later on the same boot (t0_mono 4888 s): openpilot killed or restarted while READY | READY | 0x0D | 1B/07 | whole route (ends with 0x3D1 byte 3 → 0x00, car turned off) |
| 33 → 34 | car off/on between them | READY | 0x01 | 02/02 | none |
| AE → **T** | 1f (long): the car dropped READY at seg 17 t=31.1 (driver door open, seatbelt off, P) into state 0x0F5=2 / 0x35 b30=0. It stayed there 25 min while still onroad, and the log ended truncated (power loss). 20 is a fresh boot 15 min later | READY | 0x0D | 1B/07 | whole route (3 segments) |
| 0d → 0e…13 | the manual 10 s ADAS-ECU quiet test (step 2b) happened between 0d and 0e with the car ON not READY. ESC stayed latched through 0e, 0f, 10, 11 and long route N, including after 13 went READY, until the power cycle before 14 | ON not READY | 0x0D | 02/02 | (ADAS frames look normal while not READY) |
| **L seg 28** | during long, parked in P while READY: all emulated frames stopped for 3.04 s at t=32.13 (commIssue, joystickDebug). ESC went 0x01 → 0x0D at t=33.69, and openpilot showed "Cruise Fault: Restart the car to engage" (accFaulted) until the end of the route | READY | 0x0D from 33.7 | (silenced) | ADAS silenced, so not visible |

Mechanism:

- The ESC watches the SCC/ADAS frames. If they disappear for about ≥1.5 s while the ignition is on, it latches
  ACCEnable=3 ("SCC permanent fault, communication issue"). It tolerated the normal takeover handoff (ADAS ECU's last
  0x1A0 → our first 0x1A0 = 0.33-0.45 s, 22/22 starts) and the step-2b test did not. The latch survives READY and only
  clears after the car is turned off and on again (18, 34, 14).
- When openpilot stops after a takeover, our frames stop at once. The ADAS ECU only resumes after its diagnostic session
  times out (tester present stops), and the panda forwarding (camera ↔ ACAN) is also interrupted while pandad
  restarts. The camera's 0x165 status (b3 0x02→0x1B, b7 0x02→0x07) is set only in the three type-B routes. In step 2b,
  where only the ADAS ECU was quiet and forwarding was intact, the ESC latched but 0x165 did not change.
- The ADAS ECU, once it comes back with the car READY, sees ESC ACCEnable=3 (and the camera status) and raises the
  type-B flags.
- Not explained: route T shows the latch after an apparent power cycle (comma rebooted, 15 min gap). The car had been
  left in the unusual "READY dropped" state (0x0F5=2) for 25 min with ADAS silenced, so the car's network may never have
  fully slept. Confidence on this one is medium-low.
- The car's own DTC polling is a consequence, not a cause. Something on the bus (not openpilot: these are bus 1 RX
  frames) sends `19 02 0D` to 0x730/0x7B7/0x7D0 every 1-3 min after faults (route 6 segs 5-13, 7--0, 0b, 35--0). The
  ADAS ECU answers with two stored DTCs: **0x68B086** and **0x68AA87** (C28B0-86 "signal invalid" / C28AA-87 "missing
  message" if decoded as SAE C-codes). Their status toggles between 0x89 (active + warning lamp) and 0x08 (confirmed,
  not active).

### Type A: route 6 stock-mode LFA "System Fail" pulses (mechanism unclear, low-medium confidence)

- Build 7e622f1 (stock 0x7891, early angle port). openpilot spoofed the camera's LKAS_ALT 0x110 and 0x362 on ACAN. It
  was not engaged and the 0x110 angle mirrors the actual wheel angle.
- 82 onsets in segs 5, 8-12 (19:35-19:47 local, night, parking lot, see `r6s8_t22.jpg`), 0.3-1 s each. The ADAS ECU
  first drops `ADAS_ActvACILvl2Sta` 1→0 (INIT) on 0xCB and changes 0x12A. Within 20-40 ms it sets the fault flags and
  `LKA_SysWrn=15`, then clears.
- Ruled out: gaps or counter errors in our 0x110 (max gap 14 ms), camera-side gaps (bus 2), ACAN gaps (0x100/0x3A5),
  ECAN gaps, 0x110/0x362 payload content (no byte separates fault segments from clean segments of routes 5/7), and the
  commanded-vs-actual angle error (0.1° at the parked onsets). High driver torque (100-650) precedes most driving
  onsets, but routes 5 and 24 had as much torque with no faults.
- Never seen again in any later route, stock or long. It cannot happen in long mode because the ECU is silenced. This
  is useful only as the source of the fault-bit decode above.

## 3. Startup / takeover timeline

### Power-state signals (all bus 1; agree on 100% of 234,152 non-transition samples, `xtab.py`)

| state | 0x035 b30 | 0x0F5 [192:2] | 0x3D1 [24:2] (byte 3) | 0x10A b58, 0x2AA b136, 0x2B5 b24, 0x2E0 b62, 0x2B4 b106 | MDPS 0xEA AciFltSig_Lv2 (148:3) | samples |
|---|---|---|---|---|---|---|
| ON, not READY | 0 | 1 | 1 (0x21) | 0 | 4 → steerFaultTemporary | 27,785 |
| READY | 1 | 3 | 3 (0x4B) | 1 | 0 | 198,848 |
| READY dropped (route AE only, after door open + belt off in P) | 0 | **2** | 1 (0x21) | 0 | 4 | 7,516 |
| powering off (last frame before the bus dies) | 1 | 3 | **0** (0x00) | 1 | | 4 routes |

Latency of each signal relative to the 0x035 b30 rise, over all 22 READY transitions (`rdylat.py`): 0x3D1 → 2 at
−0.12 s, **0x035 b30 0.00**, 0x10A b58 +0.05, 0x0F5 → 2 at +0.07 and → 3 at about +0.25, MDPS AciFlt2 4→0 at +0.10
(steerFaultTemporary clears), 0x2AA +0.09, 0x2B5/0x2E0 +0.12, 0x2B4 +0.33. Rates: 0x035/0x0F5/0x10A 100 Hz,
0x2AA/0x2B5/0x2E0 10 Hz, 0x3D1/0x2B4 5 Hz.

- 0x3D1 byte 3 walks through 0x21 → 0x31 → 0x39 → 0x42 → 0x4B during the START press (about 0.9 s). It goes to 0x00 at
  power-off.
- **0x445 bit 42** (byte 5, 0x04) is a 0.2 s pulse at every START press (+brake → READY 0.8 s later) and at power-off.
  It also repeats every 3.27 s when the car is in P with the door open/READY, or ON without brake (a key search). Medium
  confidence. Usable as "START was pressed".
- These signals are READY/powertrain-ready indicators, not ignition. Every log starts with ignition already on (panda
  ignitionLine), so OFF/ACC can't be told apart from these logs. The 12 V voltage does not separate the states.

### Long start (verified on all 22 long seg-0s; example drive X-0)

| t (s from first carState) | event | car ECUs |
|---|---|---|
| < 0 | driver presses START **without brake** → car ON. Comma boots (t0_mono about 19-21 s) | |
| 0.0-5.0 | openpilot fingerprints; alert "System Initializing". READY probe (0x035 b30) = 0, so the startup goes PENDING | 0x035 b30 0, 0x0F5 1, 0x3D1 0x21; ESC 0x175 byte 8 = 0x01 (ACCEnable 0 "SCC ready", ACC_REQ 0), so cruiseAvailable=1; MDPS AciFlt2 4, LkaFailSta 0, AciActvLv2 1 → steerFaultTemporary 1; ADAS ECU alive: 0xCB Lvl2=1, 0x1A0 MainMode 0, static frames = template, 0x1E5 b88=1; camera 0x165 0x02 |
| 5.0-6.2 | `02 10 03` on 0x730 (bus 1) → `06 50 03 00 32 01 F4` (P2 50 ms, P2* 5000 ms) after 20-30 ms; `03 28 03 01` → `02 68 03` after about 30 ms | unchanged |
| +0 ms after 68 03 | **all ADAS-ECU frames stop** (ECAN 0xCB 0x12A 0x160 0x161 0x162 0x1A0 0x1BA 0x1DA 0x1E0 0x1E5 0x1EA 0x200 0x345 0x38C; ACAN 0x100 0x500) | |
| +0.23 s | first tester present `02 3E 80` (then every 1.00 s, separate thread) | |
| +0.33-0.45 s | our 14 ECAN + 2 ACAN frames start | ESC stays 0x01 (no latch), MDPS unchanged |
| 8-50 s (driver-dependent) | driver presses brake (0.9-8 s before READY), then START. 0x445 b42 pulse, 0x3D1 0x31/0x39/0x42, then READY | 0x035 b30 1, 0x0F5 2→3, MDPS AciFlt2 0 → steerFaultTemporary 0, ESC stays 0x01; no ACAN/ECAN fault anywhere |
| driving | | ESC byte 8 0x11 (ACC_REQ=1) whenever openpilot long is active |
| end | car off: 0x445 pulse, 0x3D1 → 0x00, log ends (before 12-13 the comma lost power; after, it goes offroad) | |

### Stock fallback (READY start)

Routes O-AF, S, P, AG, T, Q, R, AH, AI, U, AJ started with 0x035 b30 = 1 from the first frame. No UDS was sent
(no bus-129 0x730 frame), the ADAS ECU stayed alive, and the mode was 0x7891 or unknown. Every one of them was a READY
start, and every long route was a not-READY start, with no exceptions. The data has no case of a takeover attempted in
READY; that NRC 0x22 comes only from the manual step-2 test.

### Guidance openpilot could give (from these signals)

- 0x035 b30 = 1 before the takeover: "Car is READY, so openpilot long is not available. Turn the car off, press START
  without brake, wait."
- 0x0F5 = 1 and takeover done (68 03 seen and our frames running): "Press brake + START".
- 0x3D1 byte 3 = 0x00: power-off is in progress. Stop the emulation cleanly.

## 4. Emulation mismatches, prioritised

1. **(High) Any interruption of the emulated frames of about ≥1.5 s with the car powered latches the ESC**
   (ACCEnable=3, "Cruise Fault: Restart the car", FCA/ESS unavailable when the ECU returns) until a full power cycle.
   Seen: route L seg 28 (3.04 s stall), and routes S and U (openpilot restarted while READY after a takeover). The
   ADAS-ECU takeover handoff of ≤0.45 s is fine.
   - Keep the frame sender independent of card/controls stalls, like the tester-present thread.
   - Never stop openpilot (deploy, restart, joystick toggles) while READY after a takeover; or first restore the ECU
     (`28 00 01` / `10 01`, deinit) so it takes over within the ESC tolerance.
   - Tell the driver that the remedy is a power cycle.
2. **(Medium) 0x1E5 bit 88**: stock sets it whenever the car is slow. Set it at v < 1.0 m/s and clear it at v > 1.7 m/s
   (hold the previous value in between), and also in reverse. Ours is always 0. No fault was seen from this in about
   600 long segments, and the consumer is unknown (front-corner/BCW family). It costs one line, which is cheap insurance.
3. **(Low) Everything else in 0x160, 0x1DA, 0x1EA, 0x200, 0x345, 0x38C, 0x1E0 and 0x1E5 matches stock** in normal state
   (non-fault stock frames: every byte equal to the template, ≥99.9%; the residual 0.1% are fault-edge frames).
   0x345 b3/b4 and 0x1E0 b5 0x80 (LFA_ICON=1) also occur rarely. Keep the fault bits at 0. Do not emulate type A/B
   flags: they would light cluster warnings.
4. **(Info) Templates need no ON-vs-READY variants**: stock not-READY frames (routes AK-AL) are identical to READY frames
   apart from bit 88.
5. **(Info, outside these frames)** On the long branch, the stock fallback routes T, Q and R sent no frames at all
   (no lateral spoof). That is expected if not engaged, but worth confirming.

## Scripts (this folder)

All use `../../cc.py` (cache) and run with `StarPilot-full/.venv/bin/python -I`.

- `tl.py SEG… [--f fields] [--hz] [--t0 --t1]`: change-point timeline of the state/fault/MDPS/ESC fields (field table at
  the top of the script).
- `startup.py`: one line per route start (READY at t=0, UDS response times, ADAS-off/ours-on, 0x0F5/0x3D1 sequences).
- `routes.py`, `ends.py`, `segstate.py ROUTE`: route chronology with boot time, the state at route start/end, and state
  transitions per segment.
- `uds.py` → `uds.txt`: every diagnostic frame (0x730/0x738/0x7B3/0x7C4/0x7D0/…), RX and sent.
- `onsets.py` (`onsets.npy`), `coinc.py ONSETS pre post`, `onctx.py`, `angerr.py`, `cnt110.py`, `gaps3.py`,
  `tqbase.py`: type-A analysis.
- `diffsets.py A B`: bytes whose value distribution separates two sets of segments (found 0x175 byte 8, 0x165).
- `bytemap.py BUS ADDR BYTES [all]`: per-route/segment byte history. `gapscan.py`: emulation gaps and handoff gaps.
- `xtab.py`, `rdylat.py`, `rdyon.py`, `btn.py`: power-state verification and the START-button pulse.
- `tmplcmp.py`, `crc.py`, `b88.py`, `rare1e5.py`, `ftypes.py`: template vs stock, CRC/counter, bit 88, fault-type diffs.
- `qscan.py SEG [rlog|qlog]`: initData, pandaStates, deviceState, alerts and events from a log.
