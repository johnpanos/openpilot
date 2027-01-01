# EV6 HDA II (ccNC): steering-wheel media buttons, media state, and HUD graphics on the logged buses

Data: all 818 segments in the columnar cache (`cc.py`), buses 0 (ACAN), 1 (ECAN), 2 (camera side).
Bits are little-endian and numbered like the DBC (bit i = byte i//8, bit i%8). Scripts are in this folder (list at the end).
There is no ground truth for any wheel button. Every label below comes from structure (pulse shape, pairing,
how often each bit is used, parked vs moving, and what reacts to it).

## 0. What the logged buses can and cannot show

- Bus 0 and bus 2 each carry 73 addresses: radar/camera object lists, ADAS frames and the 0x100/0x3a0 copies.
  No body or infotainment frames are on them. Every media-related frame found is on **bus 1 (ECAN)**.
- Bus 1 has 246 addresses. 203 are present in every segment at a fixed rate. 14 are the ADAS frames
  (0xcb, 0x12a, 0x160-0x38c), which are seen only in the 218 stock segments. The remainder are UDS
  queries (openpilot's own F187/F1B0/F1B1 fingerprint reads and a 0x19 DTC read on 0x7xx) and a few frames
  seen only at wake-up or shutdown (0x0, 0xc7, 0x123, 0x1eb, 0x29b, 0x3fb, 0x465, 0x4a9, 0x4ab, 0x4cb, 0x4cd,
  0x4e5, 0x4d5) or in some drives only (0x4b8-0x4bf, a mux with ffff fill, not media related).
- The head unit's own buses (M-CAN, and whatever links the HUD) are **not visible**. We see only what the
  gateway forwards to ECAN. That covers the wheel buttons (0x448), a 1 Hz audio-status-like frame (0x60d), the
  head-unit GPS/clock frames (0x2d2, 0x332, 0x371) and a few ID strings.

## 1. Steering-wheel media buttons: 0x448 on bus 1 (`STEERING_WHEEL_MEDIA_BUTTONS`)

Layout seen on this car (8 bytes):

| bits | meaning | evidence | conf |
|---|---|---|---|
| 0:8 | checksum | changes with every counter step | high |
| 12:4 | counter | cycles through 15 values (0x0 is skipped) | high |
| 24:2, 26:2, 28:2, 30:2, 32:2, 34:2, 36:2, 38:2 | eight 2-bit button slots, 0 = released, 1 = pressed | only these slots (and nothing in bytes 5-7) ever leave 0; a press is always value 1, even a 2 s hold | high (structure) |

Timing: 5 Hz periodic, plus event frames. When a slot changes, the frame is sent 2-3 times about 40 ms apart
(same counter), and again on release. A short press shows as 2-4 frames over 0.04-0.15 s. A decoder must accept
those repeats and must not rely on the 200 ms period alone.

**The DBC bits MODE_BUTTON @22 and CUSTOM_BUTTON @44 never change on this car.** StarPilot's
`conditional_mode/manual.py` decodes those two bits for the first-generation EV6 and the Ioniq 6, and it already
excludes `KIA_EV6_2025` and `CCNC` cars. That fits this car using a different layout. (The DBC entries are 1-bit
Motorola signals, which point at the same physical bits as LE 22 and 44, so this is not a bit-numbering mix-up.)

Use of each slot over all 818 segments:

| slot | presses | segments / routes | parked share | pattern | candidate meaning | conf |
|---|---|---|---|---|---|---|
| 26:2 | 183 | 46 segs / 11 routes | 37 % | bursts of presses 0.7-2 s apart, parked and at speed (up to 32 m/s) | rocker A, direction 1: **seek/track next** (the most used, see below) | med (button exists: high) |
| 28:2 | 24 | 9 segs / 6 routes | 42 % | often right after a series of 26 presses (route Y seg 3: 14× slot 26 at t=2.7-19.4, then 7× slot 28 at t=19.9-23.5); quick runs 0.2 s apart | rocker A, direction 2: **seek/track previous** | med |
| 24:2 | 4 | 4 segs / 2 routes | 0 % | each press **toggles 0x60d bit 22** within 0.2-1 s (4 of 4) | **mute** (or another toggle like audio on/off) | med |
| 34:2 | 15 | 5 segs / routes M, AA | 93 % | parked sessions only | rocker B, direction 1 (volume up/down are likely; volume is perhaps mostly set with the console knob) | low |
| 38:2 | 7 | 5 segs / routes K-AA | 86 % | parked; one 1.97 s hold (08-0 t=27.65) | rocker B, direction 2, or a separate button | low |
| 30:2, 32:2, 36:2, bytes 5-7 | 0 | none | | never pressed in these logs | 44:2 is the custom star button (two parked presses, Dec 31). The rest are free: probably voice, phone and MODE | n/a |

Why 26 vs 28 reads as seek rather than volume: 183 against 24 is very lopsided. People turn the volume up and
down about equally over many drives, but skip tracks forward far more often than back. This is an inference
only; the experiment in section 6 settles it.

Nothing else on any bus reacts to slots 26, 28 or 34. The coincidence scan (`coin.py`) checked every bit of every
address, including the 50-100 Hz frames, in a -0.1 to +2.5 s window and found no field above chance. **So no
volume level, track change or play/pause state is visible on ECAN.**

Other wheel buttons that are already decoded: 0x1cf `CRUISE_BUTTONS` (bits 16:3 for +/-/cancel/gap, 19 ACC
main, 23 LDA, 25/27 paddles) is the right-hand cluster and is in carState.buttonEvents. The pulse scan of 0x1cf
found no other active bits.

Other pulse-like bits on bus 1 were checked and are **not** wheel buttons. They cluster with gear changes, brake
or start-up (0x392/0x414, 0x3d1/0x444/0x425/0x445, 0x2f6/0x2f9/0x393/0x403, 0x2e0/0x418/0x422/0x435), or they are
2-4 bit states (0x2b4 bits 32-39 = 0x360 bits 112-119; 0x325/0x3b5; 0x382/0x380). 0x47f (DBC name
`HVAC_TOUCH_BUTTONS`) has only about 20 events, all in 5 routes. Its byte 3 (0xc0→0xd0/0xc4) does pulse, but
it does not line up with 0x448.

## 2. Media / audio state: 0x60d on bus 1 (1 Hz, 8 bytes)

Base payload `3f3f0d3b2030e70f`. Only two fields ever change:

| bits | values | when | reading | conf |
|---|---|---|---|---|
| 22 (byte 2, 0x0d→0x4d) | 1 = active | (a) toggled by every 0x448 slot-24 press (1c-14 t=12.1 on, 1c-16 t=14.7 off; 35-50 t=13.3 on, 35-52 t=57.7 off); (b) set for the first 2-20 s of many drives (seg 0) and then cleared, i.e. while the head unit boots; (c) set for all of route Q; (d) short 0.1-0.4 s blips when field 32:3 changes | **audio muted** | med |
| 32:3 (byte 4, 0x20→0x25) | 0 or 5 | two long episodes: route J seg 5 t=16 to seg 7 t=35 (about 2 min, moving), and route Z seg 0 t=32 to seg 15 t=26 (about 15 min, moving); bit 22 blips at the start and end of each | an audio mode or interruption (for example a hands-free phone call, a projection session, or a different source) | low |

So, from ECAN, openpilot can at best read "muted / not muted" and one extra mode flag. There is no source
name, play/pause state, volume level or track counter.

## 3. Text and metadata

ASCII, UTF-16LE and UTF-16BE runs were searched in every distinct payload of every address on all three buses
(`text.py`, results in `text_hits.txt`). After dropping random hits in the high-entropy radar frames, the only
real text is:

- **0x355** (bus 1, 5 Hz): a part number `DC44271F00` followed by the 17-character VIN (left out of this file).
  It is spread over several mux pages, 512 distinct payloads.
- **0x40c** (bus 1): constant `AYDE3221` (looks like a part or software ID).
- **0x4fa** (bus 1, 2 Hz): bytes 28-31 cycle through 4 pages that spell `…VC_1A_26_E0R8101…`, a 16-character
  version-like string, constant in every segment. This corrects the earlier "VIN" guess in HUD_FINDINGS: it is a
  software/map version, not a VIN.

**No track title, artist, station name, road name or any other media text exists on these buses**, and nothing
looks like album art (see section 4).

## 4. Verdict: graphics and bitmaps to the HUD and cluster

**Bitmaps never reach the buses the comma logs.** Evidence:

1. **Bandwidth.** Payload on bus 1 is 59.7-70.2 kB/s in every segment over 30 s long (median 60.2 kB/s), and it
   is almost all fixed-rate periodic frames. Album art alone (a 100×100 RGB565 picture is 20 kB) would show up as
   a clear burst. Only seven addresses ever run faster than 1.6× their median rate. Two of them, 0x4f2 and 0x41c
   (up to about 24 Hz), carry 8-byte state values, not data blocks. 0x4f2 looks charging/energy related.
2. **No transport protocol.** The only ISO-TP-shaped traffic (0x1N first frame, 0x3000 flow control,
   0x2N consecutive frames) is on 0x7xx, and all of it is openpilot's own diagnostic reads at start-up. No
   repeating multi-frame streams were found. The only multiplexed frames are 0x355 (VIN), 0x4fa (version
   string), 0x2dc (12 pages, constant within a drive) and the radar object lists on buses 0/2.
3. **No text.** See section 3. A head unit that pushed media metadata over CAN would leave readable strings.
4. **Nothing on ECAN reacts to a media press** apart from the mute bit.
5. **Navigation.** The earlier study (`hud/HUD_FINDINGS.md`) found no turn-by-turn or distance-to-turn field.
   Caveat: no logged drive is known to have had head-unit guidance running.

What the HUD and cluster *do* get over ECAN are **symbolic commands, not pictures**: ADAS sends 0x161/0x162
(`CCNC_0x161/0x162`: set speed, gap and lead graphics, lane view, speed-limit sign, icons, alerts), and the ccNC
draws them. Turn arrows, media info and album art are drawn inside the infotainment controller.

On the integrated-cockpit hypothesis: the CAN data neither confirms nor rules it out. Cluster-type frames
(0x4d8 `CLUSTER_INFO`) and head-unit frames (0x2d2 GPS, 0x371 time, 0x4fa version) all appear on ECAN only through
the gateway. They start and stop together, because the comma logs only while the car is on. So one unit and two
units look the same here. From platform knowledge, not log evidence: on the ccNC generation one controller drives
both the cluster and the centre screen, and the HUD is a separate projector fed by a video link (LVDS/GMSL-type)
from that controller. Either way, **getting HUD graphics would need a tap on that video link or on the head unit's
private bus, not on ECAN.**

## 5. Features that are feasible from what is visible

| feature | feasible? | how / limits |
|---|---|---|
| Use wheel media buttons for openpilot functions | **yes**, read-only | Read 0x448 on bus 1 (slots 24-38). Handle the repeated event frames and detect release. Every press **still does its normal media action**. openpilot cannot block it, because the head unit gets the button through the gateway, not through the comma. Best choices are the buttons that are never used (slots 30/32/36, probably voice, phone, mode, star), or long presses, or double presses. The current StarPilot MODE/CUSTOM decoder (bits 22/44) does not work on this car. A new layout entry is needed once slots are confirmed. |
| Show openpilot information on the HUD | **partly**, through the existing symbolic fields | Only what 0x161/0x162 can express: set speed, gap and lead car, lane lines, speed-limit sign, the HDA/LFA/NAV icons and alert codes, which the long-mode emulation already sends. See HUD_FINDINGS section 2 for the gaps (SPEEDLIMIT relay, LEAD_DISTANCE, TARGET). Free-form text, arrows or pictures are not possible from CAN. |
| Turn-by-turn on the HUD from openpilot nav | uncertain | Only if a nav field exists in 0x161/0x162 (`NAV_ICON` and similar, never set in these logs) or in a head-unit frame we have not seen active. Needs the nav-guidance experiment below. |
| Read media metadata or album art | **no** | Not on ECAN. Would need the head unit's own bus, or a phone/Bluetooth (AVRCP) source on the comma side. |
| Read volume or play/pause | **no** (mute: yes, medium confidence) | 0x60d bit 22 = muted. |

## 6. Experiment plan (one parked session, about 15 minutes, car on, comma logging)

Before you start, write down the wall-clock time and read it aloud at the start so the video can be synced, or
press the horn (or turn the hazards on and off) as a marker that shows up on CAN. Keep a phone video of the wheel,
the cluster and the HUD (the HUD can be seen from the driver's seat). Write down the time of each step to within
about 2 s. Leave about 3 s between presses.

1. **Every wheel button, one at a time, in a fixed order**: each one pressed 3 times briefly, then held once for
   about 3 s. Order: volume up, volume down, seek/track next, seek/track previous, mute, MODE, voice, phone/call,
   star (custom), then any other left-spoke button. Also do the right spoke (cruise +/-, cancel, gap, LFA, ACC
   main) as a check against 0x1cf. Expected result: each button maps to one 0x448 slot.
2. **Star button reassigned**: in the head-unit settings, change what the star button does (for example to
   "mute", then to "favourites"). Press it again to see whether its CAN bit depends on the assigned action.
3. **Media state**: play, pause and resume (from the touchscreen and from the wheel); change source radio → BT →
   USB → projection (CarPlay/AA); turn the volume from 0 to max with the console knob, then with the wheel; mute
   and unmute both ways. Watch whether 0x60d bit 22 and 32:3 follow, and whether anything else moves.
4. **Phone call**: start and end a hands-free call. This checks whether 0x60d 32:3 = 5 means "call active".
5. **Nav guidance**: start head-unit navigation to a nearby address. A drive with several turns is best (or use
   the route simulation if the head unit has one). Write down each turn arrow on the HUD and its time. Then run
   `hud/countdown.py` and `index/canq.py coincide` on those times.
6. **HUD on/off and brightness or content changes** in the head-unit menu. If nothing appears on ECAN, that
   supports the internal control/video path.

Analysis afterwards: `python -I events.py 1 0x448 24:2,26:2,28:2,30:2,32:2,34:2,36:2,38:2,40:8,48:8,56:8 50`
gives the timeline of every press. Then `python -I coin.py 1 0x448 <slot>:2 -0.2 3 rise 120` checks what reacts
to each slot, and `python -I events.py 1 0x60d 22:1,32:3 50` shows the audio-status timeline.

## Files

- `MEDIA_HUD.md`: this report.
- `inv.py` → `inventory.txt`/`.json`: per-address count, segments, rate, lengths, varying bytes, distinct payloads.
- `bits.py` → `bits_bus{0,1,2}*.json`: per-bit transition and pulse statistics (`bits_bus1_12.json` is the >12 Hz frames).
- `btn.py`, `show.py`, `dump.py`: payload variants, most common payloads, raw frames.
- `events.py`: press/episode extraction for a field (count, duration, parked vs moving, routes, timeline).
- `coin.py`: which bits change within a window after a field's events, against chance (all buses, rate cap optional).
- `gtco.py`: checks candidate bits against carState changes (gear, brake, doors and so on).
- `text.py` → `text_hits.txt`: ASCII/UTF-16 search over all distinct payloads.
- `coin_out/`: coincidence results for the other pulse-like bits that were ruled out.
