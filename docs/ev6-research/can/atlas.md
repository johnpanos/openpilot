# EV6 HDA II CAN atlas

411 addresses seen in 818 segments. Status counts: unknown 162, partial 141, static 69, diagnostic 15, decoded 15, named_only 9.

Built from per-address fact sheets (atlas/facts) by four annotators, then merged by atlas/merge.py. Confidence is per field; the evidence column cites report lines, scan correlations or checks.


## Bus 0: ACAN (ADAS-private)

| addr | name | status | Hz | stock/long segs | summary |
|---|---|---|---|---|---|
| 0x100 | ACCELERATOR_BRAKE_ALT (opendbc name); README decode is the working one | partial | 90.46 | 129/22 | 24-byte ACAN heartbeat at about 90-100 Hz carrying yaw rate, steering angle, vehicle speed, gear and cruise-engaged state. The README decode covers most of it. Its DBC has BRAKE_PRESSED and ACCELERATOR_PEDAL_PRESSED, but |
| 0x110 | LKAS_ALT | partial | 62.38 | 11/22 | Camera LKAS status and torque-request frame on the ADAS-private ACAN bus, 32 bytes at about 62 Hz. The DBC layout gives the LKA state bits, the steering torque request and toi fault flags. STATIC_STARTUP.md:94 says its a |
| 0x165 | [SPAS1? length mismatch] | partial | 31.19 | 11/22 | 16-byte ADAS-private status frame. Bytes 3 and 7 switch from 0x02 to 0x1B and 0x07 only in the camera-fault startup routes. The DBC SPAS1 entry has only unnamed signals. |
| 0x230 | [ACAN 0x230 16-byte status] | unknown | 20.79 | 11/22 | Unnamed 16-byte ADAS-private frame at about 21 Hz. Bytes 3, 6 and 7 vary, the rest is near constant apart from integrity bytes. |
| 0x235 | [ACAN_0x235_unnamed] | unknown | 20.79 | 11/22 | Unnamed 32-byte ACAN frame at about 21 Hz on the ADAS-private bus. Most data bytes change, unlike the nearby 0x23a/0x23d frames. It has no DBC entry, no report mention and no scan correlation. |
| 0x236 | [ACAN 0x236 32-byte block] | unknown | 20.79 | 11/22 | Unnamed 32-byte ADAS-private frame at about 21 Hz with many varying bytes (4-23), so it looks like a data block (object or map data) rather than a status frame. Bytes 0-2 are integrity fields. |
| 0x237 | [ACAN 0x237, no DBC] | unknown | 20.79 | 11/22 | 32-byte ADAS-private ACAN frame at about 21 Hz with no DBC entry and no report mention. Most content bytes vary, but no field has been mapped. |
| 0x238 | [ACAN 0x238, no DBC] | unknown | 20.79 | 11/22 | 32-byte ADAS-private ACAN frame at about 21 Hz, same family as 0x237. Byte 3 takes two values (00, 23); the rest is not mapped. |
| 0x239 | [ACAN 0x239 32-byte block] | unknown | 20.79 | 11/22 | Unnamed 32-byte ADAS-private frame at about 21 Hz, many varying bytes (4-23), block-like. Bytes 0-2 are integrity fields. |
| 0x23a | [ACAN_0x23a_unnamed] | unknown | 20.79 | 11/22 | Unnamed 32-byte ACAN frame at about 21 Hz. Data bytes change often, and its bytes 8-23 carry the constant block also seen in 0x235, 0x23d, 0x23f, 0x243 and 0x248. No DBC, report or scan evidence. |
| 0x23b | [unnamed ACAN 0x23b] | unknown | 20.79 | 11/22 | 32-byte ACAN frame at about 21 Hz with heavy payload change (about 243 changes per minute). No DBC name and no report mention. Its example tails share a constant block (80f303 00e803 08f4f13f3a011894 31) with 0x23c, 0x24 |
| 0x23c | [unnamed ACAN 0x23c] | unknown | 20.79 | 11/22 | 32-byte ACAN frame at about 21 Hz, heavy payload change (about 190 changes per minute), no DBC name or report mention. Same constant tail block as 0x23b in the examples. |
| 0x23d | [ACAN_0x23d_unnamed] | unknown | 20.79 | 11/22 | Unnamed 32-byte ACAN frame at about 21 Hz. Data bytes change at a moderate rate (about 110 payload changes per minute). No DBC, report or scan evidence. |
| 0x23e | [ACAN 0x23e 32-byte slow block] | unknown | 20.79 | 11/22 | Unnamed 32-byte ADAS-private frame at about 21 Hz. Most data bytes change rarely (about 40 changes per minute across the whole frame), so the content is mostly stable. Bytes 0-2 are integrity fields. |
| 0x23f | [ACAN_0x23f_unnamed] | unknown | 20.79 | 11/22 | Unnamed 32-byte ACAN frame at about 21 Hz that is almost constant. Only about 5 payload changes per minute, all in low-flip bytes 4-22. No DBC, report or scan evidence. |
| 0x240 | [RADAR_0x240? length mismatch] | named_only | 20.79 | 11/22 | ADAS-private 32-byte frame at about 21 Hz. Its name RADAR_0x240 comes from the Hyundai common DBC with no signal list. Payload is almost constant (about 1.4 changes per minute), with integrity bytes 0-2 varying. |
| 0x241 | [unnamed ACAN 0x241] | unknown | 20.79 | 11/22 | 32-byte ACAN frame at about 21 Hz. Bytes 4-22 take only a few values each (2-9 distinct), so the payload is mostly enumerated state. No DBC name, no report mention. |
| 0x242 | [unnamed ACAN 0x242] | static | 20.79 | 11/22 | 32-byte ACAN frame whose payload is constant apart from the integrity bytes. Its example tail matches the shared constant block of the 0x23x family. |
| 0x243 | [ACAN_0x243_static] | static | 20.79 | 11/22 | 32-byte ACAN frame at about 21 Hz whose data bytes never change in this sample (0 payload changes per minute). Only integrity bytes 0-2 change, so the message carries no varying data here. |
| 0x244 | [ACAN 0x244 static] | static | 20.79 | 11/22 | 32-byte ADAS-private frame at about 21 Hz. Only the integrity bytes 0-2 change, so the payload is static. |
| 0x245 | [ACAN 0x245, static content] | static | 20.79 | 11/22 | 32-byte ACAN frame whose only varying bytes are the integrity bytes 0-2. The other 29 bytes are constant across the log. |
| 0x246 | [ACAN 0x246, static content] | static | 20.79 | 11/22 | 32-byte ACAN frame whose only varying bytes are the integrity bytes 0-2; the other bytes are constant. |
| 0x247 | [ACAN 0x247 static] | static | 20.79 | 11/22 | 32-byte ADAS-private frame at about 21 Hz. Only the integrity bytes 0-2 change, so the payload is static. |
| 0x248 | [ACAN_0x248_static] | static | 20.79 | 11/22 | 32-byte ACAN frame at about 21 Hz whose data bytes never change in this sample (0 payload changes per minute). Only integrity bytes 0-2 change. |
| 0x360 | [ACAN 0x360 32-byte status] | unknown | 12.47 | 11/22 | Unnamed 32-byte ADAS-private frame at about 12.5 Hz. Some bytes (3, 5, 8, 12, 16, 20, 24, 28) change, but there is no DBC and no report line for this bus. Bytes 0-2 are integrity fields. |
| 0x361 | [ACAN 0x361, no DBC] | unknown | 12.48 | 11/22 | 32-byte ACAN frame at about 12.5 Hz with no DBC name. Several bytes take only a few values that step by one (for example bytes 4, 6, 9, 18, 22, 26, 30). That may be counters or enumerations, but this is unverified. |
| 0x362 | CAM_0x362 | partial | 12.48 | 11/22 | Front-camera lane-line frame (DBC CAM_0x362). Two 2-bit lane-line fields are defined; most other bytes are named BYTE3..BYTE31 in the DBC and not mapped. Report STATIC_STARTUP.md:93 says openpilot spoofed 0x362 on ACAN i |
| 0x363 | [ACAN 0x363, no DBC] | unknown | 12.47 | 11/22 | 32-byte ACAN frame at about 12.5 Hz with no DBC entry. Bytes 12/14 and 13/15 have matching cardinality and flip rates, which may be 16-bit pairs; unverified. |
| 0x364 | [ACAN 0x364 32-byte status] | unknown | 12.48 | 11/22 | Unnamed 32-byte ADAS-private frame at about 12.5 Hz with moderate change in several bytes. Bytes 0-2 are integrity fields. |
| 0x365 | [unnamed ACAN 0x365] | static | 12.47 | 11/22 | 32-byte ACAN frame at about 12 Hz, constant apart from the integrity bytes. No DBC name or report mention. |
| 0x366 | [unnamed ACAN 0x366] | static | 12.48 | 11/22 | 32-byte ACAN frame at about 12 Hz, constant apart from the integrity bytes. Sibling of 0x365 with the same constant tail. |
| 0x380 | ADAS_0x380 (opendbc, STOP_SIGN) | partial | 12.47 | 11/22 | 24-byte ACAN frame at about 12.5 Hz that is almost constant. The only varying data byte is byte 10, which is 00 most of the time and 08 or 13 at rare moments. The DBC names a STOP_SIGN bit in it. Its bits are used in the |
| 0x395 | [ACAN 0x395 speed-correlated status] | partial | 19.97 | 129/607 | 32-byte ADAS-private status frame at about 20 Hz. Bytes 6-7 carry a speed-like value. Bytes 0-2 are integrity fields. |
| 0x3a0 | [ACAN 0x3a0 32-byte status] | unknown | 19.97 | 129/607 | Unnamed 32-byte ADAS-private status frame at about 20 Hz. Many bytes vary, MEDIA_HUD.md:10 says bus 0 and bus 2 each carry a 0x3a0 copy. Bytes 0-2 are integrity fields. |
| 0x3a5 | RADAR_TRACK_3a5 (MRR35 radar track) | partial | 19.97 | 129/607 | 24-byte MRR35 radar track frame at about 20 Hz, one of the 0x3a5-0x3c4 track frames. It holds one track's long and lateral distance, relative speed, relative acceleration and state, with a 16-bit checksum and 8-bit count |
| 0x3a6 | RADAR_TRACK_3a6 (MRR35 radar track) | partial | 19.97 | 129/607 | 24-byte MRR35 radar track frame at about 20 Hz, the second track slot after 0x3a5. Same signal template as 0x3a5, carrying one track's distances, relative speed and acceleration. Bit layout is from the DBC, not verified. |
| 0x3a7 | RADAR_TRACK_935 | partial | 19.97 | 129/607 | MRR35 front-radar object track frame (24 bytes). Bytes 0-2 are checksum and counter (integrity, not analysed). Remaining layout follows the MRR35 DBC. Track slot 935 on this bus. |
| 0x3a8 | RADAR_TRACK_3a8 | partial | 19.97 | 129/607 | MRR35-format radar track frame (RADAR_TRACK_3a8) on ACAN bus 0, about 19.97 Hz, 24 bytes. Layout is taken from the MRR35 DBC; the same layout is used by all 32 RADAR_TRACK messages in hyundai_mrr35_radar.dbc. No scan or  |
| 0x3a9 | RADAR_TRACK_3a9 | partial | 19.97 | 129/607 | MRR35-format radar track frame (RADAR_TRACK_3a9) on ACAN bus 0, about 19.97 Hz, 24 bytes. Layout is taken from the MRR35 DBC; the same layout is used by all 32 RADAR_TRACK messages in hyundai_mrr35_radar.dbc. No scan or  |
| 0x3aa | RADAR_TRACK_938 | partial | 19.97 | 129/607 | MRR35 front-radar object track frame (24 bytes). Bytes 0-2 are checksum and counter (integrity, not analysed). Remaining layout follows the MRR35 DBC. Track slot 938 on this bus. |
| 0x3ab | RADAR_TRACK_3ab (MRR35 radar track) | partial | 19.97 | 129/607 | 24-byte MRR35 radar track frame at about 20 Hz, track slot 0x3ab, same DBC template as 0x3a5. Data bytes change often, so it carries a live track. |
| 0x3ac | RADAR_TRACK_3ac | partial | 19.97 | 129/607 | 24-byte MRR35-format track slot (one of the 32 slots 0x3a5-0x3c4) carrying one radar track: state, longitudinal and lateral distance, relative speed and acceleration, per the DBC layout. The layout comes from the DBC fil |
| 0x3ad | RADAR_TRACK_3ad | partial | 19.97 | 129/607 | 24-byte MRR35-format track slot (one of the 32 slots 0x3a5-0x3c4) carrying one radar track: state, longitudinal and lateral distance, relative speed and acceleration, per the DBC layout. The layout comes from the DBC fil |
| 0x3ae | RADAR_TRACK_3ae (MRR35 radar track) | partial | 19.97 | 129/607 | 24-byte MRR35 radar track frame at about 20 Hz, track slot 0x3ae, same DBC template as 0x3a5. Data bytes change often. |
| 0x3af | RADAR_TRACK_943 | partial | 19.97 | 129/607 | MRR35 front-radar object track frame (24 bytes). Bytes 0-2 are checksum and counter (integrity, not analysed). Remaining layout follows the MRR35 DBC. Track slot 943 on this bus. |
| 0x3b0 | RADAR_TRACK_3b0 | partial | 19.97 | 129/607 | MRR35-format radar track frame (RADAR_TRACK_3b0) on ACAN bus 0, about 19.97 Hz, 24 bytes. Layout is taken from the MRR35 DBC; the same layout is used by all 32 RADAR_TRACK messages in hyundai_mrr35_radar.dbc. No scan or  |
| 0x3b1 | RADAR_TRACK_3b1 | partial | 19.97 | 129/607 | MRR35-format radar track frame (RADAR_TRACK_3b1) on ACAN bus 0, about 19.97 Hz, 24 bytes. Layout is taken from the MRR35 DBC; the same layout is used by all 32 RADAR_TRACK messages in hyundai_mrr35_radar.dbc. No scan or  |
| 0x3b2 | RADAR_TRACK_946 | partial | 19.97 | 129/607 | MRR35 front-radar object track frame (24 bytes). Bytes 0-2 are checksum and counter (integrity, not analysed). Remaining layout follows the MRR35 DBC. Track slot 946 on this bus. |
| 0x3b3 | RADAR_TRACK_3b3 (MRR35 radar track) | partial | 19.97 | 129/607 | 24-byte MRR35 radar track frame at about 20 Hz, track slot 0x3b3, same DBC template as 0x3a5. Data bytes change often. |
| 0x3b4 | RADAR_TRACK_3b4 | partial | 19.97 | 129/607 | 24-byte MRR35-format track slot (one of the 32 slots 0x3a5-0x3c4) carrying one radar track: state, longitudinal and lateral distance, relative speed and acceleration, per the DBC layout. The layout comes from the DBC fil |
| 0x3b5 | RADAR_TRACK_949 | partial | 19.97 | 129/607 | MRR35 front-radar object track frame (24 bytes). Bytes 0-2 are checksum and counter (integrity, not analysed). Remaining layout follows the MRR35 DBC. Track slot 949 on this bus. |
| 0x3b6 | RADAR_TRACK_3b6 | partial | 19.97 | 129/607 | 24-byte MRR35-format track slot (one of the 32 slots 0x3a5-0x3c4) carrying one radar track: state, longitudinal and lateral distance, relative speed and acceleration, per the DBC layout. The layout comes from the DBC fil |
| 0x3b7 | RADAR_TRACK_3b7 (MRR35 radar track) | partial | 19.97 | 129/607 | 24-byte MRR35 radar track frame at about 20 Hz, track slot 0x3b7, same DBC template as 0x3a5. Data bytes change often. |
| 0x3b8 | RADAR_TRACK_952 | partial | 19.97 | 129/607 | MRR35 front-radar object track frame (24 bytes). Bytes 0-2 are checksum and counter (integrity, not analysed). Remaining layout follows the MRR35 DBC. Track slot 952 on this bus. |
| 0x3b9 | RADAR_TRACK_3b9 | partial | 19.97 | 129/607 | MRR35-format radar track frame (RADAR_TRACK_3b9) on ACAN bus 0, about 19.97 Hz, 24 bytes. Layout is taken from the MRR35 DBC; the same layout is used by all 32 RADAR_TRACK messages in hyundai_mrr35_radar.dbc. No scan or  |
| 0x3ba | RADAR_TRACK_3ba | partial | 19.97 | 129/607 | MRR35-format radar track frame (RADAR_TRACK_3ba) on ACAN bus 0, about 19.97 Hz, 24 bytes. Layout is taken from the MRR35 DBC; the same layout is used by all 32 RADAR_TRACK messages in hyundai_mrr35_radar.dbc. No scan or  |
| 0x3bb | RADAR_TRACK_955 | partial | 19.97 | 129/607 | MRR35 front-radar object track frame (24 bytes). Bytes 0-2 are checksum and counter (integrity, not analysed). Remaining layout follows the MRR35 DBC. Track slot 955 on this bus. |
| 0x3bc | RADAR_TRACK_3bc (MRR35 radar track) | partial | 19.97 | 129/607 | 24-byte MRR35 radar track frame at about 20 Hz, track slot 0x3bc, same DBC template as 0x3a5. Data bytes change often. |
| 0x3bd | RADAR_TRACK_3bd | partial | 19.97 | 129/607 | 24-byte MRR35-format track slot (one of the 32 slots 0x3a5-0x3c4) carrying one radar track: state, longitudinal and lateral distance, relative speed and acceleration, per the DBC layout. The layout comes from the DBC fil |
| 0x3be | RADAR_TRACK_3be | partial | 19.97 | 129/607 | 24-byte MRR35-format track slot (one of the 32 slots 0x3a5-0x3c4) carrying one radar track: state, longitudinal and lateral distance, relative speed and acceleration, per the DBC layout. The layout comes from the DBC fil |
| 0x3bf | RADAR_TRACK_3bf (MRR35 radar track) | partial | 19.97 | 129/607 | 24-byte MRR35 radar track frame at about 20 Hz, track slot 0x3bf, same DBC template as 0x3a5. Data bytes change often. |
| 0x3c0 | RADAR_TRACK_960 | partial | 19.97 | 129/607 | MRR35 front-radar object track frame (24 bytes). Bytes 0-2 are checksum and counter (integrity, not analysed). Remaining layout follows the MRR35 DBC. Track slot 960 on this bus. |
| 0x3c1 | RADAR_TRACK_3c1 | partial | 19.97 | 129/607 | MRR35-format radar track frame (RADAR_TRACK_3c1) on ACAN bus 0, about 19.97 Hz, 24 bytes. Layout is taken from the MRR35 DBC; the same layout is used by all 32 RADAR_TRACK messages in hyundai_mrr35_radar.dbc. No scan or  |
| 0x3c2 | RADAR_TRACK_3c2 | partial | 19.97 | 129/607 | MRR35-format radar track frame (RADAR_TRACK_3c2) on ACAN bus 0, about 19.97 Hz, 24 bytes. Layout is taken from the MRR35 DBC; the same layout is used by all 32 RADAR_TRACK messages in hyundai_mrr35_radar.dbc. No scan or  |
| 0x3c3 | RADAR_TRACK_963 | partial | 19.97 | 129/607 | MRR35 front-radar object track frame (24 bytes). Bytes 0-2 are checksum and counter (integrity, not analysed). Remaining layout follows the MRR35 DBC. Track slot 963 on this bus. |
| 0x3c4 | RADAR_TRACK_3c4 | partial | 19.97 | 129/607 | MRR35-format radar track frame (RADAR_TRACK_3c4) on ACAN bus 0, about 19.97 Hz, 24 bytes. Layout is taken from the MRR35 DBC; the same layout is used by all 32 RADAR_TRACK messages in hyundai_mrr35_radar.dbc. No scan or  |
| 0x3d0 | [unnamed ACAN 0x3d0] | static | 19.97 | 129/607 | 32-byte ACAN status frame at about 20 Hz. The payload is constant apart from the integrity bytes in these logs. Listed in README.md:19 with 0x3d1-0x3d4 and 0x500 as an unattributed status frame. |
| 0x3d1 | [unnamed ACAN 0x3d1] | static | 19.97 | 129/607 | 32-byte ACAN frame at about 20 Hz, constant apart from the integrity bytes. The READY power-state byte the report reads from 0x3D1 (byte 3, bits 24:2) is on bus 1, not here: the table is headed "all bus 1" at STATIC_STAR |
| 0x3d2 | [ACAN_0x3d2_status] | static | 19.97 | 129/607 | 32-byte frame at about 20 Hz, outside the 0x3a5-0x3c4 track range. Only integrity bytes 0-2 change; the data bytes are zero in every sample (0 payload changes per minute). README classes it as a status frame. |
| 0x3d3 | [ACAN 0x3d3 static] | static | 19.97 | 129/607 | 32-byte ADAS-private status frame at about 20 Hz. Only the integrity bytes 0-2 change, so the payload is static apart from those. |
| 0x3d4 | [ACAN 0x3d4, static content] | static | 19.97 | 129/607 | 32-byte ACAN frame at about 20 Hz whose only varying bytes are the integrity bytes 0-2. The rest is constant. README.md:19 lists 0x3d4 as a status frame with no sender attributed. |
| 0x500 | [ACAN_STATUS_0x500] | partial | 4.52 | 129/22 | 16-byte ACAN frame, about 5 Hz. Byte 3 carries vehicle speed as an integer in m/s; the other bytes are zero apart from the integrity bytes 0-2. |
| 0x7d8 | [ACAN 0x7d8 diagnostic response] | diagnostic | 0.02 | 6/1 | Rare 8-byte ISO-TP style diagnostic response on the ADAS-private ACAN bus, only 7 frames in total. STATIC_STARTUP.md:86 shows openpilot sends 19 02 0D to 0x7D0, so this is the matching reply address. |

## Bus 1: ECAN (main)

| addr | name | status | Hz | stock/long segs | summary |
|---|---|---|---|---|---|
| 0x000 | [unnamed 0x000 wake/shutdown frame] | partial | 0.08 | 10/43 | 8-byte frame seen only 262 times, mostly at wake-up or shutdown (MEDIA_HUD.md:15). The scan finds one bit in byte 1 that tracks doorOpen, on a very small sample. |
| 0x035 | ACCELERATOR | decoded | 99.88 | 129/607 | Accelerator and drive-state frame at 100 Hz, 32 bytes. READY is bit 30 (byte 3, mask 0x40), verified in STATIC_STARTUP.md:23 and used for start-up. Bytes 0-2 are integrity fields. |
| 0x04a | IMU_01_10ms | partial | 99.88 | 129/607 | 32-byte IMU frame at about 100 Hz with yaw and acceleration signal-status fields named in the DBC. The value bytes for yaw and acceleration are not mapped here. |
| 0x055 | [ECAN_0x55_adasis_candidate] | unknown | 1.99 | 129/607 | Unnamed 32-byte ECAN-main frame at 2 Hz with about 33 payload changes per minute. HUD_FINDINGS.md:85 lists it as an ADASIS-like map-data candidate (slow, many distinct values, not decoded). Bytes 8 and 10 take the full r |
| 0x060 | ESP_STATUS | partial | 99.88 | 129/607 | 32-byte ESP frame at about 100 Hz carrying brake pressure and the brake-pressed flag. LONG_COMMANDS.md:89 reports the hydraulic pressure in 0x060 rises to about 310 in standstill holds and stays 0 while moving. |
| 0x065 | BRAKE | partial | 99.88 | 129/607 | 32-byte brake frame at about 100 Hz. The DBC names a brake-position value and a brake-pressed flag. The scan finds the reverse-gear bit and a speed field in the last bytes. |
| 0x06f | [ECAN_0x06f_unnamed_100hz] | unknown | 99.88 | 129/607 | Unnamed 8-byte ECAN-main frame at 100 Hz, about 4.7 million frames in the corpus. Bytes 0-2 change on every frame, a pattern that fits a checksum and counter, but on an 8-byte frame this is not confirmed. Bytes 3-7 are a |
| 0x08b | [ECAN 0x08b, no DBC] | unknown | 4.99 | 129/607 | 8-byte ECAN frame at about 5 Hz. Bytes 0-1 vary fully, but the scan lists them as likely integrity bytes, so they are not analysed. Byte 2 takes 0x00 or 0x40 rarely. |
| 0x090 | [unnamed 0x090] | unknown | 9.99 | 129/607 | 32-byte frame at 10 Hz, about 106 payload changes per minute. Bytes 0-2 are integrity fields; byte 3 takes 256 values and bytes 5, 8, 9, 12 vary. No report mention or scan correlation. |
| 0x0a0 | WHEEL_SPEEDS | partial | 99.88 | 129/607 | 24-byte wheel-speed frame at about 100 Hz. The DBC names four 14-bit wheel speeds and four moving flags. The scan finds vehicle-speed and GPS-speed correlations inside the wheel-speed fields. opendbc uses this message. |
| 0x0c0 | [ECAN 0x0c0 static] | static | 4.98 | 129/607 | 32-byte frame at about 5 Hz with no varying bytes in the fact sheet, so static. |
| 0x0c7 | [ECAN_0xc7_wake_shutdown] | unknown | 0.1 | 1/5 | 8-byte ECAN-main frame at about 0.1 Hz (36 frames). Bytes 2, 3 and 4 change rarely. MEDIA_HUD.md:15 lists 0xc7 among frames seen only at wake-up or shutdown. |
| 0x0cb | LFA_ALT | partial | 90.46 | 129/22 | LFA_ALT steering-angle request frame from the ADAS ECU, about 90 Hz in this key (the report quotes 100 Hz, DRIVING_FINDINGS.md:6). openpilot replaces the ECAN 0xCB with its own sent copy (bus 129, not in this key). The D |
| 0x0cc | [ECAN_0xcc_static] | static | 2.0 | 129/607 | 8-byte ECAN-main frame at 2 Hz with an all-zero payload in every sample (0 payload changes per minute). It is not 0xCB, which is one of the replaced ECAN frames. |
| 0x0d2 | [unnamed 0x0d2] | unknown | 4.99 | 129/607 | 8-byte frame at 5 Hz. Bytes 0 and 1 each take 10 values, with almost no change over the drive. No DBC name, report mention or scan correlation. |
| 0x0ea | MDPS (opendbc name) | partial | 99.88 | 129/607 | 24-byte MDPS status frame at 100 Hz, with the motor-driven steering state: ADAS Lv2 active state, the fault signal, the output torque and the steering angle. The report LAT_COMMANDS.md section 2 gives the state and fault |
| 0x0f5 | [POWER_READY_STATE_0x0F5] (proposed; no DBC name) | partial | 99.88 | 129/607 | 32-byte ECAN-main frame at 100 Hz. Bits 192:2 are the car's power state, with 3 = READY. The report cross-checks it against 0x035 bit 30 on 234k samples. Its other bytes are not decoded and several of them vary. |
| 0x0ff | [unnamed 0x0ff] | unknown | 4.99 | 129/607 | 8-byte frame at 5 Hz. Bytes 0 and 1 take 14-15 values each, and byte 4 is 0x00 or 0x05 with rare change. The address-matched rows in LONG_COMMANDS.md (bits 47-55, 96-103) describe 0x1A0 SCC_CONTROL, not this frame. |
| 0x10a | [VEHICLE_SPEED_0x10A] (proposed; no DBC name) | partial | 99.88 | 129/607 | 32-byte ECAN-main frame at 100 Hz. A 10-bit signed field at bit 29 tracks vehicle speed (scan r=0.996 against vEgo, 0.990 against GPS speed). Byte 7 bit 2 (bit 58) flips at the READY transition (STATIC_STARTUP.md:117), a |
| 0x11a | FR_CMR_01_10ms (opendbc name, front camera) | partial | 99.77 | 129/607 | 16-byte front-camera frame at 100 Hz with HBA (automatic high-beam or braking assist) status and FCA equipment fields in the DBC. Only the integrity bytes and rare changes in bytes 3, 5, 6 and 7 are seen in the data. |
| 0x123 | [ECAN 0x123 wake/shutdown] | unknown | 0.22 | 2/15 | 8-byte frame seen 220 times at about 0.2 Hz, only at wake-up or shutdown per MEDIA_HUD.md:15. Bytes 0-2 vary. |
| 0x125 | STEERING_SENSORS | decoded | 99.42 | 129/607 | Steering angle and rate frame on the main ECAN at about 99 Hz, 16 bytes. The DBC names STEERING_ANGLE and STEERING_RATE, and openpilot already uses it (opdbc). Bytes 0-2 are integrity fields. |
| 0x12a | LFA | partial | 90.46 | 129/22 | 16-byte LFA status frame at about 90 Hz, among the 14 frames openpilot replaces. It carries the lane-keep system state, the steering-wheel lamp request, the LFA-off flag and the fault warning. The report marks the copy a |
| 0x130 | GEAR_SHIFTER (opendbc name) | partial | 99.88 | 129/607 | 16-byte gear-selector frame at 100 Hz with a checksum and counter, a park-button field, a knob-position field and a 3-bit gear field. Scan correlations tie the gear field's bits to P, R and D. It changes about once a min |
| 0x145 | [ECAN 0x145 50 Hz 32-byte block] | unknown | 49.94 | 129/607 | 32-byte frame at about 50 Hz. Byte 13 has 256 values and changes often, and bytes 21 and 27 take a few values. Bytes 0-2 are integrity fields. |
| 0x150 | [unnamed 0x150] | unknown | 9.96 | 129/607 | 32-byte frame at about 10 Hz with about 84 payload changes per minute. Bytes 0-2 are integrity fields. Bytes 21, 23, 25 and 27 take a few values each. No DBC name, report mention or scan correlation. |
| 0x15b | [unnamed 0x15b] | partial | 99.88 | 129/607 | 8-byte frame at about 100 Hz. The scan finds that the low two bits of byte 3 track the P gear. Bytes 0-2 change in almost every frame, and no DBC name or report mention exists. |
| 0x160 | ADRV_0x160 | partial | 45.23 | 129/22 | 16-byte ADAS frame on the main ECAN at about 45 Hz. The DBC names AEB_SETTING. HUD_FINDINGS.md:66 says it is static in stock except during route-06 faults, when bit 102 toggles. Openpilot replaces 0x160 (one of the 14). |
| 0x161 | CCNC_0x161 | decoded | 18.09 | 129/22 | ECAN 0x161, the cluster display frame from the ADAS ECU carrying set speed, target distance and the icon states. openpilot replaces it with its own sent copy (bus 129). Several fields are confirmed by the report; the res |
| 0x162 | CCNC_0x162 | decoded | 18.09 | 129/22 | Cluster-facing speed-limit and sign frame on the main ECAN at about 18 Hz, 32 bytes. HUD_FINDINGS.md:31-33 shows the speed limit and the sign bits are relayed from camera 0x1fa. Openpilot replaces 0x162 in its emulated s |
| 0x165 | SPAS1 (DBC name only) | named_only | 49.94 | 129/607 | 24-byte ECAN frame at about 50 Hz. The DBC names it SPAS1 (parking-assist node APRK) with two unnamed fields, which does not match the camera use in the report. The report's 0x165 camera status is on bus 2 (STATIC_STARTU |
| 0x16a | SPAS2 | partial | 49.94 | 129/607 | 32-byte frame at 50 Hz. The DBC names it SPAS2 with a 3-bit BLINKER_CONTROL field at bit 133. The scan finds a bit that tracks steerFaultTemporary, but the blinker mapping is not confirmed in the coincide check. |
| 0x170 | [unnamed 0x170] | unknown | 49.94 | 129/607 | 16-byte frame at 50 Hz, almost constant. Byte 8 switches between 0x4c and 0x4d, and bytes 13 and 15 take 0x00 or 0x04. No DBC name, report mention or scan correlation. |
| 0x175 | TCS (opendbc name; the report calls it ESC 0x175) | partial | 49.94 | 129/607 | 24-byte ESC frame at 50 Hz. It carries acceleration (aBasis), the ACC request and enable flags, and driver braking. The report confirms the ACC request bit (cruise enabled) and the start-up ACCEnable behaviour. Its DBC l |
| 0x180 | [ECAN 0x180, static content] | static | 49.95 | 129/607 | 8-byte ECAN frame at about 50 Hz. Only bytes 0-2 vary, and the scan lists those as integrity bytes. The DBC CAM_0x180 layout is 32 bytes, so it does not match this 8-byte frame and is not used. |
| 0x185 | CAM_0x185 | named_only | 49.95 | 129/607 | 8-byte camera-side frame at about 50 Hz. The DBC name CAM_0x185 exists in the Hyundai CAN-FD common DBC but has no signal list. Byte 0 takes 128 values and changes every frame, and bytes 1-2 are integrity fields by the s |
| 0x19a | [ECAN_0x19a_unnamed] | unknown | 99.87 | 129/607 | Unnamed 32-byte ECAN-main frame at 100 Hz that is almost constant (11 payload changes per minute). Bytes 0-2 are integrity; byte 10 (93 values) and bytes 19 and 24 change rarely. No DBC, report or scan evidence. |
| 0x1a0 | SCC_CONTROL | decoded | 45.23 | 129/22 | 32-byte SCC/ACC control frame at about 45 Hz (50 Hz in the report). It carries the lead-object distance and speed, ACC mode, set speed, distance setting and the desired acceleration. openpilot has to generate it (README. |
| 0x1aa | CRUISE_BUTTONS_ALT | partial | 49.95 | 129/607 | 16-byte cruise-button and speed frame on the main ECAN at about 50 Hz. Byte 6 tracks vehicle speed with r=0.998 in the scan. The DBC names the cruise button bits. Bytes 0-2 are integrity fields. |
| 0x1b0 | [ECAN_0x1b0_unnamed] | unknown | 49.94 | 129/607 | Unnamed 32-byte ECAN-main frame at 50 Hz with about 800 payload changes per minute. Bytes 11-25 change steadily and bytes 0-2 are integrity. No DBC, report or scan evidence. |
| 0x1b5 | FR_CMR_03_50ms | partial | 19.95 | 129/607 | 32-byte front-camera lane frame at about 20 Hz. The DBC names the left and right lane-line quality, departure, position, heading, curvature and curvature derivative. HUD_FINDINGS.md:61 proposes deriving LFA lane recognit |
| 0x1ba | ADAS_CMD_50_50ms | decoded | 18.09 | 129/22 | ADAS command frame on the main ECAN at about 18 Hz, 24 bytes. The blind-spot and BCW indicator bits drive the mirror lamps (HUD_FINDINGS.md:88). Bytes 0-1 (CRC) and 2 (counter) are integrity fields. This frame is one of  |
| 0x1cf | CRUISE_BUTTONS (opendbc name; decoded in the media report) | decoded | 49.93 | 129/607 | 8-byte ECAN-main frame at 50 Hz with the cruise-control buttons (+, -, cancel, gap), ACC main, LDA and the paddles. The report says it is already decoded and feeds carState.buttonEvents. Only bytes 0-2 change in the data |
| 0x1da | ADRV_0x1da (opendbc name) | static | 0.91 | 129/22 | 32-byte ADAS-ECU frame at about 1 Hz (one of the 14 PE-replaced ECAN frames). Only the integrity bytes 0-2 change, and the rest is constant (0 payload changes per minute). The reports say it is static in stock except dur |
| 0x1e0 | LFAHDA_CLUSTER | partial | 18.09 | 129/22 | 16-byte cluster icon frame at about 18 Hz, one of the 14 frames openpilot replaces. It carries the LFA and HDA icon state and the LFA/HDA fault indication. |
| 0x1e5 | BLINDSPOTS_FRONT_CORNER_1 | partial | 18.09 | 129/22 | 16-byte frame at about 18 Hz with a reverse and rear-state field. The report says the reverse state sits in bits 30:2 (2 while in reverse), while the DBC places REVERSING at bit 24. The two disagree, so the bit is not se |
| 0x1ea | ADRV_0x1ea (opendbc name) | partial | 18.09 | 129/22 | 32-byte ADAS-ECU frame at about 18 Hz, one of the 14 PE-replaced ECAN frames. Its fault bits go high in the report's ADAS-fault episode, and its only varying data bits are the fault group in bytes 3 and 4. |
| 0x1eb | [ECAN_0x1eb_wake_shutdown] | unknown | 0.33 | 1/0 | 8-byte ECAN-main frame at about 0.3 Hz (18 frames). Byte 3 takes four values (00, 02, 04, 0c). MEDIA_HUD.md:15 lists 0x1eb among frames seen only at wake-up or shutdown. |
| 0x1f0 | [ECAN_0x1f0_unnamed] | unknown | 19.98 | 129/607 | Unnamed 16-byte ECAN-main frame at 20 Hz with almost no change (0.2 payload changes per minute). Only bytes 0-2 (integrity) and rare changes in bytes 3, 4 and 6 are seen. A scan correlates bit 51 with gearP. |
| 0x1f5 | [unnamed 0x1f5] | unknown | 9.96 | 129/607 | 32-byte frame at about 10 Hz with many varying bytes. Bytes 0-2 are integrity fields. No DBC name, no report mention, no scan correlation. |
| 0x1fa | FR_CMR_02_100ms | partial | 9.98 | 129/607 | 32-byte ECAN frame at about 10 Hz from the front camera module, carrying traffic-sign information. The report traces the 0x162 speed limit to ISLW_SpdCluMainDis in this frame and the stop-sign value to ISLA_AddtnlSign. |
| 0x200 | ADRV_0x200 | partial | 18.09 | 129/22 | 8-byte ADAS frame at about 18 Hz, one of the 14 openpilot replaces. The DBC names only a checksum, counter and two SET_ME constants. The report maps several bits in bytes 3-5 to a forward safety and SCC fault that appear |
| 0x205 | [DRIVE_MODE_EV? length mismatch] | named_only | 9.99 | 129/607 | 24-byte frame at 10 Hz. The DBC names a single DRIVE_MODE byte at byte 3. Byte 3 takes the values 0x01, 0x02 and 0x05 in the logs, and no report or scan maps them to driving modes. |
| 0x20a | [seatbelt-status candidate 0x20a] | partial | 9.99 | 129/607 | 16-byte frame at 10 Hz. The scan finds that bit 38 anticorrelates with seatbeltUnlatched. No DBC name or report mention. |
| 0x216 | RADAR_0x216 | static | 5.0 | 129/607 | 32-byte frame at 5 Hz, constant apart from the integrity bytes. The DBC has the name RADAR_0x216 with no signals, and README.md:23 says this car does not send the MRR30 0x210-0x21f radar. |
| 0x225 | [unnamed 0x225] | unknown | 9.99 | 129/607 | 16-byte frame at 10 Hz. Byte 4 takes about 230 values and byte 9 takes 256, but only about 4 payload changes per minute. Bytes 5, 8, 13 switch between a few values. No DBC name, report mention or scan correlation. |
| 0x235 | [ECAN_0x235_unnamed] | unknown | 9.96 | 129/607 | Unnamed 32-byte ECAN-main frame at 10 Hz with about 130 payload changes per minute. Bytes 0-2 are integrity, bytes 13 and 18 change more, and bytes 4-12 change slowly. No DBC, report or scan evidence. Not the same frame  |
| 0x250 | [ECAN 0x250 24-byte] | unknown | 9.99 | 129/607 | 24-byte frame at 10 Hz. Byte 21 takes 164 values and changes often; bytes 22-23 are slower. Bytes 0-2 are integrity fields. |
| 0x255 | [ECAN_0x255_unnamed] | unknown | 9.99 | 129/607 | Unnamed 32-byte ECAN-main frame at 10 Hz with about 350 payload changes per minute. Bytes 6, 9, 11, 15, 17 and 28 change in a varying way. No DBC, report or scan evidence. |
| 0x25a | [unnamed 0x25a] | unknown | 9.96 | 129/607 | 32-byte frame at about 10 Hz with about 135 payload changes per minute, the most active in this group. No DBC name, report mention or scan correlation. Byte 24 switched from 0x0C to 0x0A and back at about 54 s in the can |
| 0x288 | [unnamed 0x288] | unknown | 4.98 | 129/607 | 8-byte frame at about 5 Hz. Bytes 0-2 change in every frame (128 to 256 values) while bytes 3-7 are nearly constant. No DBC name, report mention or scan correlation. |
| 0x28e | [unnamed 0x28e] | unknown | 1.67 | 129/607 | 24-byte slow frame at about 1.7 Hz. In the examples, the 4-byte words at bytes 4-19 decode as plausible float32 values in big-endian order (331.4, 331.5, 644.9, 473.0). The report lists the ADASIS-like candidates as unde |
| 0x29a | [ECAN_0x29a_unnamed] | unknown | 9.99 | 129/607 | Unnamed 8-byte ECAN-main frame at 10 Hz. Bytes 0-2 change on every frame and the rest is zero in the samples. It has no DBC, report or scan evidence. |
| 0x29b | [ECAN 0x29b, sparse] | unknown | 1.62 | 0/3 | 8-byte ECAN frame seen about 300 times, at wake-up or shutdown (MEDIA_HUD.md:15). Bytes 0-2 change, byte 3 takes three values. |
| 0x29e | [unnamed 0x29e] | unknown | 1.67 | 129/607 | 24-byte slow frame at about 1.7 Hz, sibling of 0x28e. In the examples, the 4-byte words at bytes 4-19 decode as small float32 values in big-endian order (0.111, -0.037, 0.0081, -0.0010), which look like coefficients. Not |
| 0x2aa | [ECAN_0x2aa_state_transition] | partial | 9.99 | 129/607 | Unnamed 32-byte ECAN-main frame at 10 Hz that is almost constant. The report lists bit 136 among the bits that flip at the READY transition, and the scan finds it anticorrelated with steerFaultTemporary. |
| 0x2af | HOD_FD_01_100ms | partial | 9.99 | 129/607 | 8-byte ECAN frame at about 10 Hz. The DBC names the fields HOD_Dir_Status and HOD_Option. The fact sheet's values fit the DBC layout for byte 2 and byte 6. Bytes 4 and 5 carry unnamed signals with no report or scan menti |
| 0x2b0 | [ECAN_0x2b0_unnamed] | unknown | 4.99 | 129/607 | Unnamed 32-byte ECAN-main frame at 5 Hz that is almost constant (0.3 payload changes per minute). Bytes 10 and 11 change rarely, and the rest is fixed. No DBC, report or scan evidence. |
| 0x2b4 | [ECAN 0x2b4, steering-fault state] | partial | 5.0 | 129/607 | 32-byte ECAN frame at about 5 Hz. Bit 106 tracks openpilot's steerFaultTemporary flag (scan r=-0.983). STATIC_STARTUP.md uses 0x2B4 b106 as a start-up state indicator and reports it changes about 0.33 s after steerFaultT |
| 0x2b5 | [VCU_status_0x2b5] | partial | 9.99 | 129/607 | 32-byte powertrain frame at 10 Hz. The report says bit 46 is the ACC torque-control-active flag, the same in stock and ours. The scan finds bit 24 tracks steerFaultTemporary. No DBC name. |
| 0x2ba | FR_CMR_04_40ms | named_only | 24.94 | 129/607 | 32-byte front-camera frame at about 25 Hz. The DBC gives it the sender FR_CMR and names a checksum, counter and a set of IFS reference fields (vehicle angle and distance values). opendbc does not use it. |
| 0x2bf | [ECAN 0x2bf static] | static | 4.99 | 129/607 | 8-byte frame at 5 Hz with no varying bytes in the fact sheet, so static. |
| 0x2c0 | [unnamed 0x2c0] | unknown | 5.0 | 129/607 | 32-byte frame at 5 Hz, about 43 payload changes per minute. Bytes 0-2 are integrity fields. Bytes 11, 21, 22 and 29-30 vary. No DBC name, report mention or scan correlation. |
| 0x2d1 | [ECAN 0x2d1, head-unit candidate] | unknown | 9.99 | 129/607 | 8-byte ECAN frame at about 10 Hz. Byte 2 changes over 124 values. HUD_FINDINGS.md:82 lists 0x2d1 as a latitude candidate that has not been resolved. |
| 0x2d2 | [head-unit GPS longitude 0x2d2] | decoded | 9.99 | 129/607 | Head-unit GPS frame at about 10 Hz. The 41-bit signed longitude field matches gpsLocationExternal to about 1e-4 degrees. Latitude is not in this frame. |
| 0x2d3 | [head-unit speed value 0x2d3] | partial | 9.99 | 129/607 | 8-byte head-unit frame at 10 Hz. It carries a speed-like value that tracks vehicle speed. HUD_FINDINGS.md:82 says it correlates with GPS speed at r=0.9998 and that the layout is unresolved. |
| 0x2d4 | [ECAN 0x2d4, head-unit candidate] | unknown | 9.99 | 129/607 | 8-byte ECAN frame at about 10 Hz. Byte 4 steps upward by one at a time in the timeline, which does not look like a smooth position. HUD_FINDINGS.md:82 lists 0x2d4 as a latitude candidate that was not resolved. |
| 0x2dc | [unnamed 0x2dc, multiplexed] | unknown | 1.67 | 129/607 | 24-byte frame at about 1.7 Hz with 12 mux pages. The report says the 0x2dc content is constant within a drive and probably static data (HUD_FINDINGS.md:86). The fact sheet shows most bytes changing on most frames, which  |
| 0x2e0 | MANUAL_SPEED_LIMIT_ASSIST | partial | 9.99 | 129/607 | 32-byte manual speed-limit assist status at about 10 Hz. The DBC names the status, enable, max speed and a copy of max speed. Bit 62 correlates with steerFaultTemporary, and STATIC_STARTUP.md:109 lists it as a state corr |
| 0x2e5 | [ECAN 0x2e5, almost constant] | unknown | 9.99 | 129/607 | 32-byte ECAN frame at about 10 Hz. Nearly constant: a few bytes (3, 6, 8, 12-15) take several values rarely. |
| 0x2e8 | [static 0x2e8] | static | 2.0 | 129/607 | 8-byte ECAN frame at 2 Hz whose payload is all zeros in every frame. |
| 0x2f6 | [ECAN 0x2f6 start-up] | unknown | 5.0 | 129/607 | 8-byte frame at 5 Hz. Bytes 0-1 take about 10 values each, and byte 4 is constant. MEDIA_HUD.md:64 lists 0x2f6 among the wake-up or start-up frames. |
| 0x2f9 | [ECAN_0x2f9_unnamed_pulse] | unknown | 5.0 | 129/607 | Unnamed 8-byte ECAN-main frame at 5 Hz that is almost constant (0 payload changes per minute). Bytes 0-2 change rarely. MEDIA_HUD.md:64 lists 0x2f9 among the frames that pulse near gear changes, brake or start-up. |
| 0x2fa | [unnamed 0x2fa] | unknown | 9.96 | 129/607 | 32-byte frame at about 10 Hz with about 115 payload changes per minute. Bytes 4 and 8 vary the most; no DBC name, report mention or scan correlation. |
| 0x2fb | [ECAN 0x2fb slow] | unknown | 4.99 | 129/607 | 8-byte frame at 5 Hz. Bytes 0-2 take only a few values and almost never change. |
| 0x2ff | [static 0x2ff, integrity bytes only] | static | 4.99 | 129/607 | 8-byte ECAN frame at about 5 Hz. Only bytes 0-2 change, and the scan lists them as integrity bytes; the rest is constant. |
| 0x301 | [ECAN 0x301, text stream] | unknown | 4.98 | 129/607 | 8-byte ECAN frame at about 5 Hz. The scan lists all eight bytes as likely integrity, which conflicts with the printable-text look of bytes 3-7 in the timeline. Left for a person to check; no meaning is assigned. |
| 0x30a | [ECAN 0x30a, sparse changes] | unknown | 9.99 | 129/607 | 32-byte ECAN frame at about 10 Hz. Most bytes are almost constant with rare changes in bytes 3-13. Bytes 0-2 and 31 are flagged as integrity. |
| 0x315 | [static 0x315, integrity bytes only] | static | 4.99 | 129/607 | 16-byte ECAN frame at about 5 Hz. Only bytes 0-2 change (integrity); the rest is constant. |
| 0x31a | [unnamed 0x31a] | unknown | 1.0 | 129/607 | 32-byte frame at 1 Hz with many distinct values. HUD_FINDINGS.md:85 lists it among the slow ADASIS-like map candidates that are not yet decoded. |
| 0x31f | [static 0x31f] | static | 4.99 | 129/607 | 8-byte ECAN frame at about 5 Hz whose payload never changes in the log. |
| 0x320 | [unnamed 0x320] | unknown | 9.99 | 129/607 | 32-byte frame at about 10 Hz, mostly constant with a few low-count bytes and a few mid-count bytes. No DBC name, report mention or scan correlation. |
| 0x321 | [ECAN 0x321, almost constant] | unknown | 4.99 | 129/607 | 32-byte ECAN frame at about 5 Hz. Apart from integrity bytes 0-2, only byte 23 changes, rarely (00 and 04). |
| 0x325 | [ECAN 0x325, state bits] | unknown | 9.96 | 129/607 | 32-byte ECAN frame at about 10 Hz. MEDIA_HUD.md:65 lists 0x325 among the frames with 2-4 bit state values. Byte 12 takes three values and bytes 16, 18 and 20 change more often; no field is mapped. |
| 0x330 | [ECAN 0x330 32-byte] | unknown | 9.96 | 129/607 | 32-byte frame at about 10 Hz. Bytes 8, 10, 28 and 30 take a few dozen values; bytes 0-2 are integrity fields. |
| 0x331 | [unnamed 0x331] | unknown | 4.99 | 129/607 | 8-byte frame at 5 Hz where only bytes 0 and 1 change: byte 0 switches between 0x11 and 0x91, byte 1 between 0xef and 0xff. No DBC name, report mention or scan correlation. |
| 0x332 | [head-unit GPS longitude candidate, 0x332] | partial | 4.99 | 129/607 | 8-byte head-unit frame at about 5 Hz. The report says 0x332 uses the same GPS longitude layout as 0x2d2, at 5 Hz (less fresh). |
| 0x333 | [head-unit speed-like field, 0x333] | partial | 4.99 | 129/607 | 8-byte ECAN frame at about 5 Hz. The scan correlates bits 36:8 with vEgo (r=0.980) and gps.speed (r=0.983), so it carries a speed-like value. HUD_FINDINGS.md:82 lists 0x333 as a latitude candidate that was not resolved. |
| 0x334 | [head-unit 0x334 8-byte] | unknown | 4.99 | 129/607 | 8-byte frame at 5 Hz. Bytes 0 and 2 take a few values and change slowly. |
| 0x33a | [ECAN_0x33a_unnamed] | unknown | 9.99 | 129/607 | Unnamed 32-byte ECAN-main frame at 10 Hz. Bytes 0-2 are integrity and the rest is almost constant, with small changes in bytes 8 and 10. No DBC, report or scan evidence. |
| 0x345 | ADRV_0x345 | partial | 4.52 | 129/22 | 8-byte ADAS frame at about 5 Hz, one of the 14 openpilot replaces. The DBC names only a constant SET_ME_15 plus the checksum and counter. The report ties two bits to a lane or LFA-side fault that appears in one startup t |
| 0x34a | [ECAN 0x34a 1 Hz static] | static | 1.0 | 129/607 | 32-byte frame at 1 Hz. Only the integrity bytes 0-1 change in the examples, so the content is static. |
| 0x351 | [unnamed 0x351] | unknown | 1.0 | 129/607 | 8-byte frame at 1 Hz where only byte 0 changes, between 0xDF and 0xFF (bit 5). No DBC name, report mention or scan correlation. |
| 0x352 | [ECAN 0x352 float pair candidate] | partial | 1.0 | 129/607 | 8-byte frame at 1 Hz. HUD_FINDINGS.md:85 says it looks like float32 pairs. The examples fit that: bytes 0-2 and 4-6 change together, while bytes 3 and 7 are 0x40 in every example, which matches the top byte of a float32  |
| 0x353 | [ECAN_0x353_float_pairs] | unknown | 1.0 | 129/607 | Unnamed 8-byte ECAN-main frame at 1 Hz. HUD_FINDINGS.md:85 says 0x352-0x354 look like float32 pairs. A check of the example payloads agrees: bytes 0-3 and 4-7 decode to plausible float32 values, for example 0x40400000 =  |
| 0x354 | [unnamed 0x354] | unknown | 1.0 | 129/607 | 8-byte frame at 1 Hz. Bytes 0-2 and 4-6 change every second. The report says 0x352, 0x353 and 0x354 look like float32 pairs (HUD_FINDINGS.md:85). A little-endian decode of the examples gives values near 0.31-0.37 and 23. |
| 0x355 | [ECAN_0x355_identification] | static | 4.99 | 129/607 | Multiplexed 32-byte identification frame at 5 Hz. Data bytes 3-12 take two values each and do not change in the sample. MEDIA_HUD.md:87 and :107 describe it as a part-number and identification record; the values are left |
| 0x357 | [unnamed 0x357] | unknown | 9.99 | 129/607 | 32-byte frame at about 10 Hz with about 105 payload changes per minute. Bytes 0-2 are integrity fields. Bytes 13, 16 to 21 vary, with byte 16 changing often. No DBC name, report mention or scan correlation. |
| 0x35a | [ECAN_0x35a_unnamed] | unknown | 4.99 | 129/607 | Unnamed 8-byte ECAN-main frame at 5 Hz. Only bytes 0 and 1 change, and only 10 values each, very rarely. Byte 7 is constant 0x09 in every sample. No DBC, report or scan evidence. |
| 0x360 | [ECAN 0x360 32-byte] | unknown | 9.96 | 129/607 | 32-byte frame at about 10 Hz with many varying bytes (6, 8, 19-31). MEDIA_HUD.md:65 names 0x360 bits 112-119 (byte 14) as a 2-4 bit state mirrored from 0x2b4, but byte 14 has 15 values here and no field is confirmed. |
| 0x36a | BLINDSPOTS_FRONT_CORNER_2 (opendbc name) | partial | 19.98 | 129/607 | 16-byte blind-spot frame at 20 Hz with the side-detect state byte. The scan ties one bit of that byte to the right blind-spot warning. Bytes 0-2 are integrity, and byte 3 is the only varying data byte. |
| 0x36f | [ECAN_0x36f_unnamed] | unknown | 9.99 | 129/607 | Unnamed 8-byte ECAN-main frame at 10 Hz with almost no change (0.1 payload changes per minute). Bytes 0 and 1 change rarely and byte 2 changes very rarely. No DBC, report or scan evidence. |
| 0x371 | UTC date and time (head unit) | decoded | 1.0 | 129/607 | 8-byte head-unit frame at 1 Hz carrying the UTC date and time. HUD_FINDINGS.md:44 gives the layout and an example of 2026-12-09 (time). |
| 0x372 | [unnamed 0x372] | unknown | 1.0 | 129/607 | 8-byte frame at 1 Hz. Bytes 0, 2 and 4 rise slowly together over the drive, and bytes 1, 3 and 5 hold 0x00 or 0x01. If those pairs are little-endian 16-bit words, they are three slowly rising values, but that is a hypoth |
| 0x373 | [ECAN 0x373 1 Hz slow] | unknown | 1.0 | 129/607 | 8-byte frame at 1 Hz. Byte 2 ramps slowly across segments (for example 0x60, 0x64, 0x68), and byte 1 has two values. Time or odometer is possible but unsupported. |
| 0x374 | [unnamed 0x374] | unknown | 1.0 | 129/607 | 8-byte frame at 1 Hz. Bytes 0, 4 and 5 change, byte 2 is 0x0C or 0x0D, and byte 6 takes five values (0xDA to 0xDE). No DBC name, report mention or scan correlation. |
| 0x37f | [ECAN 0x37f, constant text] | unknown | 9.99 | 129/607 | 8-byte ECAN frame at about 10 Hz. Bytes 0-1 change; bytes 2-5 hold a fixed printable-text pattern in every frame. |
| 0x380 | [ADAS_0x380? length mismatch] | named_only | 5.0 | 129/607 | 8-byte frame at 5 Hz. The DBC names it ADAS_0x380 with a 24-byte layout and a STOP_SIGN bit at bit 83. The logged frame is 8 bytes, so bit 83 lies outside the payload. The report lists 0x380 among 2-4 bit states that are |
| 0x382 | [ECAN_0x382_state_bits] | unknown | 5.0 | 129/607 | Unnamed 8-byte ECAN-main frame at 5 Hz. MEDIA_HUD.md:65 lists 0x382 among the 2-4 bit state frames that pulse near events. Bytes 0-2 change rarely and bytes 3-6 change less often still. |
| 0x383 | [ECAN 0x383, no DBC] | unknown | 4.99 | 129/607 | 8-byte ECAN frame at about 5 Hz with no DBC name. Bytes 0-2 change; byte 3 and byte 4 take two values each. |
| 0x384 | [ECAN_0x384_unnamed] | unknown | 5.0 | 129/607 | Unnamed 8-byte ECAN-main frame at 5 Hz with almost no change (0 payload changes per minute). Bytes 0-2 and 3 change rarely, and byte 7 is 0x21 in every sample. No DBC, report or scan evidence. |
| 0x385 | [unnamed 0x385] | unknown | 9.99 | 129/607 | 8-byte frame at 10 Hz. Bytes 0-2 change in every frame, while bytes 6 and 7 are near-constant (examples 00 03). No DBC name, report mention or scan correlation. |
| 0x386 | [ECAN 0x386 static] | static | 5.0 | 129/607 | 8-byte frame at 5 Hz with no varying bytes in the fact sheet, so static. The hyundai_can.dbc WHL_SPD11 uses this ID in the classic-CAN DBC, but that is not the CAN-FD layout for this car. |
| 0x388 | [ECAN_0x388_static] | static | 4.99 | 129/607 | 8-byte ECAN-main frame at 5 Hz with a constant payload in every sample (0 payload changes per minute). Bytes 2-4 hold ASCII-like values, but no meaning is established. |
| 0x38a | [unnamed 0x38a] | unknown | 4.99 | 129/607 | 16-byte frame at about 5 Hz. Bytes 0-2 are integrity fields. Byte 3 is 0x3E in all examples and bytes 4-15 are zero in the examples. No DBC name, report mention or scan correlation. |
| 0x38c | [ECAN_0x38c_adas_status] (replaced ECAN frame) | static | 4.52 | 129/22 | 32-byte ADAS-ECU status frame at about 5 Hz, one of the 14 frames openpilot's PE replaces on the ECAN bus. Only the integrity bytes 0-2 change; the rest is constant in this sample. HUD_FINDINGS.md:66 and STATIC_STARTUP.m |
| 0x392 | [ECAN 0x392, start-up frame] | unknown | 5.0 | 129/607 | 8-byte ECAN frame at about 5 Hz. MEDIA_HUD.md:64 lists 0x392 among the start-up frames. Byte 0 takes about 36 values; byte 2 takes four values. |
| 0x393 | [ECAN 0x393, start-up frame] | unknown | 5.0 | 129/607 | 8-byte ECAN frame at about 5 Hz. MEDIA_HUD.md:64 lists 0x393 among the start-up frames. Byte 0 takes about 25 values; bytes 4-6 take a few values. |
| 0x394 | [ECAN_0x394_unnamed] | unknown | 4.99 | 129/607 | Unnamed 8-byte ECAN-main frame at 5 Hz that is almost constant. Bytes 0 and 1 change very rarely. No DBC, report or scan evidence. |
| 0x3a0 | [ECAN 0x3a0 16-byte status] | unknown | 4.99 | 129/607 | 16-byte status frame at 5 Hz. Byte 15 takes 51 values and changes often; bytes 12-14 change too. Bytes 0-2 are integrity fields. |
| 0x3a4 | [ECAN 0x3a4 static] | static | 9.99 | 129/607 | 8-byte frame at 10 Hz. Bytes 0-2 are integrity fields. Bytes 3-7 are constant in the examples, so the payload is static. |
| 0x3a6 | [ECAN 0x3a6 8-byte; DBC name RADAR_TRACK_3a6 does not fit] | partial | 5.0 | 129/607 | 8-byte ECAN frame at 5 Hz. The fact sheet gives the DBC name RADAR_TRACK_3a6, but that is a 24-byte MRR35 track layout, and this frame is only 8 bytes, so the name does not apply here. A scan correlates one bit with gear |
| 0x3a8 | [ECAN_0x3a8_unnamed] (opendbc RADAR_TRACK_3a8 is a 24-byte ACAN radar frame and does not fit this 8-byte bus 1 frame) | unknown | 1.67 | 129/607 | 8-byte ECAN-main frame at 1.7 Hz that is almost constant. Only byte 6 changes, on 2 values, very rarely. The DBC entry RADAR_TRACK_3a8 is for the 24-byte radar frame on bus 0, so its signal names do not apply here. |
| 0x3a9 | [RADAR_TRACK_3a9? length mismatch] | static | 1.67 | 129/607 | 8-byte bus-1 frame at about 1.7 Hz with the ID of MRR35 track slot 0x3a9. Its payload is constant over 78k frames, and the DBC layout is 24 bytes, so the track fields do not apply to this copy. |
| 0x3ac | [RADAR_TRACK_3ac? length mismatch] | static | 1.67 | 129/607 | 8-byte bus-1 frame at about 1.7 Hz with the ID of MRR35 track slot 0x3ac. Its payload is constant over 78k frames, so it does not carry track data here, and the 24-byte DBC layout does not match the 8-byte frame. |
| 0x3ad | [ECAN_0x3ad_static] (opendbc RADAR_TRACK_3ad is a 24-byte ACAN radar frame and does not fit this 8-byte bus 1 frame) | static | 1.67 | 129/607 | 8-byte ECAN-main frame at 1.7 Hz with a constant payload (0 payload changes per minute). The example payload is d2f520d705000000. The DBC name RADAR_TRACK_3ad refers to the bus 0 radar frame and does not apply here. |
| 0x3b0 | [ECAN 0x3b0, 8-byte frame; RADAR_TRACK_3b0 DBC name does not fit] | unknown | 4.99 | 129/607 | 8-byte ECAN frame at about 5 Hz. The DBC name RADAR_TRACK_3b0 is a 24-byte radar frame, so it does not match this frame and is not used. |
| 0x3b1 | [ECAN 0x3b1, 8-byte frame; RADAR_TRACK_3b1 DBC name does not fit] | unknown | 5.0 | 129/607 | 8-byte ECAN frame at about 5 Hz. The DBC name RADAR_TRACK_3b1 is for a 24-byte radar frame, so it does not match and is not used. |
| 0x3b2 | [ECAN 0x3b2, 8-byte frame; RADAR_TRACK_3b2 DBC name does not fit] | unknown | 4.99 | 129/607 | 8-byte ECAN frame at about 5 Hz. The DBC name RADAR_TRACK_3b2 is for a 24-byte radar frame, so it does not match and is not used. |
| 0x3b5 | [ECAN 0x3b5, 32-byte frame; RADAR_TRACK_3b5 DBC name does not fit] | unknown | 4.99 | 129/607 | 32-byte ECAN frame at about 5 Hz. The DBC name RADAR_TRACK_3b5 is for a 24-byte radar frame, so it does not match and is not used. MEDIA_HUD.md:65 lists 0x3b5 among the frames with 2-4 bit state values. |
| 0x3c1 | BLINKER_STALKS | decoded | 5.01 | 129/607 | Blinker and high-beam stalk frame at 5 Hz. The left-blinker bit is confirmed by the coincidence check: byte 3 changes in 72 percent of left-blinker events against 3 percent of the time. Bytes 0-1 also change near those e |
| 0x3c2 | [RADAR_TRACK_3c2? length mismatch] | unknown | 4.97 | 129/607 | 8-byte bus-1 frame at about 5 Hz with the ID of MRR35 track slot 0x3c2. Bytes 0-1 vary and bytes 2-3 take two or three values. The DBC layout is 24 bytes, so no track field can be applied to this 8-byte frame. |
| 0x3c3 | [ECAN 0x3c3, 8-byte frame; RADAR_TRACK_3c3 DBC name does not fit] | unknown | 4.99 | 129/607 | 8-byte ECAN frame at about 5 Hz. The DBC name RADAR_TRACK_3c3 is a 24-byte radar frame, so it does not match and is not used. Bytes 0-1 take about a dozen values each. |
| 0x3ca | [ECAN 0x3ca static] | static | 1.0 | 129/607 | 16-byte frame at 1 Hz with only integrity bytes 0-2 changing, so static. |
| 0x3cf | [ECAN 0x3cf static] | static | 4.99 | 129/607 | 8-byte frame at 5 Hz, all zeros in the examples, no varying bytes in the fact sheet, so static. |
| 0x3d1 | [ECAN_0x3d1_power_state] (proposed; no DBC name) | partial | 5.14 | 129/607 | 8-byte ECAN-main frame at about 5 Hz. Bits 24:2 are a READY-linked power state, and the report calls byte 3 'a richer power state' next to 0x0F5. The scan ties bits 24:2 to steerFaultTemporary with r=-0.987, so the state |
| 0x3e0 | [ECAN 0x3e0 8-byte] | unknown | 4.99 | 129/607 | 8-byte frame at 5 Hz. Bytes 0 and 1 take about 14 values each and change rarely; the upper nibble of byte 1 changes between examples. No correlation with standstill in our coincidence check. |
| 0x3e1 | [unnamed 0x3e1] | unknown | 5.0 | 129/607 | 8-byte frame at 5 Hz. Bytes 0-1 vary (27 and 14 values) and bytes 2-3 take a few values. No DBC name, report mention or scan correlation. |
| 0x3e2 | [ECAN_0x3e2_unnamed] | unknown | 4.99 | 129/607 | Unnamed 8-byte ECAN-main frame at 5 Hz that is almost constant. Bytes 0 and 1 change very rarely. No DBC, report or scan evidence. |
| 0x3e5 | [ECAN_0x3e5_unnamed] | unknown | 4.99 | 129/607 | Unnamed 8-byte ECAN-main frame at 5 Hz that is almost constant. Bytes 0 and 1 change very rarely. No DBC, report or scan evidence. |
| 0x3e6 | [unnamed 0x3e6] | unknown | 4.99 | 129/607 | 8-byte frame at 5 Hz. Only bytes 0 and 1 vary (12 values each); the rest is constant. No DBC name, report mention or scan correlation. |
| 0x3f0 | [ECAN_0x3f0_unnamed_map_candidate] | unknown | 1.0 | 129/607 | Unnamed 32-byte ECAN-main frame at 1 Hz. It is named in HUD_FINDINGS.md:84 as an ADASIS-like map-data candidate, slow and with many distinct values, not decoded. Only bytes 3, 5, 6, 8 and 9 vary; the rest are constant. |
| 0x3f5 | [ECAN_0x3f5_unnamed_map_candidate] | unknown | 1.0 | 129/607 | Unnamed 32-byte ECAN-main frame at 1 Hz, one of the ADASIS-like map-data candidates in HUD_FINDINGS.md:85. Varying bytes are 3, 10, 17, 20, 21, 25, 28 and 29. The candidate fields in the report sit in the same bytes, but |
| 0x3f7 | [unnamed 0x3f7] | unknown | 1.0 | 129/607 | 8-byte frame at 1 Hz. Byte 4 takes 254 values over the drive and byte 5 is 0x00 or 0x01. No DBC name, no report mention, no scan correlation. |
| 0x3f8 | [static 0x3f8] | static | 1.0 | 129/607 | 8-byte ECAN frame at 1 Hz whose payload never changes in the log. |
| 0x3fb | [ECAN 0x3fb wake/shutdown frame] | unknown | 0.22 | 0/1 | 8-byte frame logged only 16 times, at wake-up or shutdown per MEDIA_HUD.md:15. Payload 0xff repeated. |
| 0x400 | [ECAN 0x400 8-byte] | partial | 5.05 | 129/607 | 8-byte frame at about 5 Hz with only byte 4 varying (7 values). Byte 4 changes near left-blinker events in our coincidence check. |
| 0x403 | [ECAN_0x403_startup] | unknown | 4.99 | 129/607 | Unnamed 8-byte ECAN-main frame at about 5 Hz that is almost constant (0.1 payload changes per minute). Byte 3 takes six rare values. MEDIA_HUD.md:64 lists it among the frames that pulse near gear changes, brake or start- |
| 0x405 | [ECAN_0x405_unnamed] | unknown | 4.99 | 129/607 | Unnamed 8-byte ECAN-main frame at about 5 Hz. Almost constant, with rare changes in bytes 0, 1, 5 and 7. No report or DBC mention. |
| 0x408 | [static ASCII 0x408] | static | 4.99 | 129/607 | 8-byte ECAN frame at about 5 Hz with a constant payload that is printable ASCII digits. |
| 0x409 | [ECAN 0x409 static] | static | 1.67 | 129/607 | 8-byte frame at about 1.7 Hz. No byte varies in the fact sheet, so the payload is static. |
| 0x40c | [ASCII_ID_0x40c] | static | 4.99 | 129/607 | 8-byte ECAN-main frame at about 5 Hz with a constant ASCII payload that looks like a part or software ID (MEDIA_HUD.md:89). No bytes vary. |
| 0x40d | [ECAN_0x40d_static] | static | 4.98 | 129/607 | 8-byte ECAN-main frame at about 5 Hz. No bytes vary (0 payload changes per minute); the example payload is 0200000000000000. |
| 0x410 | [ECAN 0x410, no DBC] | unknown | 5.35 | 129/607 | 8-byte ECAN frame at about 5 Hz with no DBC name. Bytes 0, 1 and 7 change; byte 7 moves by one between 0xd2 and 0xd5 in the timeline, which may be a counter, but this is not verified. |
| 0x411 | DOORS_SEATBELTS | decoded | 5.0 | 129/607 | Door and seatbelt state frame at about 5 Hz. The door and belt bits are confirmed by scan correlation with the doorOpen and seatbeltUnlatched events. |
| 0x412 | [unnamed 0x412] | unknown | 5.08 | 129/607 | 8-byte frame at about 5 Hz. Byte 0 takes 30 values and byte 1 takes 15; byte 5 is 0x00 or 0x0c. No DBC name, report mention or scan correlation. |
| 0x413 | BLINKERS | decoded | 5.55 | 129/607 | Turn-signal stalk and lamp frame at about 5.5 Hz. Left and right stalk bits are confirmed by scan correlation with the leftBlinker and rightBlinker events. |
| 0x414 | [ECAN_0x414_startup] | unknown | 5.0 | 129/607 | Unnamed 8-byte ECAN-main frame at about 5 Hz. Mostly constant, with two-state flags in bytes 4 and 5 and a slowly varying byte 0. MEDIA_HUD.md:64 lists it among the start-up or gear-change pulse frames. |
| 0x416 | [unnamed 0x416] | static | 4.99 | 129/607 | 8-byte frame at 5 Hz, constant over the logs (example 55 00 00 00 00 00 00 00). No DBC name or report mention. |
| 0x417 | [unnamed 0x417] | static | 4.99 | 129/607 | 8-byte frame at 5 Hz, constant over the logs (example d5 00 00 07 00 28 00 0a). No DBC name or report mention. |
| 0x418 | [ECAN 0x418 gear-correlated status] | partial | 5.07 | 129/607 | 8-byte status frame at about 5 Hz. Byte 3 bit 6 correlates with the park gear event. Bytes 0-1 vary, byte 0 with 61 values. |
| 0x41a | [unnamed 0x41a] | partial | 5.0 | 129/607 | 8-byte frame at 5 Hz. The scan finds a gear-R flag in byte 6, and the bytes around it change with gear. No DBC name and no report mention. |
| 0x41b | [unnamed 0x41b] | unknown | 5.04 | 129/607 | 8-byte frame at about 5 Hz. Bytes 0-1 vary (63 and 15 values), byte 3 takes 0x00, 0x06, 0x09 and byte 6 takes 0x10 or 0x20. No report mention or scan correlation. |
| 0x41c | [ECAN 0x41c state] | partial | 8.06 | 129/607 | 8-byte frame, about 8 Hz with bursts up to about 24 Hz. MEDIA_HUD.md:103-104 calls it an 8-byte state value. Byte 1 high nibble steps 8, 9, a, b per frame in our change timeline, which looks like a counter. |
| 0x41f | [ECAN_0x41f_static] | static | 1.66 | 129/607 | 8-byte ECAN-main frame at about 1.7 Hz. No bytes vary; the example payload is 000c000000000000. |
| 0x422 | [unnamed 0x422] | partial | 5.0 | 129/607 | 8-byte frame at about 5 Hz. The scan finds a gear-P flag in byte 6, and MEDIA_HUD.md:64 lists 0x422 among the frames that pulse with gear changes or start-up. |
| 0x425 | [ECAN_0x425_startup] | unknown | 5.0 | 129/607 | Unnamed 8-byte ECAN-main frame at about 5 Hz, almost constant (0.1 payload changes per minute). Bytes 0 and 1 hold rare values. MEDIA_HUD.md:64 lists 0x425 among frames that pulse near gear changes, brake or start-up. |
| 0x427 | [unnamed 0x427] | unknown | 4.99 | 129/607 | 8-byte frame at 5 Hz. Byte 2 counts 0x00 to 0x03, and bytes 0-1 take four values each that move with it. No DBC name, report mention or scan correlation. |
| 0x429 | [ECAN_0x429_unnamed] | unknown | 4.99 | 129/607 | Unnamed 8-byte ECAN-main frame at about 5 Hz with almost no change (0.0 payload changes per minute). Bytes 0, 1 and 2 take only four values each. No report or DBC mention. |
| 0x42a | [ECAN 0x42a, no DBC] | unknown | 4.99 | 129/607 | 8-byte ECAN frame at about 5 Hz with no DBC name. Bytes 0 to 3 take a few values and otherwise match a fixed template. |
| 0x430 | [ECAN 0x430 static] | static | 4.99 | 129/607 | 8-byte frame at 5 Hz. No byte varies in the fact sheet, so the payload is static. |
| 0x432 | [ECAN 0x432 slow] | unknown | 4.99 | 129/607 | 8-byte frame at 5 Hz. Bytes 0-1 change rarely (12 values each, about 0.1 percent flip rate). |
| 0x434 | [static 0x434] | static | 4.99 | 129/607 | 8-byte ECAN frame at about 5 Hz whose payload never changes in the log. |
| 0x435 | [unnamed 0x435] | partial | 5.73 | 129/607 | 8-byte frame at about 6 Hz. Byte 7 is signed and tracks vehicle speed in the scan, and bit 30 tracks gear P. MEDIA_HUD.md:64 lists 0x435 among the gear and start-up pulse frames. |
| 0x437 | [static 0x437] | static | 4.99 | 129/607 | 8-byte ECAN frame at about 5 Hz whose payload never changes in the log. |
| 0x440 | [ECAN 0x440 static] | static | 4.99 | 129/607 | 8-byte frame at 5 Hz. No byte varies in the fact sheet, so the payload is static. |
| 0x442 | [ECAN 0x442, no DBC] | unknown | 4.99 | 129/607 | 8-byte ECAN frame at about 5 Hz with no DBC name. Bytes 0 and 1 change rarely; bytes 5 and 6 take a few values in steps of 0x20 (10, 30, 50 and 30, 50, 60), which may be state codes. |
| 0x444 | [unnamed 0x444] | unknown | 5.0 | 129/607 | 8-byte frame at 5 Hz. Bytes 3 and 5 take a few state values. MEDIA_HUD.md:64 groups 0x444 with the pulse-like bits that cluster with gear changes and start-up, and says they are not wheel buttons. |
| 0x445 | [ECAN 0x445, START-press pulse] | partial | 5.0 | 129/607 | 8-byte ECAN frame at about 5 Hz. STATIC_STARTUP.md reports a 0.2 s pulse on byte 5 bit 2 at each START press and at power-off, and READY follows 0.8 s after a brake-plus-start sequence. |
| 0x448 | STEERING_WHEEL_MEDIA_BUTTONS (opendbc names MODE_BUTTON and CUSTOM_BUTTON do not fit this car) | decoded | 5.02 | 129/607 | 8-byte ECAN-main frame at about 5 Hz, plus event frames sent 2-3 times about 40 ms apart on each button change. It holds eight 2-bit steering-wheel button slots. The opendbc MODE_BUTTON and CUSTOM_BUTTON bits never chang |
| 0x449 | [ECAN 0x449 slow] | unknown | 4.99 | 129/607 | 8-byte frame at 5 Hz. Bytes 0-1 take about 15-20 values and change rarely; byte 7 is nearly constant. |
| 0x44b | [ECAN 0x44b, text and counter-like byte] | partial | 5.42 | 129/607 | 8-byte ECAN frame at about 5 Hz. Bytes 2-4 are printable ASCII that reads as a short version-style string. Byte 5 steps through 0x10 to 0x14 about once per second in the timeline, which may be a counter. |
| 0x454 | [ECAN 0x454, no DBC] | unknown | 4.99 | 129/607 | 8-byte ECAN frame at about 5 Hz with no DBC name. Bytes 0-1 change rarely (about a dozen values each). |
| 0x455 | [ECAN_0x455_static] | static | 4.99 | 129/607 | 8-byte ECAN-main frame at about 5 Hz. No bytes vary (0 payload changes per minute); the example payload is 4100ea0144900000. |
| 0x465 | [ECAN_0x465_wake_shutdown] | unknown | 0.16 | 1/15 | 8-byte ECAN-main frame seen very rarely (153 frames in 16 segments). MEDIA_HUD.md:15 lists it among frames seen only at wake-up or shutdown, and HUD_FINDINGS.md:73 mentions one burst. Bytes 0-2 and 6 change; the payload  |
| 0x472 | [ECAN 0x472 8-byte] | unknown | 5.0 | 129/607 | 8-byte frame at 5 Hz. Bytes 0-2 are integrity fields per the scan; byte 7 has two values and rarely changes. |
| 0x475 | [ECAN 0x475, no DBC] | unknown | 5.0 | 129/607 | 8-byte ECAN frame at about 5 Hz with no DBC name. Byte 0 takes three values; otherwise nearly constant. |
| 0x476 | [ECAN 0x476, no DBC] | unknown | 1.71 | 129/607 | 8-byte ECAN frame at about 1.7 Hz with no DBC name. Byte 0 takes values 01-03; bytes 1 and 6 change in the timeline. |
| 0x477 | [ECAN 0x477, no DBC] | unknown | 1.67 | 129/607 | 8-byte ECAN frame at about 1.7 Hz with no DBC name. Byte 3 takes two values (0x11 and 0x21) and is otherwise constant. |
| 0x47f | HVAC_TOUCH_BUTTONS | named_only | 4.99 | 129/607 | 8-byte climate-panel frame at 5 Hz. The DBC names 1-bit button flags (AUTO, SYNC, defrosters, fan up/down, air direction, AC, driver-only, recirculation, heat). The logs show only about 20 pulse events in 5 routes, and t |
| 0x485 | [unnamed 0x485] | static | 1.0 | 129/607 | 8-byte frame at 1 Hz, constant over the logs (example 00 58 06 02 06 05 02 ff). No DBC name or report mention. |
| 0x488 | [ECAN 0x488 slow] | unknown | 4.99 | 129/607 | 8-byte frame at 5 Hz. Bytes 0-1 take 12 values each and change rarely. |
| 0x489 | [ECAN_0x489_unnamed] | unknown | 4.99 | 129/607 | Unnamed 8-byte ECAN-main frame at about 5 Hz with almost no change (0.0 payload changes per minute). Bytes 0 and 1 take about 12 values each, rarely. No report or DBC mention. |
| 0x48a | [ECAN_0x48a_unnamed_16byte] | unknown | 1.0 | 129/607 | Unnamed 16-byte ECAN-main frame at 1 Hz. Bytes 0-2 are the integrity bytes. Byte 3 is 0xA5 in every example, and bytes 4 and 6 take two rare values each. No DBC or report mention. |
| 0x48f | [ECAN 0x48f, steering-fault correlate] | partial | 1.0 | 129/607 | 8-byte ECAN frame at 1 Hz. The scan correlates byte 6 bit 1 with openpilot's steerFaultTemporary (r=0.959), and the value 0x26 (bit 1 set) appears alongside 0x00. |
| 0x496 | [ECAN 0x496 slow] | unknown | 5.0 | 129/607 | 8-byte frame at 5 Hz. Only byte 0 takes a few values; the rest is near-constant with a repeated 0xc0 0xff 0xf3 pattern in the examples. |
| 0x4a3 | [ECAN_0x4a3_unnamed] | unknown | 5.03 | 129/607 | Unnamed 8-byte ECAN-main frame at about 5 Hz. Bytes 0 and 1 change rarely (0.7 payload changes per minute), and bytes 2-6 are almost constant. No report or DBC mention. |
| 0x4a9 | [ECAN 0x4a9 wake/shutdown] | unknown | 0.69 | 0/0 | 8-byte frame seen 18 times, at wake-up or shutdown per MEDIA_HUD.md:15. |
| 0x4ab | [ECAN 0x4ab wake/shutdown] | unknown | 0.2 | 1/0 | 8-byte frame seen 12 times, at wake-up or shutdown per MEDIA_HUD.md:15. Byte 7 takes three values. |
| 0x4b4 | [ECAN 0x4b4 8-byte] | unknown | 7.44 | 129/607 | 8-byte frame at about 7.4 Hz. Byte 0 takes 26 values and changes often, byte 2 takes 6 values. No correlation with standstill events in our coincidence check. |
| 0x4b8 | [ECAN 0x4b8-0x4bf mux, 0xff fill] | unknown | 0.48 | 21/191 | 8-byte ECAN frame at about 0.5 Hz, one of the 0x4b8-0x4bf family that the report describes as a multiplexed frame with 0xff fill, not media related (HUD_FINDINGS.md:73, MEDIA_HUD.md:16). The report says the values near 0 |
| 0x4b9 | [ECAN 0x4b9, 0x4b8-0x4bf mux member] | unknown | 0.93 | 23/239 | 8-byte ECAN frame at about 0.9 Hz in the 0x4b8-0x4bf mux family. Most bytes change, with 0xff fill in some frames. Report evidence is in HUD_FINDINGS.md:73 and MEDIA_HUD.md:16. |
| 0x4ba | [unnamed 0x4ba] | unknown | 2.72 | L-272 | 8-byte frame, about 3 Hz, present mainly in long-route segments. MEDIA_HUD.md:15-16 places 0x4b8-0x4bf in a mux with 0xFF fill that is not media related. The canq changes check shows the frame switching to all 0xFF and b |
| 0x4be | [unnamed 0x4be] | unknown | 0.16 | 9/143 | Sparse 8-byte frame (1,465 frames, about 0.16 Hz), present in some drives. It sits in the 0x4b8-0x4bf range that MEDIA_HUD.md:15-16 calls a 0xFF-filled mux, not media related. |
| 0x4bf | [ECAN_0x4bf_diagnostic_mux] | diagnostic | 1.94 | 23/338 | 8-byte ECAN-main frame at about 2 Hz, one of the sporadic 0x4b8-0x4bf frames. It is a mux with 0xFF fill, not media-related, and the report ties it to UDS traffic whose values are about 0x07c6-0x07d0. Byte 5 has 135 dist |
| 0x4cb | [ECAN 0x4cb, sparse] | unknown | 0.12 | 4/6 | 8-byte ECAN frame seen only about 70 times, at wake-up or shutdown. MEDIA_HUD.md:15 lists it among wake-up and shutdown-only frames. |
| 0x4cd | [ECAN 0x4cd, sparse] | unknown | 0.47 | 0/3 | 8-byte ECAN frame seen only about 96 times, mostly at wake-up or shutdown (MEDIA_HUD.md:15). Byte 1 changes; several bytes hold 0x00 or 0xff. |
| 0x4d5 | [ECAN_0x4d5_wake_shutdown] | unknown | 0.29 | 6/90 | 8-byte ECAN-main frame at about 0.3 Hz, 1678 frames in the corpus. Byte 0 takes 104 values, bytes 1 and 2 change slowly, byte 3 rarely. MEDIA_HUD.md:16 lists 0x4d5 among frames seen only at wake-up or shutdown, and HUD_F |
| 0x4d7 | [unnamed 0x4d7] | static | 4.99 | 129/607 | 8-byte frame at 5 Hz, constant over the logs (example 2c 09 11 00 00 00 00 00). No DBC name or report mention. |
| 0x4d8 | CLUSTER_INFO (opendbc name) | partial | 4.99 | 129/607 | 8-byte ECAN-main frame at about 5 Hz. The opendbc CLUSTER_INFO entry has only a distance-unit bit. Byte 0 is constant 0x7D in every sample, so that bit is 1 throughout. Only byte 7 varies, at very low rate. |
| 0x4dd | [ECAN_0x4dd_unnamed] | unknown | 4.99 | 129/607 | Unnamed 8-byte ECAN-main frame at about 5 Hz with almost no change (0.0 payload changes per minute). Only byte 4 varies, between 0x08 and 0x0C in the samples. No DBC or report mention. |
| 0x4df | [unnamed 0x4df] | unknown | 4.99 | 129/607 | 8-byte frame at 5 Hz. Only byte 2 changes, switching between 0x08 and 0x0C, and very rarely. No DBC name or report mention. |
| 0x4e5 | [ECAN 0x4e5, sparse] | unknown | 0.1 | 1/22 | 8-byte ECAN frame seen only about 138 times, in a few drives (MEDIA_HUD.md:16). Bytes 0-1 change, byte 5 takes 0x00 or 0x04. |
| 0x4eb | LOCAL_TIME2 | partial | 4.99 | 129/607 | Local time frame at 5 Hz. The DBC splits it into HOURS, MINUTES and SECONDS. The example payloads decode to plausible times ((time) and (time)). Byte 3 is the seconds count, which is also why the scan flags it. |
| 0x4f0 | LOCAL_TIME (opendbc name) | partial | 3.87 | 129/607 | 8-byte ECAN-main frame at about 4 Hz carrying a time of day. The opendbc LOCAL_TIME entry names hours, minutes and seconds. Byte 3 takes 60 distinct values and changes on almost every frame, which fits a seconds counter, |
| 0x4f1 | [ECAN_0x4f1_static] | static | 1.0 | 129/607 | 8-byte ECAN-main frame at 1 Hz. No bytes vary (0 payload changes per minute); the example payload is 00301eff03c00000. |
| 0x4f2 | [ECAN 0x4f2 state value] | unknown | 4.07 | 129/607 | 8-byte frame at about 4 Hz with bursts up to about 24 Hz. Byte 7 takes 226 values and changes often. MEDIA_HUD.md:103-104 calls it a state value and guesses charging or energy. |
| 0x4f3 | [unnamed 0x4f3] | unknown | 1.0 | 129/607 | 8-byte frame at 1 Hz, almost constant. Byte 4 switches among 0x00, 0x40 and 0xC0 very rarely. No DBC name or report mention. |
| 0x4fa | [ECAN 0x4fa, version string pages] | partial | 1.99 | 129/607 | 32-byte multiplexed frame at about 2 Hz. Bytes 28-31 cycle through four pages that together spell a version-style string (MEDIA_HUD.md:90). The report counts it as the head-unit version frame (MEDIA_HUD.md:119). |
| 0x4fe | [ECAN 0x4fe static] | static | 0.5 | 129/607 | 8-byte frame at 0.5 Hz with no varying bytes in the fact sheet, so static. |
| 0x500 | [unnamed bus-1 0x500] | static | 9.99 | 129/607 | 32-byte bus-1 frame at 10 Hz, constant over the logs. The 0x500 notes in the reports (LONG_COMMANDS.md:122, README.md:67) describe the bus-0 ACAN 0x500, not this frame, so the address-matched mentions do not apply here. |
| 0x51f | [static 0x51f] | static | 1.0 | 129/607 | 32-byte ECAN frame at 1 Hz whose payload is all zeros in every frame. |
| 0x570 | [static 0x570] | static | 9.99 | 129/607 | 32-byte ECAN frame at about 10 Hz whose payload never changes in the log. |
| 0x57a | [ECAN 0x57a static] | static | 9.99 | 129/607 | 32-byte frame at about 10 Hz with no varying bytes in the fact sheet, so static. |
| 0x60d | [ECAN_0x60d_audio_state] (1 Hz audio-status-like frame in MEDIA_HUD.md) | partial | 1.0 | 129/607 | 8-byte ECAN-main frame at 1 Hz. The base payload is 3f3f0d3b2030e70f. Only two fields change. The MEDIA_HUD report reads them as an audio mute-type flag and an audio mode flag, both medium confidence, and the frame gives |
| 0x730 | [UDS request to ADAS 0x730] | diagnostic | 0.08 | 8/21 | ISO-TP/UDS request on 0x730, the ADAS ECU diagnostic address, at about 0.08 Hz (154 frames). Example payloads are single frames: 03 22 F1 87 and 03 22 F1 B0 (ReadDataByIdentifier). The matching responses are on 0x738. Th |
| 0x738 | [UDS response from ADAS 0x738] | diagnostic | 0.1 | 8/22 | ISO-TP/UDS response on 0x738 at about 0.1 Hz (200 frames). Examples are a 2-byte reply 68 03 and a 5-byte positive reply 62 F1 B0 01, the answers to the requests on 0x730. STATIC_STARTUP.md:188 lists 0x738 in the uds.txt |
| 0x791 | [UDS_0x791_request] | diagnostic | 0.05 | 2/26 | 8-byte ISO-TP diagnostic frame on the 0x7xx range, seen about once every 20 s (82 frames). The one sample is a single frame with 3 data bytes, 22 F1 87 (UDS read-data-by-identifier, DID F187, a part-number identifier). T |
| 0x7b3 | [UDS request 0x7b3] | diagnostic | 0.08 | 8/21 | UDS request on 0x7B3 at about 0.08 Hz (146 frames). Payloads match the 0x730 requests (03 22 F1 87). By the 0x730/0x738 pattern the reply should be on 0x7BB. |
| 0x7b7 | [UDS 0x7B7 request (19 02 0D)] | diagnostic | 0.02 | 6/1 | Seven-frame ISO-TP diagnostic request on bus 1. The payload 03 19 02 0D 55 55 55 55 is a UDS service 0x19 DTC read. The report says it is sent every 1-3 minutes after faults. |
| 0x7bb | [UDS response 0x7bb] | diagnostic | 0.08 | 8/21 | UDS response on 0x7BB at about 0.08 Hz (146 frames). Examples include a single frame 04 62 F1 B0 01 and a multi-frame first frame 10 0D 62 F1 87 (identifier reply). |
| 0x7bf | [UDS_0x7bf_response] | diagnostic | 0.02 | 6/1 | 8-byte ISO-TP response on the 0x7xx range, only 7 frames in the corpus. The sample is 03 59 02 89 padded with 0xAA, which reads as a 0x19 DTC-read response. STATIC_STARTUP.md:86 says the 0x19 poll on 0x7xx is the car's o |
| 0x7c4 | [UDS/ISO-TP traffic, 0x7c4] | diagnostic | 0.08 | 8/21 | UDS diagnostic traffic on 0x7C4 at about 0.08 Hz. The payloads are ISO-TP single frames with service 0x22 (read data by identifier) and flow-control frames (0x30), padded with 0x55. Pairs with the 0x7CC response address  |
| 0x7cc | [UDS response, 0x7cc] | diagnostic | 0.08 | 8/21 | UDS response address at about 0.08 Hz, using ISO-TP framing. Per the known structure this is the response side of the 0x7C4 diagnostic traffic. The scan lists all eight bytes as likely integrity fields, so the payload co |
| 0x7d0 | [UDS_0x7d0_dtc_request] | diagnostic | 0.02 | 6/1 | 8-byte ISO-TP diagnostic frame on 0x7d0, seen 7 times. It is a 3-byte single frame 19 02 0D (UDS read-DTC-by-status-mask, mask 0x0D). STATIC_STARTUP.md:86 says the car's own DTC poll sends this to 0x730, 0x7B7 and 0x7D0  |
| 0x7d8 | [UDS 0x7D8 response (59 02 ...)] | diagnostic | 0.02 | 6/1 | Seven-frame ISO-TP response on bus 1. Byte 1 is 0x59, which is the positive response to UDS service 0x19. Byte 3 is 0x89 and byte 7 is 0x08 in the example, matching the status values the report gives for the stored DTCs. |

## Bus 2: camera side

| addr | name | status | Hz | stock/long segs | summary |
|---|---|---|---|---|---|
| 0x100 | [ACCELERATOR_BRAKE_ALT? length mismatch] | partial | 62.3 | 11/22 | ACCELERATOR_BRAKE_ALT frame on the camera-side bus at about 62 Hz, 24 bytes. The DBC gives brake and accelerator-pedal flags. The report's gear field is in the bus 0 ACAN 0x100 (LONG_COMMANDS.md:114), not checked on this |
| 0x110 | LKAS_ALT | partial | 99.77 | 129/607 | LKAS_ALT steering frame from the camera side at about 100 Hz. The DBC gives the lane-keep status, the steering-torque request and the steering-angle request. STATIC_STARTUP.md:94 says the angle mirrors the actual wheel a |
| 0x165 | [SPAS1? length mismatch] | partial | 49.89 | 129/607 | 16-byte camera-side frame at about 50 Hz. The DBC name SPAS1 is present but has no named signals. During a communication fault, STATIC_STARTUP.md:17 says the front camera 0x165 changes from 0x02 to 0x1B. Bytes 0-2 are in |
| 0x230 | [camera-side 0x230, no DBC] | unknown | 33.26 | 129/607 | 16-byte camera-side frame at about 33 Hz with no DBC name or report mention. Bytes 3, 4 and 6 carry most of the variation; byte 6 flips often. |
| 0x235 | [camera-side 0x235 32-byte block] | unknown | 33.26 | 129/607 | 32-byte camera-side frame at about 33 Hz with many varying bytes (4-23), so block-like. Bytes 0-2 are integrity fields. |
| 0x236 | [CAM_BUS_0x236_unnamed] | unknown | 33.26 | 129/607 | Unnamed 32-byte camera-bus frame at 33 Hz with about 890 payload changes per minute. Most data bytes change, and bytes 0-2 are integrity. No DBC, report or scan evidence. |
| 0x237 | [unnamed camera-side 0x237] | unknown | 33.26 | 129/607 | 32-byte camera-side frame at about 33 Hz with about 764 payload changes per minute. Its examples share a constant block (80f303 00e803 08f4f13f3a011894 31) with the 0x23x/0x24x family. No DBC name or report mention. |
| 0x238 | [unnamed camera-side 0x238] | unknown | 33.26 | 129/607 | 32-byte camera-side frame at about 33 Hz with about 616 payload changes per minute, same family and constant block as 0x237. |
| 0x239 | [CAM_BUS_0x239_unnamed] | unknown | 33.26 | 129/607 | Unnamed 32-byte camera-bus frame at 33 Hz with about 500 payload changes per minute. Most data bytes change. Its constant block in bytes 8-23 matches the 0x23x family on bus 0. |
| 0x23a | [camera-side 0x23a 32-byte block] | unknown | 33.26 | 129/607 | 32-byte camera-side frame at about 33 Hz with many varying bytes (4-23), block-like. Bytes 0-2 are integrity fields. |
| 0x23b | [camera-side 0x23b, no DBC] | unknown | 33.26 | 129/607 | 32-byte camera-side frame at about 33 Hz with no DBC name or report mention. Its constant tail matches the body seen in 0x245 and 0x246 on ACAN. Most content bytes vary. |
| 0x23c | [camera-side 0x23c, no DBC] | unknown | 33.26 | 129/607 | 32-byte camera-side frame at about 33 Hz with no DBC name or report mention. Same constant tail as 0x23b; most content bytes vary. |
| 0x23d | [camera-side 0x23d 32-byte block] | unknown | 33.26 | 129/607 | 32-byte camera-side frame at about 33 Hz. Many bytes change slowly (about 7 percent flip rate each). Bytes 0-2 are integrity fields. |
| 0x23e | [CAM_BUS_0x23e_unnamed] | unknown | 33.26 | 129/607 | Unnamed 32-byte bus 2 frame at 33 Hz. Data bytes change slowly (42 payload changes per minute), and bytes 0-2 are integrity. Its constant block (bytes 8-23) is the same as in the bus 0 0x23x family and the bus 2 0x239 fr |
| 0x23f | [unnamed camera-side 0x23f] | unknown | 33.26 | 129/607 | 32-byte camera-side frame at about 33 Hz that is nearly constant: bytes 4-23 change in rare steps, and byte 3 is 0x00 or 0x23. It shares the constant block seen in the 0x23x family. |
| 0x240 | RADAR_0x240 (opendbc name, 16-byte FRONT_RADAR entry; this frame is 32 bytes) | unknown | 33.26 | 129/607 | 32-byte bus 2 frame at 33 Hz. The opendbc entry RADAR_0x240 is 16 bytes, so its layout does not fit this 32-byte frame. Only about 5 payload changes per minute, all in the lower-variance bytes 3-23. |
| 0x241 | [camera-side 0x241 32-byte slow block] | unknown | 33.26 | 129/607 | 32-byte camera-side frame at about 33 Hz. Almost all bytes change only about 0.1 percent of the time. Bytes 0-2 are integrity fields. |
| 0x242 | [camera-side 0x242, no DBC] | unknown | 33.26 | 129/607 | 32-byte camera-side frame at about 33 Hz. Nearly constant: a few bytes change rarely (flip rates about 0.001), others hold the shared constant tail. |
| 0x243 | [camera-side 0x243 near-static] | unknown | 33.26 | 129/607 | 32-byte camera-side frame at about 33 Hz. Bytes change essentially never (flip rate 0.0), so the content is near-constant apart from integrity bytes 0-2. |
| 0x244 | [camera-side 0x244, no DBC] | unknown | 33.26 | 129/607 | 32-byte camera-side frame at about 33 Hz. Almost constant: most changes are very rare (flip rates near 0.0). Largely the same constant tail as 0x23b. |
| 0x245 | [unnamed camera-side 0x245] | static | 33.26 | 129/607 | 32-byte camera-side frame at about 33 Hz, constant apart from the integrity bytes; the examples share the 0x23x constant block. |
| 0x246 | [unnamed camera-side 0x246] | static | 33.26 | 129/607 | 32-byte camera-side frame at about 33 Hz, constant apart from the integrity bytes. Same constant block as 0x245. |
| 0x247 | [CAM_BUS_0x247_static] | static | 33.26 | 129/607 | 32-byte bus 2 frame at 33 Hz. Only integrity bytes 0-2 change; the data bytes are constant (0 payload changes per minute). |
| 0x248 | [camera-side 0x248 static] | static | 33.26 | 129/607 | 32-byte camera-side frame at about 33 Hz. Only integrity bytes 0-2 change, so static. |
| 0x360 | [unnamed 0x360 (bus-2 copy)] | partial | 19.95 | 129/607 | 32-byte frame at about 20 Hz with about 378 payload changes per minute. The report says 0x360 bits 112-119 mirror 0x2B4 bits 32-39 (a 2-4 bit state), but in the bus-1 context. On bus 2, byte 14 (bits 112-119) is constant |
| 0x361 | [camera-side 0x361, no DBC] | unknown | 19.95 | 129/607 | 32-byte camera-side frame at about 20 Hz with no DBC name. Bytes 3, 5, 8, 12, 16 and 17 carry variation; several bytes hold a few values. Not the same rate as the ACAN 0x361 on bus 0 (12.5 Hz). |
| 0x362 | CAM_0x362 | partial | 19.95 | 129/607 | 32-byte camera-side lane-line frame at about 20 Hz. The DBC names left and right lane-line type fields. STATIC_STARTUP.md:93 says openpilot spoofed the camera 0x362 on ACAN in build 7e622f1, and STATIC_STARTUP.md:99 foun |
| 0x363 | [camera-side 0x363 32-byte] | unknown | 19.95 | 129/607 | 32-byte camera-side frame at about 20 Hz with many varying bytes (3-4, 16-17, 20, 24, 28). Bytes 0-2 are integrity fields. |
| 0x364 | [CAM_BUS_0x364_unnamed] | unknown | 19.95 | 129/607 | Unnamed 32-byte bus 2 frame at 20 Hz with about 300 payload changes per minute. Bytes 3-5, 10-18 and 20-24 change in a varying pattern, and bytes 0-2 are integrity. No DBC, report or scan evidence. |
| 0x365 | [camera-side 0x365, static content] | static | 19.95 | 129/607 | 32-byte camera-side frame whose only varying bytes are the integrity bytes 0-2. The rest is constant. |
| 0x366 | [camera-side 0x366, static content] | static | 19.95 | 129/607 | 32-byte camera-side frame whose only varying bytes are the integrity bytes 0-2. The rest is constant. |
| 0x380 | ADAS_0x380 | named_only | 19.95 | 129/607 | 24-byte camera-side frame at about 20 Hz. The DBC names STOP_SIGN at bit 83. The report (MEDIA_HUD.md:65) groups 0x382 and 0x380 as 2-4 bit states. Bytes 0-2 are integrity fields. |
| 0x395 | [STATUS_0x395] (README status frame, sender not attributed) | unknown | 12.48 | 11/22 | 32-byte bus 2 frame at about 12.5 Hz, one of the 0x395 status frames that README.md:19 lists without a sender. Bytes 9, 10 and 11 change often, bytes 6 and 8 change more slowly, and bytes 0-2 are integrity. No DBC or sca |
| 0x3a0 | [camera-side 0x3a0, no DBC] | unknown | 12.48 | 11/22 | 32-byte camera-side frame at about 12.5 Hz. Bytes 3-13 carry low-rate variation; bytes 14-31 are zero. README.md:19 lists 0x3a0 as a status frame with no sender attributed, and MEDIA_HUD.md:10 notes 0x100/0x3a0 copies on |
| 0x3a5 | RADAR_TRACK_3a5 | partial | 12.48 | 11/22 | 24-byte MRR35-format track slot (one of the 32 slots 0x3a5-0x3c4) carrying one radar track: state, longitudinal and lateral distance, relative speed and acceleration, per the DBC layout. The layout comes from the DBC fil |
| 0x3a6 | RADAR_TRACK_934 | partial | 12.48 | 11/22 | MRR35 front-radar object track frame (24 bytes) on the camera-side bus 2 at about 12.5 Hz. Bytes 0-2 are checksum and counter (integrity, not analysed). Layout follows the MRR35 DBC. Whether the camera relays this or the |
| 0x3a7 | RADAR_TRACK_3a7 | partial | 12.48 | 11/22 | MRR35-format radar track frame (RADAR_TRACK_3a7) on camera side, bus 2, about 12.48 Hz, 24 bytes. Layout is taken from the MRR35 DBC; the same layout is used by all 32 RADAR_TRACK messages in hyundai_mrr35_radar.dbc. No  |
| 0x3a8 | RADAR_TRACK_3a8 | partial | 12.48 | 11/22 | MRR35-format radar track frame (RADAR_TRACK_3a8) on camera side, bus 2, about 12.48 Hz, 24 bytes. Layout is taken from the MRR35 DBC; the same layout is used by all 32 RADAR_TRACK messages in hyundai_mrr35_radar.dbc. No  |
| 0x3a9 | RADAR_TRACK_937 | partial | 12.48 | 11/22 | MRR35 front-radar object track frame (24 bytes) on the camera-side bus 2 at about 12.5 Hz. Bytes 0-2 are checksum and counter (integrity, not analysed). Layout follows the MRR35 DBC. Whether the camera relays this or the |
| 0x3aa | RADAR_TRACK_3aa (MRR35 track template) | partial | 12.48 | 11/22 | 24-byte track-format frame at 12.5 Hz on bus 2, the same DBC template as the ACAN radar track 0x3aa, with its distances, relative speed and state. It is a bus 2 copy at a lower rate than the ACAN track (about 20 Hz). |
| 0x3ab | RADAR_TRACK_3ab | partial | 12.48 | 11/22 | 24-byte MRR35-format track slot (one of the 32 slots 0x3a5-0x3c4) carrying one radar track: state, longitudinal and lateral distance, relative speed and acceleration, per the DBC layout. The layout comes from the DBC fil |
| 0x3ac | RADAR_TRACK_3ac | partial | 12.48 | 11/22 | 24-byte MRR35-format track slot (one of the 32 slots 0x3a5-0x3c4) carrying one radar track: state, longitudinal and lateral distance, relative speed and acceleration, per the DBC layout. The layout comes from the DBC fil |
| 0x3ad | RADAR_TRACK_3ad (MRR35 track template) | partial | 12.48 | 11/22 | 24-byte track-format frame at 12.5 Hz on bus 2, same DBC template as the ACAN track 0x3ad. |
| 0x3ae | RADAR_TRACK_942 | partial | 12.48 | 11/22 | MRR35 front-radar object track frame (24 bytes) on the camera-side bus 2 at about 12.5 Hz. Bytes 0-2 are checksum and counter (integrity, not analysed). Layout follows the MRR35 DBC. Whether the camera relays this or the |
| 0x3af | RADAR_TRACK_3af | partial | 12.48 | 11/22 | MRR35-format radar track frame (RADAR_TRACK_3af) on camera side, bus 2, about 12.48 Hz, 24 bytes. Layout is taken from the MRR35 DBC; the same layout is used by all 32 RADAR_TRACK messages in hyundai_mrr35_radar.dbc. No  |
| 0x3b0 | RADAR_TRACK_3b0 | partial | 12.48 | 11/22 | MRR35-format radar track frame (RADAR_TRACK_3b0) on camera side, bus 2, about 12.48 Hz, 24 bytes. Layout is taken from the MRR35 DBC; the same layout is used by all 32 RADAR_TRACK messages in hyundai_mrr35_radar.dbc. No  |
| 0x3b1 | RADAR_TRACK_945 | partial | 12.48 | 11/22 | MRR35 front-radar object track frame (24 bytes) on the camera-side bus 2 at about 12.5 Hz. Bytes 0-2 are checksum and counter (integrity, not analysed). Layout follows the MRR35 DBC. Whether the camera relays this or the |
| 0x3b2 | RADAR_TRACK_3b2 (MRR35 track template) | partial | 12.48 | 11/22 | 24-byte track-format frame at 12.5 Hz on bus 2, same DBC template as ACAN track 0x3b2. |
| 0x3b3 | RADAR_TRACK_3b3 | partial | 12.48 | 11/22 | 24-byte MRR35-format track slot (one of the 32 slots 0x3a5-0x3c4) carrying one radar track: state, longitudinal and lateral distance, relative speed and acceleration, per the DBC layout. The layout comes from the DBC fil |
| 0x3b4 | RADAR_TRACK_3b4 | partial | 12.48 | 11/22 | 24-byte MRR35-format track slot (one of the 32 slots 0x3a5-0x3c4) carrying one radar track: state, longitudinal and lateral distance, relative speed and acceleration, per the DBC layout. The layout comes from the DBC fil |
| 0x3b5 | RADAR_TRACK_3b5 | partial | 12.48 | 11/22 | MRR35-format radar track frame (RADAR_TRACK_3b5) on camera side, bus 2, about 12.48 Hz, 24 bytes. Layout is taken from the MRR35 DBC; the same layout is used by all 32 RADAR_TRACK messages in hyundai_mrr35_radar.dbc. No  |
| 0x3b6 | RADAR_TRACK_3b6 (MRR35 track template) | partial | 12.48 | 11/22 | 24-byte track-format frame at 12.5 Hz on bus 2, same DBC template as ACAN track 0x3b6. |
| 0x3b7 | RADAR_TRACK_951 | partial | 12.48 | 11/22 | MRR35 front-radar object track frame (24 bytes) on the camera-side bus 2 at about 12.5 Hz. Bytes 0-2 are checksum and counter (integrity, not analysed). Layout follows the MRR35 DBC. Whether the camera relays this or the |
| 0x3b8 | RADAR_TRACK_3b8 | partial | 12.48 | 11/22 | MRR35-format radar track frame (RADAR_TRACK_3b8) on camera side, bus 2, about 12.48 Hz, 24 bytes. Layout is taken from the MRR35 DBC; the same layout is used by all 32 RADAR_TRACK messages in hyundai_mrr35_radar.dbc. No  |
| 0x3b9 | RADAR_TRACK_3b9 | partial | 12.48 | 11/22 | MRR35-format radar track frame (RADAR_TRACK_3b9) on camera side, bus 2, about 12.48 Hz, 24 bytes. Layout is taken from the MRR35 DBC; the same layout is used by all 32 RADAR_TRACK messages in hyundai_mrr35_radar.dbc. No  |
| 0x3ba | RADAR_TRACK_954 | partial | 12.48 | 11/22 | MRR35 front-radar object track frame (24 bytes) on the camera-side bus 2 at about 12.5 Hz. Bytes 0-2 are checksum and counter (integrity, not analysed). Layout follows the MRR35 DBC. Whether the camera relays this or the |
| 0x3bb | RADAR_TRACK_3bb (MRR35 track template) | partial | 12.48 | 11/22 | 24-byte track-format frame at 12.5 Hz on bus 2, same DBC template as ACAN track 0x3bb. |
| 0x3bc | RADAR_TRACK_3bc | partial | 12.48 | 11/22 | 24-byte MRR35-format track slot (one of the 32 slots 0x3a5-0x3c4) carrying one radar track: state, longitudinal and lateral distance, relative speed and acceleration, per the DBC layout. The layout comes from the DBC fil |
| 0x3bd | RADAR_TRACK_3bd | partial | 12.48 | 11/22 | 24-byte MRR35-format track slot (one of the 32 slots 0x3a5-0x3c4) carrying one radar track: state, longitudinal and lateral distance, relative speed and acceleration, per the DBC layout. The layout comes from the DBC fil |
| 0x3be | RADAR_TRACK_3be (MRR35 track template) | partial | 12.48 | 11/22 | 24-byte track-format frame at 12.5 Hz on bus 2, same DBC template as ACAN track 0x3be. |
| 0x3bf | RADAR_TRACK_959 | partial | 12.48 | 11/22 | MRR35 front-radar object track frame (24 bytes) on the camera-side bus 2 at about 12.5 Hz. Bytes 0-2 are checksum and counter (integrity, not analysed). Layout follows the MRR35 DBC. Whether the camera relays this or the |
| 0x3c0 | RADAR_TRACK_3c0 | partial | 12.48 | 11/22 | MRR35-format radar track frame (RADAR_TRACK_3c0) on camera side, bus 2, about 12.48 Hz, 24 bytes. Layout is taken from the MRR35 DBC; the same layout is used by all 32 RADAR_TRACK messages in hyundai_mrr35_radar.dbc. No  |
| 0x3c1 | RADAR_TRACK_3c1 | partial | 12.48 | 11/22 | MRR35-format radar track frame (RADAR_TRACK_3c1) on camera side, bus 2, about 12.48 Hz, 24 bytes. Layout is taken from the MRR35 DBC; the same layout is used by all 32 RADAR_TRACK messages in hyundai_mrr35_radar.dbc. No  |
| 0x3c2 | RADAR_TRACK_962 | partial | 12.48 | 11/22 | MRR35 front-radar object track frame (24 bytes) on the camera-side bus 2 at about 12.5 Hz. Bytes 0-2 are checksum and counter (integrity, not analysed). Layout follows the MRR35 DBC. Whether the camera relays this or the |
| 0x3c3 | RADAR_TRACK_3c3 (MRR35 track template) | partial | 12.48 | 11/22 | 24-byte track-format frame at 12.5 Hz on bus 2, same DBC template as ACAN track 0x3c3. |
| 0x3c4 | RADAR_TRACK_3c4 | partial | 12.48 | 11/22 | MRR35-format radar track frame (RADAR_TRACK_3c4) on camera side, bus 2, about 12.48 Hz, 24 bytes. Layout is taken from the MRR35 DBC; the same layout is used by all 32 RADAR_TRACK messages in hyundai_mrr35_radar.dbc. No  |
| 0x3d0 | [camera-side 0x3d0, static content] | static | 12.48 | 11/22 | 32-byte camera-side frame whose only varying bytes are the integrity bytes 0-2. The rest is zero. README.md:19 lists 0x3d0 as a status frame with no sender attributed. |
| 0x3d1 | [unnamed camera-side 0x3d1] | static | 12.48 | 11/22 | 32-byte camera-side frame at 12.5 Hz, constant apart from the integrity bytes. The READY power-state byte the report reads from 0x3D1 (byte 3) is on bus 1 (STATIC_STARTUP.md:107), not here. |
| 0x3d2 | [camera-side 0x3d2 static] | static | 12.48 | 11/22 | 32-byte camera-side frame at about 12.5 Hz with only integrity bytes 0-2 changing, so static. |
| 0x3d3 | [CAM_BUS_0x3d3_static] | static | 12.48 | 11/22 | 32-byte bus 2 frame at 12.5 Hz. Only integrity bytes 0-2 change; the data bytes are constant (0 payload changes per minute). |
| 0x3d4 | [unnamed camera-side 0x3d4] | static | 12.48 | 11/22 | 32-byte camera-side frame at 12.5 Hz, constant apart from the integrity bytes. README.md:19 lists 0x3d4 with 0x3d0-0x3d1 and 0x500 as unattributed status frames on bus 0. |
| 0x500 | [camera-side 0x500 speed frame] | partial | 3.11 | 11/22 | 16-byte camera-side frame at about 3 Hz. LONG_COMMANDS.md:122 matches byte 3 to floor(vehicle speed in m/s) (stock 91 percent, openpilot copy 99.5 percent), and stock sends 127 in reverse. Bytes 0-2 are integrity fields. |
| 0x7d0 | [UDS 0x7D0 request on bus 2 (19 02 0D)] | diagnostic | 0.02 | 6/1 | Seven-frame ISO-TP diagnostic request on the camera-side bus 2 with the same payload as 0x7B7 on bus 1: 03 19 02 0D with 0x55 padding (UDS 0x19 DTC read). |

## Bus 128: openpilot-sent on ACAN

| addr | name | status | Hz | stock/long segs | summary |
|---|---|---|---|---|---|
| 0x100 | ACCELERATOR_BRAKE_ALT (opendbc name); openpilot-sent copy of 0x100 | partial | 99.61 | 0/607 | openpilot-sent copy of 0x100 (received key 0_256), about 100 Hz. It replaces the ADAS-ECU heartbeat on bus 0, since 0x100 is in the ACAN replaced list. Scan correlations with speed and angle compare our frame with our ow |
| 0x110 | LKAS_ALT (opendbc name); openpilot-sent copy of 0x110 | partial | 98.73 | 114/0 | openpilot-sent copy of 0x110 (received key 0_272 is not in this batch), about 100 Hz. It carries the LKA steering request: requested angle, torque and a system-state field. It is not in the 14 replaced ECAN frames or the |
| 0x362 | CAM_0x362 (opendbc name); openpilot-sent copy of 0x362 | partial | 16.4 | 114/205 | openpilot-sent copy of 0x362 (received key 0_866 is not in this batch), about 16 Hz. It carries camera lane-line status and bytes 3-31 that the DBC leaves unnamed. It is not in the 14 replaced ECAN frames or the ACAN 0x1 |
| 0x500 | [ACAN_SPEED_0x500 (openpilot-sent copy)] | decoded | 4.98 | 0/607 | Copy of ACAN 0x500 that openpilot transmits, one of the two ACAN frames it replaces (with 0x100). Byte 3 carries vehicle speed in m/s, and the rest of the payload is zero. |

## Bus 129: openpilot-sent on ECAN

| addr | name | status | Hz | stock/long segs | summary |
|---|---|---|---|---|---|
| 0x0cb | LFA_ALT | decoded | 99.61 | 0/607 | openpilot-sent copy of 0xCB (LFA_ALT) on bus 1, 24 bytes at about 100 Hz. It replaces the ADAS-ECU frame 0xCB on the main ECAN; the received key is 1_203, which is not in this worklist. The steering angle request is the  |
| 0x12a | LFA (opendbc name); openpilot-sent copy of 0x12A | partial | 99.61 | 0/607 | openpilot-sent copy of 0x12A (received key 1_298), about 100 Hz. It is one of the 14 PE-replaced ECAN frames. It carries the LFA lane-keep state (on, standby, active, fault), lane-recognition state and the steering-wheel |
| 0x160 | ADRV_0x160 (openpilot-sent copy) | partial | 49.81 | 0/607 | Copy of ECAN 0x160 that openpilot sends in place of the ADAS ECU. The DBC names one 2-bit field (AEB_SETTING). The report ties bit 102 of the stock frame to the general "ADAS system fault present" flag. The ECU frame sto |
| 0x161 | CCNC_0x161 (opendbc name); openpilot-sent copy of 0x161 | partial | 19.92 | 0/607 | openpilot-sent copy of 0x161 (received key 1_353), the cluster HUD frame that carries set speed, cruise state, lead distance and icons. It is one of the 14 PE-replaced ECAN frames. Per the HUD report, our emulated frame  |
| 0x162 | CCNC_0x162 (openpilot-sent copy) | partial | 19.92 | 0/607 | Copy of the cluster frame 0x162 that openpilot sends in place of the ADAS ECU. It carries the speed-limit value, the sign flash and the extra sign (STOP = 8), and lead-object distance for the cluster. |
| 0x1a0 | SCC_CONTROL (openpilot-sent copy of 0x1a0) | partial | 49.81 | 0/607 | openpilot-sent copy of 0x1a0, which replaces the ECAN 0x1A0 frame from the ADAS ECU (received key 1_416). The SCC_CONTROL DBC layout gives the object distance, relative speed and ACC mode. Its scan correlations (cruise f |
| 0x1ba | ADAS_CMD_50_50ms (openpilot-sent copy) | partial | 19.92 | 0/607 | Copy of the 0x1BA blind-spot and corner-alert command frame, which openpilot sends in place of the ADAS ECU. The report says BCA_Sta follows gear (1 in D, 0 in P/R), and the copy sets the BCW overlap bit 32 in many frame |
| 0x1da | ADRV_0x1da (openpilot-sent copy of 0x1da) | static | 1.0 | 0/607 | openpilot-sent copy of 0x1da, a replaced ADAS-ECU frame. The body is constant: the DBC names SET_ME_22 and SET_ME_41 point to fixed values. The report found no state content in the stock 0x1DA across 818 segments. |
| 0x1e0 | LFAHDA_CLUSTER (openpilot-sent copy of 0x1e0) | partial | 19.92 | 0/607 | openpilot-sent copy of 0x1e0, a replaced ADAS-ECU frame that drives cluster icons. Apart from integrity bytes 0-2, the sent body is constant in the log. |
| 0x1e5 | BLINDSPOTS_FRONT_CORNER_1 (openpilot-sent copy) | partial | 19.92 | 0/607 | Copy of the 0x1E5 corner/reverse status frame, which openpilot sends in place of the ADAS ECU. The report documents the reverse state bits and a low-speed flag from the stock frame. In the logged openpilot versions the r |
| 0x1ea | ADRV_0x1ea (openpilot-sent copy of 0x1ea) | partial | 19.92 | 0/607 | openpilot-sent copy of 0x1ea, a replaced ADAS-ECU frame. The body is constant (DBC names SET_ME_1C and NEW_SIGNAL fields). In stock segments the report links fault bits to ADAS faults. |
| 0x200 | ADRV_0x200 (openpilot-sent copy of 0x200) | partial | 19.92 | 0/607 | openpilot-sent copy of 0x200, a replaced ADAS-ECU frame. Body is constant apart from integrity bytes; DBC names SET_ME_E1 and SET_ME_3A are fixed values. |
| 0x345 | ADRV_0x345 | named_only | 4.98 | 0/607 | openpilot-sent copy of 0x345 on bus 1, 8 bytes at about 5 Hz. It replaces the ADAS-ECU frame 0x345 on the main ECAN (received key 1_345 is not in this worklist). The DBC defines only SET_ME_15, so the payload meaning is  |
| 0x38c | [openpilot-sent 0x38c, static] | static | 4.98 | 0/607 | openpilot-sent copy of 0x38C on bus 1, 32 bytes at about 5 Hz. It replaces the ECAN 0x38C frame (received key 1_908 is not in this worklist). Payload content is static apart from integrity bytes 0-2. |
| 0x730 | [openpilot-sent UDS request to ADAS ECU 0x730] | diagnostic | 1.0 | 0/607 | openpilot-sent copy of 0x730, the ADAS ECU diagnostic request address. Payloads are ISO-TP single frames carrying UDS services: 0x10 session control, 0x28 communication control and 0x3E tester-present with suppressed res |

## Field details

### 0x100 (bus 0) ACCELERATOR_BRAKE_ALT (opendbc name); README decode is the working one
- `bytes 4-5 (s16 LE)` yaw rate, 0.01 deg/s (high; README.md:52-66 table (IMU_YawRtVal r=0.9998; replay median err 0.07 deg/s))
- `bytes 6-7 (s16 LE)` steering angle, 0.1 deg (about 0.6 deg offset vs MDPS) (high; README.md:52-66 table (MDPS angle r=0.9999))
- `bytes 8-9 (s16 LE)` vehicle speed, 0.01 m/s, negative in reverse (high; README.md:52-66 (front wheel mean r=0.9999); LONG_COMMANDS.md:114 (speed goes negative in R); scan gps.speed ~ bits 67:9 signed r=+0.967)
- `bytes 14-15 (s16 LE)` yaw/lateral term, about 2.9 per deg/s (not exact) (low; README.md:52-66 table (IMU yaw r=0.998, not exact))
- `byte 16` gear: D=0x55, R=0x74, N=0x64/0x65, P=0x04 or 0x00 (P unverified) (medium; LONG_COMMANDS.md:114 (gearD bit 128 r=0.98, R bit 133 r=0.985); scan gearD ~ bits 128:1 r=+0.961; LONG_COMMANDS.md:132 says the P values still need confirming)
- `byte 20 bit 3 (mask 0x08)` unexplained flag, 94% in P and 33% when engaged, never set by our PE (low; LONG_COMMANDS.md:114; README.md:64 (bit 3 unexplained))
- `byte 20 (0xA0 pattern)` cruise engaged with no gas pedal (0xA0 seen in 100% agreement) (medium; README.md:63)
- openpilot relevance: Central to PE long: openpilot emits a copy on bus 128 at 100 Hz to replace the ADAS heartbeat. Speed, yaw and steer fields feed the car side. Gear byte 16 needs P confirmed before openpilot can read it reliably.
- open: DBC conflict: ACCELERATOR_BRAKE_ALT puts BRAKE_PRESSED at bit 32 (byte 4 bit 0) and ACCELERATOR_PEDAL_PRESSED at bit 176 (byte 22 bit 0), but README gives bytes 4-5 as yaw rate and byte 22 is not in the varying set. The DBC length is 32 bytes against 24 observed. Byte 12-13 (0x1FFF invalid) meaning is undecoded. Byte 20 bit 3 has no meaning. Measured rate is 90 Hz against the 100 Hz in README.md:18.

### 0x110 (bus 0) LKAS_ALT
- `24:3 (LE)` LKA_OptUsmSta, LKA mode/status (low; hyundai_canfd.dbc LKAS_ALT (not checked against data))
- `27:3 (LE)` LKA_RcgSta, lane recognition status (low; hyundai_canfd.dbc LKAS_ALT; HUD_FINDINGS.md:61 cites LKA_RcgSta on 0x12a instead)
- `41:11 (LE)` StrTqReqVal, steering torque request (low; hyundai_canfd.dbc LKAS_ALT)
- `52:2 / 54:2 (LE)` ActToiSta / ToiFltSta, torque intervention state and fault (low; hyundai_canfd.dbc LKAS_ALT; STATIC_STARTUP.md:93-99 fault segments)
- `unknown` Wheel-angle echo that mirrors the actual wheel angle (medium; STATIC_STARTUP.md:94 (report only; byte not located))
- openpilot relevance: Carries the camera LKAS state and torque request that openpilot must understand. STATIC_STARTUP.md:93 says the 0x110 was spoofed by openpilot in build 7e622f1, so it is a candidate for emulation.
- open: Which bytes hold the angle echo; whether 0x110 is in the replaced-frame set in any build (the list of 14 plus 0x100 and 0x500 does not include it); the 0x110 fault pattern (STATIC_STARTUP.md:99) is still unexplained.

### 0x165 (bus 0) [SPAS1? length mismatch]
- `byte 3` camera status: 0x02 normal, 0x1B in the type-B fault routes (medium; STATIC_STARTUP.md:17, :78)
- `byte 7` 0x02 normal, 0x07 in the same fault routes (medium; STATIC_STARTUP.md:78)
- `bytes 0-2` integrity field (CRC16 + counter on a >8-byte CAN-FD frame); not analysed (high; fact likely_crc_counter_bytes)
- openpilot relevance: Not in the 14 replaced frames or ACAN 0x100/0x500, so openpilot does not send it. It is a camera fault indicator that could explain the startup ADAS fault, if the bus is confirmed.
- open: Fact sheet puts 0x165 on bus 0 (ACAN), but the report cites it as bus 2 at STATIC_STARTUP.md:60 and :78. A canq changes check on bus 0 showed only b3=02 and b7=02 in the first events, so the bus is unresolved. Meaning of 0x1B and 0x07 is unknown.

### 0x230 (bus 0) [ACAN 0x230 16-byte status]
- openpilot relevance: none known
- open: No DBC or report mention. Payload semantics need a field scan.

### 0x235 (bus 0) [ACAN_0x235_unnamed]
- openpilot relevance: none known; not used by openpilot or the reports
- open: Which ECU sends it and what the data bytes mean. Byte 3 takes only 00/23/24/28 and may be a mode field, but that is unchecked. Bytes 8-23 carry a constant block that is also in the 0x23x family samples (bus 0 0x235, 0x23d, 0x23f, 0x243, 0x248); bytes 24-31 are zero. Bytes 0-2 are integrity.

### 0x236 (bus 0) [ACAN 0x236 32-byte block]
- openpilot relevance: Unknown; could be an object list or lane data.
- open: No DBC, no report mention, no correlation scan. Field layout unknown.

### 0x237 (bus 0) [ACAN 0x237, no DBC]
- openpilot relevance: none established
- open: Meaning of all content bytes, sender, and its role in the ADAS-private ACAN group (0x237, 0x238, 0x245, 0x246, 0x361-0x363).

### 0x238 (bus 0) [ACAN 0x238, no DBC]
- openpilot relevance: none established
- open: Field meanings, sender. Byte 3 two-value split is unexplained.

### 0x239 (bus 0) [ACAN 0x239 32-byte block]
- openpilot relevance: Unknown.
- open: The name DAS_lanes in tesla_can.dbc is a different car. Do not adopt it for this Hyundai frame.

### 0x23a (bus 0) [ACAN_0x23a_unnamed]
- openpilot relevance: none known
- open: Sender and meaning. Byte 3 is 00 or 23 only, the same pattern as 0x23d and 0x23f. Bytes 0-2 are integrity.

### 0x23b (bus 0) [unnamed ACAN 0x23b]
- `bytes 0-2` integrity field (CRC16 + counter on a >8-byte CAN-FD frame); not analysed (high; fact likely_crc_counter_bytes)
- `bytes 4-23` vary (flip rate 0.1-0.37 on most bytes); no decoded meaning (low; fact varying_bytes; no scan or report match)
- openpilot relevance: None known. Not in the replaced list; opendbc does not use it.
- open: What this 0x23x family carries and which ECU sends it. Whether the shared constant block is a version or config tail. Whether it is the same data as the camera-side copies.

### 0x23c (bus 0) [unnamed ACAN 0x23c]
- `bytes 0-2` integrity field (CRC16 + counter on a >8-byte CAN-FD frame); not analysed (high; fact likely_crc_counter_bytes)
- `bytes 4-23` vary (flip rate 0.06-0.28); no decoded meaning (low; fact varying_bytes; no scan or report match)
- openpilot relevance: None known. Not in the replaced list; opendbc does not use it.
- open: Same as 0x23b: content, sender, and whether the constant tail is meaningful.

### 0x23d (bus 0) [ACAN_0x23d_unnamed]
- openpilot relevance: none known
- open: Meaning of all data bytes. Byte 3 is 00 or 23 only. Bytes 0-2 are integrity.

### 0x23e (bus 0) [ACAN 0x23e 32-byte slow block]
- openpilot relevance: Unknown.
- open: No DBC or report mention; which bytes carry the slow-changing data is unresolved.

### 0x23f (bus 0) [ACAN_0x23f_unnamed]
- openpilot relevance: none known
- open: Which state or event changes the rare bytes 4-22. Bytes 0-2 are integrity. Byte 3 is 00 or 23 only.

### 0x240 (bus 0) [RADAR_0x240? length mismatch]
- openpilot relevance: Unknown; not used by openpilot per the fact sheet.
- open: No signal definitions. Needs a field scan to name anything.

### 0x241 (bus 0) [unnamed ACAN 0x241]
- `bytes 0-2` integrity field (CRC16 + counter on a >8-byte CAN-FD frame); not analysed (high; fact likely_crc_counter_bytes)
- `byte 5` three values: 0x00, 0x16, 0x40 (low; fact top values)
- `byte 6` two values: 0x00, 0x51 (low; fact top values)
- `byte 19` two values: 0x3a, 0x9d (low; fact top values)
- openpilot relevance: None known.
- open: Which state each enumerated byte encodes; the sender.

### 0x242 (bus 0) [unnamed ACAN 0x242]
- `bytes 0-2` integrity field (CRC16 + counter on a >8-byte CAN-FD frame); not analysed (high; fact likely_crc_counter_bytes)
- `bytes 3-31` constant over the logs (high; fact varying_bytes empty apart from bytes 0-2)
- openpilot relevance: None known.
- open: Whether the constant payload matters to the ADAS ECU (for example as a presence or ID frame).

### 0x243 (bus 0) [ACAN_0x243_static]
- openpilot relevance: none known; a constant frame does not need to be replicated for the car to see a valid one
- open: Whether the constant payload differs in other cars or states. Not seen in any report.

### 0x244 (bus 0) [ACAN 0x244 static]
- open: None significant.

### 0x245 (bus 0) [ACAN 0x245, static content]
- openpilot relevance: none (no content)
- open: Whether a constant body is a status keep-alive; sender unknown.

### 0x246 (bus 0) [ACAN 0x246, static content]
- openpilot relevance: none (no content)
- open: Sender unknown; constant body.

### 0x247 (bus 0) [ACAN 0x247 static]
- open: None significant.

### 0x248 (bus 0) [ACAN_0x248_static]
- openpilot relevance: none known
- open: Whether the constant payload differs in other cars or states.

### 0x360 (bus 0) [ACAN 0x360 32-byte status]
- openpilot relevance: Unknown.
- open: The report mention at MEDIA_HUD.md:65 is about the bus-1 0x360 frame, not this one.

### 0x361 (bus 0) [ACAN 0x361, no DBC]
- `byte 4 (and 6, 9, 18, 22, 26, 30)` Low-cardinality bytes that step by one (for example byte 4 takes 08, 09, 0a). Possible counter or enumeration; not verified. (low; fact sheet varying_bytes distinct counts (3-4 values each))
- openpilot relevance: none established
- open: Whether the stepped bytes are counters; the other varying bytes (3, 5, 8, 12, 16, 20, 24, 28) have no mapping.

### 0x362 (bus 0) CAM_0x362
- `56:2 LE` LEFT_LANE_LINE, 2-bit value 0-3 (medium; hyundai_canfd.dbc (CAM_0x362) SG LEFT_LANE_LINE 56|2; byte 7 takes 00/01/03 in the fact sheet)
- `60:2 LE` RIGHT_LANE_LINE, 2-bit value 0-3 (low; hyundai_canfd.dbc (CAM_0x362) SG RIGHT_LANE_LINE 60|2; not checked against data)
- `0:16 and 16:8` Integrity: DBC CHECKSUM and COUNTER bytes. Not analysed. (high; hyundai_canfd.dbc BO 866 layout; fact likely_crc_counter_bytes [0,1,2])
- openpilot relevance: Lane-line state from the camera. opendbc uses this message (used_by_opendbc_hyundai true). Relevant if lane-line confidence is needed beyond LKAS.
- open: Right-lane field and BYTE3..BYTE31 meanings unmapped. Origin on ACAN (stock camera or openpilot spoof) per segment.

### 0x363 (bus 0) [ACAN 0x363, no DBC]
- openpilot relevance: none established
- open: Field meanings; whether bytes 12/14 and 13/15 are paired values.

### 0x364 (bus 0) [ACAN 0x364 32-byte status]
- openpilot relevance: Unknown.
- open: The fact sheet has no DBC name. The Palisade DBC has ALERTS_364 with DAW_Status and DAW_Warning, but it is a different model file and not confirmed for this car.

### 0x365 (bus 0) [unnamed ACAN 0x365]
- `bytes 0-2` integrity field (CRC16 + counter on a >8-byte CAN-FD frame); not analysed (high; fact likely_crc_counter_bytes)
- `bytes 3-31` constant over the logs (high; fact varying_bytes empty apart from bytes 0-2)
- openpilot relevance: None known.
- open: Purpose; nothing in the logs varies, so it may be an ID or config frame.

### 0x366 (bus 0) [unnamed ACAN 0x366]
- `bytes 0-2` integrity field (CRC16 + counter on a >8-byte CAN-FD frame); not analysed (high; fact likely_crc_counter_bytes)
- `bytes 3-31` constant over the logs (high; fact varying_bytes empty apart from bytes 0-2)
- openpilot relevance: None known.
- open: Purpose, as for 0x365.

### 0x380 (bus 0) ADAS_0x380 (opendbc, STOP_SIGN)
- `83:1 (byte 10 bit 3, mask 0x08)` STOP_SIGN flag (DBC name only) (medium; opendbc hyundai_canfd.dbc ADAS_0x380 STOP_SIGN 83|1; byte 10 = 0x08 at rare moments (fact top values 00/08/13))
- `byte 12` rare values 00/19, no meaning found (low; fact sheet varying bytes (distinct 2, flip rate 0.0))
- openpilot relevance: openpilot uses this message in opendbc (ADAS_0x380 used by the Hyundai car interface). The stop-sign flag could matter for long control.
- open: Whether byte 10 bit 3 really tracks stop signs: the 0x08 event count in this sample is unchecked. MEDIA_HUD.md:65 lists 0x380 among 2-4 bit states, with no detail.

### 0x395 (bus 0) [ACAN 0x395 speed-correlated status]
- `bits 49:9 (scan convention, bytes 6-7)` speed-like value; correlates with vEgo (r=+0.997), vEgoRaw (r=+0.997) and gps.speed (r=+0.992) (medium; canq scan correlations for 0x395 (fact sheet))
- openpilot relevance: A second vehicle-speed source on the ADAS bus, if its scale is confirmed.
- open: Scale and units not confirmed; other varying bytes (9, 10) unexplained; sender not attributed.

### 0x3a0 (bus 0) [ACAN 0x3a0 32-byte status]
- openpilot relevance: Unknown.
- open: No DBC and no correlation hit. Sender and meaning unresolved.

### 0x3a5 (bus 0) RADAR_TRACK_3a5 (MRR35 radar track)
- `0:16 (LE)` checksum (integrity, bytes 0-1, not analysed) (high; hyundai_mrr35_radar.dbc RADAR_TRACK_3a5 CHECKSUM 0|16)
- `16:8 (LE)` counter (integrity, byte 2, not analysed) (high; hyundai_mrr35_radar.dbc COUNTER 16|8)
- `54:3` STATE (track state, values 0-7) (medium; hyundai_mrr35_radar.dbc STATE 54|3; name only, values not checked)
- `63:12 (LE, unsigned)` LONG_DIST, longitudinal distance, 0.05 m (medium; hyundai_mrr35_radar.dbc LONG_DIST 63|12 scale 0.05)
- `76:12 (LE, signed)` LAT_DIST, lateral distance, 0.05 units (medium; hyundai_mrr35_radar.dbc LAT_DIST 76|12@1- scale 0.05)
- `88:14 (LE, signed)` REL_SPEED, relative speed, 0.01 units (medium; hyundai_mrr35_radar.dbc REL_SPEED 88|14@1- scale 0.01)
- `104:13 (LE, signed)` LAT_DIST_ACCEL, lateral acceleration term (low; hyundai_mrr35_radar.dbc LAT_DIST_ACCEL 104|13@1-)
- `118:10 (LE, signed)` REL_ACCEL, relative acceleration, 0.02 units (medium; hyundai_mrr35_radar.dbc REL_ACCEL 118|10@1- scale 0.02)
- openpilot relevance: Radar tracks that openpilot would use if the radar stays available. README.md:24 says radarUnavailable=True. The MRR35 format is what StarPilot's radar interface reads.
- open: Units of the DBC fields are not stated. Many other DBC signals (NEW_SIGNAL_*) are unnamed. Whether this track's numbers match the live radar (not checked). Whether the track survives in the handover (README.md:32).

### 0x3a6 (bus 0) RADAR_TRACK_3a6 (MRR35 radar track)
- `0:16 and 16:8` integrity (checksum and counter), not analysed (high; hyundai_mrr35_radar.dbc RADAR_TRACK_3a6 template (same as 3a5))
- `54:3` STATE (track state) (medium; hyundai_mrr35_radar.dbc block at line 78 (same offset as 3a5))
- `63:12 unsigned` LONG_DIST, 0.05 m (medium; hyundai_mrr35_radar.dbc line 80)
- `88:14 signed` REL_SPEED, 0.01 units (medium; hyundai_mrr35_radar.dbc line 82)
- openpilot relevance: Same role as 0x3a5 for a second track; radar_tracks input if the MRR35 path is used.
- open: Track-slot mapping (which physical target) not checked. Units not in DBC. Live values not compared with radar data.

### 0x3a7 (bus 0) RADAR_TRACK_935
- `63:12 (LE, DBC @1)` LONG_DIST, longitudinal distance, 0.05 m per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `76:12 (LE signed)` LAT_DIST, lateral distance, 0.05 m per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `88:14 (LE signed)` REL_SPEED, relative speed, 0.01 m/s per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `104:13 (LE signed)` LAT_DIST_ACCEL, lateral acceleration term, 1 per count (low; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `118:10 (LE signed)` REL_ACCEL, relative acceleration, 0.02 per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `54:3 (DBC big-endian start 54)` STATE, track state (low; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- openpilot relevance: Object track (distance, relative speed, accel) for a lead or nearby object if openpilot reads it; opendbc does not use this DBC per the fact sheet.
- open: Slot-to-object mapping and NEW_SIGNAL_* bits are unnamed; layout taken from the DBC and not validated against the log in this pass.

### 0x3a8 (bus 0) RADAR_TRACK_3a8
- `0:16 and 16:8` Integrity: DBC CHECKSUM (0|16) and COUNTER (16|8). Not analysed. (high; hyundai_mrr35_radar.dbc:130-131)
- `63:12 LE` LONG_DIST, longitudinal distance to track, unsigned, 0.05 m/bit (medium; hyundai_mrr35_radar.dbc:140 (same layout in all 32 RADAR_TRACK messages); spot-decode of one bus 0 0x3a8 sample gives 34.6 m)
- `76:12 LE signed` LAT_DIST, lateral distance, signed, 0.05 m/bit (medium; hyundai_mrr35_radar.dbc:141; spot-decode 11.85 m on the same sample)
- `88:14 LE signed` REL_SPEED, relative speed, signed, 0.01 m/s per bit (medium; hyundai_mrr35_radar.dbc:142; spot-decode -25.8 m/s on the same sample)
- `54:3 (big-endian in DBC)` STATE, track state (value set not mapped) (low; hyundai_mrr35_radar.dbc:138)
- `104:13 LE signed and 118:10 LE signed` LAT_DIST_ACCEL and REL_ACCEL (0.02 m/s2 per bit), DBC names only (low; hyundai_mrr35_radar.dbc:144-145)
- openpilot relevance: Front-radar track source, one per track slot; README.md:32 lists these tracks as something to confirm survives. Possible object input for longitudinal and lead logic, not validated here.
- open: Track slot ID, lane and the NEW_SIGNAL fields are unnamed. The layout needs a scan against a known lead vehicle before use.

### 0x3a9 (bus 0) RADAR_TRACK_3a9
- `0:16 and 16:8` Integrity: DBC CHECKSUM (0|16) and COUNTER (16|8). Not analysed. (high; hyundai_mrr35_radar.dbc:130-131)
- `63:12 LE` LONG_DIST, longitudinal distance to track, unsigned, 0.05 m/bit (medium; hyundai_mrr35_radar.dbc:140 (same layout in all 32 RADAR_TRACK messages); spot-decode of one bus 0 0x3a8 sample gives 34.6 m)
- `76:12 LE signed` LAT_DIST, lateral distance, signed, 0.05 m/bit (medium; hyundai_mrr35_radar.dbc:141; spot-decode 11.85 m on the same sample)
- `88:14 LE signed` REL_SPEED, relative speed, signed, 0.01 m/s per bit (medium; hyundai_mrr35_radar.dbc:142; spot-decode -25.8 m/s on the same sample)
- `54:3 (big-endian in DBC)` STATE, track state (value set not mapped) (low; hyundai_mrr35_radar.dbc:138)
- `104:13 LE signed and 118:10 LE signed` LAT_DIST_ACCEL and REL_ACCEL (0.02 m/s2 per bit), DBC names only (low; hyundai_mrr35_radar.dbc:144-145)
- openpilot relevance: Front-radar track source, one per track slot; README.md:32 lists these tracks as something to confirm survives. Possible object input for longitudinal and lead logic, not validated here.
- open: Track slot ID, lane and the NEW_SIGNAL fields are unnamed. The layout needs a scan against a known lead vehicle before use.

### 0x3aa (bus 0) RADAR_TRACK_938
- `63:12 (LE, DBC @1)` LONG_DIST, longitudinal distance, 0.05 m per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `76:12 (LE signed)` LAT_DIST, lateral distance, 0.05 m per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `88:14 (LE signed)` REL_SPEED, relative speed, 0.01 m/s per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `104:13 (LE signed)` LAT_DIST_ACCEL, lateral acceleration term, 1 per count (low; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `118:10 (LE signed)` REL_ACCEL, relative acceleration, 0.02 per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `54:3 (DBC big-endian start 54)` STATE, track state (low; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- openpilot relevance: Object track (distance, relative speed, accel) for a lead or nearby object if openpilot reads it; opendbc does not use this DBC per the fact sheet.
- open: Slot-to-object mapping and NEW_SIGNAL_* bits are unnamed; layout taken from the DBC and not validated against the log in this pass.

### 0x3ab (bus 0) RADAR_TRACK_3ab (MRR35 radar track)
- `0:16 and 16:8` integrity, not analysed (high; hyundai_mrr35_radar.dbc RADAR_TRACK_3ab template)
- `54:3` STATE (track state) (medium; hyundai_mrr35_radar.dbc template offset (as 0x3a5))
- `63:12 unsigned` LONG_DIST, 0.05 m (medium; hyundai_mrr35_radar.dbc template offset)
- `88:14 signed` REL_SPEED, 0.01 units (medium; hyundai_mrr35_radar.dbc template offset)
- openpilot relevance: Track input from the MRR35 radar, same role as 0x3a5.
- open: Whether this slot is populated in typical driving. Units and live values not checked.

### 0x3ac (bus 0) RADAR_TRACK_3ac
- `bytes 0-2` integrity field (CRC16 + counter on a >8-byte CAN-FD frame); not analysed (high; fact likely_crc_counter_bytes)
- `54:3 (DBC Motorola)` STATE, track state 0-7 (DBC name only) (low; hyundai_mrr35_radar.dbc BO_ block)
- `63:12 (LE, unsigned)` LONG_DIST, longitudinal distance, scale 0.05 m (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- `76:12 (LE, signed)` LAT_DIST, lateral distance, scale 0.05 m (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- `88:14 (LE, signed)` REL_SPEED, relative speed, scale 0.01 (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- `104:13 (LE, signed)` LAT_DIST_ACCEL, scale 1 (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- `118:10 (LE, signed)` REL_ACCEL, relative acceleration, scale 0.02 (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- openpilot relevance: Would give lead/track data if decoded. README.md:24 says StarPilot sets radarUnavailable=True for this car. opendbc does not use this DBC (used_by_opendbc_hyundai=false).
- open: Track-to-object mapping and validity flags not verified. The DBC layout was not checked against these logs. Bytes 16-23 are not in the DBC (byte 16 takes 6 values, 17-23 are constant).

### 0x3ad (bus 0) RADAR_TRACK_3ad
- `bytes 0-2` integrity field (CRC16 + counter on a >8-byte CAN-FD frame); not analysed (high; fact likely_crc_counter_bytes)
- `54:3 (DBC Motorola)` STATE, track state 0-7 (DBC name only) (low; hyundai_mrr35_radar.dbc BO_ block)
- `63:12 (LE, unsigned)` LONG_DIST, longitudinal distance, scale 0.05 m (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- `76:12 (LE, signed)` LAT_DIST, lateral distance, scale 0.05 m (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- `88:14 (LE, signed)` REL_SPEED, relative speed, scale 0.01 (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- `104:13 (LE, signed)` LAT_DIST_ACCEL, scale 1 (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- `118:10 (LE, signed)` REL_ACCEL, relative acceleration, scale 0.02 (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- openpilot relevance: As for 0x3ac: a radar track slot that would give lead/track data if decoded. opendbc does not use it.
- open: As for 0x3ac: layout unverified on logs; bytes 16 (8 values) and 17-23 not in the DBC.

### 0x3ae (bus 0) RADAR_TRACK_3ae (MRR35 radar track)
- `0:16 and 16:8` integrity, not analysed (high; hyundai_mrr35_radar.dbc RADAR_TRACK_3ae template)
- `54:3` STATE (track state) (medium; hyundai_mrr35_radar.dbc template offset)
- `63:12 unsigned` LONG_DIST, 0.05 m (medium; hyundai_mrr35_radar.dbc template offset)
- `88:14 signed` REL_SPEED, 0.01 units (medium; hyundai_mrr35_radar.dbc template offset)
- openpilot relevance: Track input from the MRR35 radar.
- open: Units and live check as for 0x3a5.

### 0x3af (bus 0) RADAR_TRACK_943
- `63:12 (LE, DBC @1)` LONG_DIST, longitudinal distance, 0.05 m per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `76:12 (LE signed)` LAT_DIST, lateral distance, 0.05 m per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `88:14 (LE signed)` REL_SPEED, relative speed, 0.01 m/s per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `104:13 (LE signed)` LAT_DIST_ACCEL, lateral acceleration term, 1 per count (low; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `118:10 (LE signed)` REL_ACCEL, relative acceleration, 0.02 per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `54:3 (DBC big-endian start 54)` STATE, track state (low; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- openpilot relevance: Object track (distance, relative speed, accel) for a lead or nearby object if openpilot reads it; opendbc does not use this DBC per the fact sheet.
- open: Slot-to-object mapping and NEW_SIGNAL_* bits are unnamed; layout taken from the DBC and not validated against the log in this pass.

### 0x3b0 (bus 0) RADAR_TRACK_3b0
- `0:16 and 16:8` Integrity: DBC CHECKSUM (0|16) and COUNTER (16|8). Not analysed. (high; hyundai_mrr35_radar.dbc:130-131)
- `63:12 LE` LONG_DIST, longitudinal distance to track, unsigned, 0.05 m/bit (medium; hyundai_mrr35_radar.dbc:140 (same layout in all 32 RADAR_TRACK messages); spot-decode of one bus 0 0x3a8 sample gives 34.6 m)
- `76:12 LE signed` LAT_DIST, lateral distance, signed, 0.05 m/bit (medium; hyundai_mrr35_radar.dbc:141; spot-decode 11.85 m on the same sample)
- `88:14 LE signed` REL_SPEED, relative speed, signed, 0.01 m/s per bit (medium; hyundai_mrr35_radar.dbc:142; spot-decode -25.8 m/s on the same sample)
- `54:3 (big-endian in DBC)` STATE, track state (value set not mapped) (low; hyundai_mrr35_radar.dbc:138)
- `104:13 LE signed and 118:10 LE signed` LAT_DIST_ACCEL and REL_ACCEL (0.02 m/s2 per bit), DBC names only (low; hyundai_mrr35_radar.dbc:144-145)
- openpilot relevance: Front-radar track source, one per track slot; README.md:32 lists these tracks as something to confirm survives. Possible object input for longitudinal and lead logic, not validated here.
- open: Track slot ID, lane and the NEW_SIGNAL fields are unnamed. The layout needs a scan against a known lead vehicle before use.

### 0x3b1 (bus 0) RADAR_TRACK_3b1
- `0:16 and 16:8` Integrity: DBC CHECKSUM (0|16) and COUNTER (16|8). Not analysed. (high; hyundai_mrr35_radar.dbc:130-131)
- `63:12 LE` LONG_DIST, longitudinal distance to track, unsigned, 0.05 m/bit (medium; hyundai_mrr35_radar.dbc:140 (same layout in all 32 RADAR_TRACK messages); spot-decode of one bus 0 0x3a8 sample gives 34.6 m)
- `76:12 LE signed` LAT_DIST, lateral distance, signed, 0.05 m/bit (medium; hyundai_mrr35_radar.dbc:141; spot-decode 11.85 m on the same sample)
- `88:14 LE signed` REL_SPEED, relative speed, signed, 0.01 m/s per bit (medium; hyundai_mrr35_radar.dbc:142; spot-decode -25.8 m/s on the same sample)
- `54:3 (big-endian in DBC)` STATE, track state (value set not mapped) (low; hyundai_mrr35_radar.dbc:138)
- `104:13 LE signed and 118:10 LE signed` LAT_DIST_ACCEL and REL_ACCEL (0.02 m/s2 per bit), DBC names only (low; hyundai_mrr35_radar.dbc:144-145)
- openpilot relevance: Front-radar track source, one per track slot; README.md:32 lists these tracks as something to confirm survives. Possible object input for longitudinal and lead logic, not validated here.
- open: Track slot ID, lane and the NEW_SIGNAL fields are unnamed. The layout needs a scan against a known lead vehicle before use.

### 0x3b2 (bus 0) RADAR_TRACK_946
- `63:12 (LE, DBC @1)` LONG_DIST, longitudinal distance, 0.05 m per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `76:12 (LE signed)` LAT_DIST, lateral distance, 0.05 m per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `88:14 (LE signed)` REL_SPEED, relative speed, 0.01 m/s per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `104:13 (LE signed)` LAT_DIST_ACCEL, lateral acceleration term, 1 per count (low; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `118:10 (LE signed)` REL_ACCEL, relative acceleration, 0.02 per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `54:3 (DBC big-endian start 54)` STATE, track state (low; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- openpilot relevance: Object track (distance, relative speed, accel) for a lead or nearby object if openpilot reads it; opendbc does not use this DBC per the fact sheet.
- open: Slot-to-object mapping and NEW_SIGNAL_* bits are unnamed; layout taken from the DBC and not validated against the log in this pass.

### 0x3b3 (bus 0) RADAR_TRACK_3b3 (MRR35 radar track)
- `0:16 and 16:8` integrity, not analysed (high; hyundai_mrr35_radar.dbc RADAR_TRACK_3b3 template)
- `54:3` STATE (track state) (medium; hyundai_mrr35_radar.dbc template offset)
- `63:12 unsigned` LONG_DIST, 0.05 m (medium; hyundai_mrr35_radar.dbc template offset)
- `88:14 signed` REL_SPEED, 0.01 units (medium; hyundai_mrr35_radar.dbc template offset)
- openpilot relevance: Track input from the MRR35 radar.
- open: Units and live check as for 0x3a5.

### 0x3b4 (bus 0) RADAR_TRACK_3b4
- `bytes 0-2` integrity field (CRC16 + counter on a >8-byte CAN-FD frame); not analysed (high; fact likely_crc_counter_bytes)
- `54:3 (DBC Motorola)` STATE, track state 0-7 (DBC name only) (low; hyundai_mrr35_radar.dbc BO_ block)
- `63:12 (LE, unsigned)` LONG_DIST, longitudinal distance, scale 0.05 m (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- `76:12 (LE, signed)` LAT_DIST, lateral distance, scale 0.05 m (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- `88:14 (LE, signed)` REL_SPEED, relative speed, scale 0.01 (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- `104:13 (LE, signed)` LAT_DIST_ACCEL, scale 1 (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- `118:10 (LE, signed)` REL_ACCEL, relative acceleration, scale 0.02 (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- openpilot relevance: As for 0x3ac: a radar track slot that would give lead/track data if decoded. opendbc does not use it.
- open: As for 0x3ac: layout unverified on logs; byte 16 (11 values) not in the DBC.

### 0x3b5 (bus 0) RADAR_TRACK_949
- `63:12 (LE, DBC @1)` LONG_DIST, longitudinal distance, 0.05 m per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `76:12 (LE signed)` LAT_DIST, lateral distance, 0.05 m per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `88:14 (LE signed)` REL_SPEED, relative speed, 0.01 m/s per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `104:13 (LE signed)` LAT_DIST_ACCEL, lateral acceleration term, 1 per count (low; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `118:10 (LE signed)` REL_ACCEL, relative acceleration, 0.02 per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `54:3 (DBC big-endian start 54)` STATE, track state (low; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- openpilot relevance: Object track (distance, relative speed, accel) for a lead or nearby object if openpilot reads it; opendbc does not use this DBC per the fact sheet.
- open: Slot-to-object mapping and NEW_SIGNAL_* bits are unnamed; layout taken from the DBC and not validated against the log in this pass.

### 0x3b6 (bus 0) RADAR_TRACK_3b6
- `bytes 0-2` integrity field (CRC16 + counter on a >8-byte CAN-FD frame); not analysed (high; fact likely_crc_counter_bytes)
- `54:3 (DBC Motorola)` STATE, track state 0-7 (DBC name only) (low; hyundai_mrr35_radar.dbc BO_ block)
- `63:12 (LE, unsigned)` LONG_DIST, longitudinal distance, scale 0.05 m (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- `76:12 (LE, signed)` LAT_DIST, lateral distance, scale 0.05 m (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- `88:14 (LE, signed)` REL_SPEED, relative speed, scale 0.01 (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- `104:13 (LE, signed)` LAT_DIST_ACCEL, scale 1 (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- `118:10 (LE, signed)` REL_ACCEL, relative acceleration, scale 0.02 (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- openpilot relevance: As for 0x3ac: a radar track slot that would give lead/track data if decoded. opendbc does not use it.
- open: As for 0x3ac: layout unverified on logs. Byte 16 takes only 4 values (00, 20, 24, 38), not in the DBC.

### 0x3b7 (bus 0) RADAR_TRACK_3b7 (MRR35 radar track)
- `0:16 and 16:8` integrity, not analysed (high; hyundai_mrr35_radar.dbc RADAR_TRACK_3b7 template)
- `54:3` STATE (track state) (medium; hyundai_mrr35_radar.dbc template offset)
- `63:12 unsigned` LONG_DIST, 0.05 m (medium; hyundai_mrr35_radar.dbc template offset)
- `88:14 signed` REL_SPEED, 0.01 units (medium; hyundai_mrr35_radar.dbc template offset)
- openpilot relevance: Track input from the MRR35 radar.
- open: Units and live check as for 0x3a5.

### 0x3b8 (bus 0) RADAR_TRACK_952
- `63:12 (LE, DBC @1)` LONG_DIST, longitudinal distance, 0.05 m per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `76:12 (LE signed)` LAT_DIST, lateral distance, 0.05 m per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `88:14 (LE signed)` REL_SPEED, relative speed, 0.01 m/s per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `104:13 (LE signed)` LAT_DIST_ACCEL, lateral acceleration term, 1 per count (low; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `118:10 (LE signed)` REL_ACCEL, relative acceleration, 0.02 per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `54:3 (DBC big-endian start 54)` STATE, track state (low; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- openpilot relevance: Object track (distance, relative speed, accel) for a lead or nearby object if openpilot reads it; opendbc does not use this DBC per the fact sheet.
- open: Slot-to-object mapping and NEW_SIGNAL_* bits are unnamed; layout taken from the DBC and not validated against the log in this pass.

### 0x3b9 (bus 0) RADAR_TRACK_3b9
- `0:16 and 16:8` Integrity: DBC CHECKSUM (0|16) and COUNTER (16|8). Not analysed. (high; hyundai_mrr35_radar.dbc:130-131)
- `63:12 LE` LONG_DIST, longitudinal distance to track, unsigned, 0.05 m/bit (medium; hyundai_mrr35_radar.dbc:140 (same layout in all 32 RADAR_TRACK messages); spot-decode of one bus 0 0x3a8 sample gives 34.6 m)
- `76:12 LE signed` LAT_DIST, lateral distance, signed, 0.05 m/bit (medium; hyundai_mrr35_radar.dbc:141; spot-decode 11.85 m on the same sample)
- `88:14 LE signed` REL_SPEED, relative speed, signed, 0.01 m/s per bit (medium; hyundai_mrr35_radar.dbc:142; spot-decode -25.8 m/s on the same sample)
- `54:3 (big-endian in DBC)` STATE, track state (value set not mapped) (low; hyundai_mrr35_radar.dbc:138)
- `104:13 LE signed and 118:10 LE signed` LAT_DIST_ACCEL and REL_ACCEL (0.02 m/s2 per bit), DBC names only (low; hyundai_mrr35_radar.dbc:144-145)
- openpilot relevance: Front-radar track source, one per track slot; README.md:32 lists these tracks as something to confirm survives. Possible object input for longitudinal and lead logic, not validated here.
- open: Track slot ID, lane and the NEW_SIGNAL fields are unnamed. The layout needs a scan against a known lead vehicle before use.

### 0x3ba (bus 0) RADAR_TRACK_3ba
- `0:16 and 16:8` Integrity: DBC CHECKSUM (0|16) and COUNTER (16|8). Not analysed. (high; hyundai_mrr35_radar.dbc:130-131)
- `63:12 LE` LONG_DIST, longitudinal distance to track, unsigned, 0.05 m/bit (medium; hyundai_mrr35_radar.dbc:140 (same layout in all 32 RADAR_TRACK messages); spot-decode of one bus 0 0x3a8 sample gives 34.6 m)
- `76:12 LE signed` LAT_DIST, lateral distance, signed, 0.05 m/bit (medium; hyundai_mrr35_radar.dbc:141; spot-decode 11.85 m on the same sample)
- `88:14 LE signed` REL_SPEED, relative speed, signed, 0.01 m/s per bit (medium; hyundai_mrr35_radar.dbc:142; spot-decode -25.8 m/s on the same sample)
- `54:3 (big-endian in DBC)` STATE, track state (value set not mapped) (low; hyundai_mrr35_radar.dbc:138)
- `104:13 LE signed and 118:10 LE signed` LAT_DIST_ACCEL and REL_ACCEL (0.02 m/s2 per bit), DBC names only (low; hyundai_mrr35_radar.dbc:144-145)
- openpilot relevance: Front-radar track source, one per track slot; README.md:32 lists these tracks as something to confirm survives. Possible object input for longitudinal and lead logic, not validated here.
- open: Track slot ID, lane and the NEW_SIGNAL fields are unnamed. The layout needs a scan against a known lead vehicle before use.

### 0x3bb (bus 0) RADAR_TRACK_955
- `63:12 (LE, DBC @1)` LONG_DIST, longitudinal distance, 0.05 m per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `76:12 (LE signed)` LAT_DIST, lateral distance, 0.05 m per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `88:14 (LE signed)` REL_SPEED, relative speed, 0.01 m/s per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `104:13 (LE signed)` LAT_DIST_ACCEL, lateral acceleration term, 1 per count (low; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `118:10 (LE signed)` REL_ACCEL, relative acceleration, 0.02 per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `54:3 (DBC big-endian start 54)` STATE, track state (low; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- openpilot relevance: Object track (distance, relative speed, accel) for a lead or nearby object if openpilot reads it; opendbc does not use this DBC per the fact sheet.
- open: Slot-to-object mapping and NEW_SIGNAL_* bits are unnamed; layout taken from the DBC and not validated against the log in this pass.

### 0x3bc (bus 0) RADAR_TRACK_3bc (MRR35 radar track)
- `0:16 and 16:8` integrity, not analysed (high; hyundai_mrr35_radar.dbc RADAR_TRACK_3bc template)
- `54:3` STATE (track state) (medium; hyundai_mrr35_radar.dbc template offset)
- `63:12 unsigned` LONG_DIST, 0.05 m (medium; hyundai_mrr35_radar.dbc template offset)
- `88:14 signed` REL_SPEED, 0.01 units (medium; hyundai_mrr35_radar.dbc template offset)
- openpilot relevance: Track input from the MRR35 radar.
- open: Units and live check as for 0x3a5.

### 0x3bd (bus 0) RADAR_TRACK_3bd
- `bytes 0-2` integrity field (CRC16 + counter on a >8-byte CAN-FD frame); not analysed (high; fact likely_crc_counter_bytes)
- `54:3 (DBC Motorola)` STATE, track state 0-7 (DBC name only) (low; hyundai_mrr35_radar.dbc BO_ block)
- `63:12 (LE, unsigned)` LONG_DIST, longitudinal distance, scale 0.05 m (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- `76:12 (LE, signed)` LAT_DIST, lateral distance, scale 0.05 m (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- `88:14 (LE, signed)` REL_SPEED, relative speed, scale 0.01 (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- `104:13 (LE, signed)` LAT_DIST_ACCEL, scale 1 (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- `118:10 (LE, signed)` REL_ACCEL, relative acceleration, scale 0.02 (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- openpilot relevance: As for 0x3ac: a radar track slot that would give lead/track data if decoded. opendbc does not use it.
- open: As for 0x3ac: layout unverified on logs. Byte 16 takes 3 values (00, 70, 80), not in the DBC.

### 0x3be (bus 0) RADAR_TRACK_3be
- `bytes 0-2` integrity field (CRC16 + counter on a >8-byte CAN-FD frame); not analysed (high; fact likely_crc_counter_bytes)
- `54:3 (DBC Motorola)` STATE, track state 0-7 (DBC name only) (low; hyundai_mrr35_radar.dbc BO_ block)
- `63:12 (LE, unsigned)` LONG_DIST, longitudinal distance, scale 0.05 m (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- `76:12 (LE, signed)` LAT_DIST, lateral distance, scale 0.05 m (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- `88:14 (LE, signed)` REL_SPEED, relative speed, scale 0.01 (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- `104:13 (LE, signed)` LAT_DIST_ACCEL, scale 1 (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- `118:10 (LE, signed)` REL_ACCEL, relative acceleration, scale 0.02 (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- openpilot relevance: As for 0x3ac: a radar track slot that would give lead/track data if decoded. opendbc does not use it.
- open: As for 0x3ac: layout unverified on logs. Byte 16 takes 6 values, not in the DBC.

### 0x3bf (bus 0) RADAR_TRACK_3bf (MRR35 radar track)
- `0:16 and 16:8` integrity, not analysed (high; hyundai_mrr35_radar.dbc RADAR_TRACK_3bf template)
- `54:3` STATE (track state) (medium; hyundai_mrr35_radar.dbc template offset)
- `63:12 unsigned` LONG_DIST, 0.05 m (medium; hyundai_mrr35_radar.dbc template offset)
- `88:14 signed` REL_SPEED, 0.01 units (medium; hyundai_mrr35_radar.dbc template offset)
- openpilot relevance: Track input from the MRR35 radar.
- open: Units and live check as for 0x3a5.

### 0x3c0 (bus 0) RADAR_TRACK_960
- `63:12 (LE, DBC @1)` LONG_DIST, longitudinal distance, 0.05 m per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `76:12 (LE signed)` LAT_DIST, lateral distance, 0.05 m per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `88:14 (LE signed)` REL_SPEED, relative speed, 0.01 m/s per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `104:13 (LE signed)` LAT_DIST_ACCEL, lateral acceleration term, 1 per count (low; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `118:10 (LE signed)` REL_ACCEL, relative acceleration, 0.02 per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `54:3 (DBC big-endian start 54)` STATE, track state (low; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- openpilot relevance: Object track (distance, relative speed, accel) for a lead or nearby object if openpilot reads it; opendbc does not use this DBC per the fact sheet.
- open: Slot-to-object mapping and NEW_SIGNAL_* bits are unnamed; layout taken from the DBC and not validated against the log in this pass.

### 0x3c1 (bus 0) RADAR_TRACK_3c1
- `0:16 and 16:8` Integrity: DBC CHECKSUM (0|16) and COUNTER (16|8). Not analysed. (high; hyundai_mrr35_radar.dbc:130-131)
- `63:12 LE` LONG_DIST, longitudinal distance to track, unsigned, 0.05 m/bit (medium; hyundai_mrr35_radar.dbc:140 (same layout in all 32 RADAR_TRACK messages); spot-decode of one bus 0 0x3a8 sample gives 34.6 m)
- `76:12 LE signed` LAT_DIST, lateral distance, signed, 0.05 m/bit (medium; hyundai_mrr35_radar.dbc:141; spot-decode 11.85 m on the same sample)
- `88:14 LE signed` REL_SPEED, relative speed, signed, 0.01 m/s per bit (medium; hyundai_mrr35_radar.dbc:142; spot-decode -25.8 m/s on the same sample)
- `54:3 (big-endian in DBC)` STATE, track state (value set not mapped) (low; hyundai_mrr35_radar.dbc:138)
- `104:13 LE signed and 118:10 LE signed` LAT_DIST_ACCEL and REL_ACCEL (0.02 m/s2 per bit), DBC names only (low; hyundai_mrr35_radar.dbc:144-145)
- openpilot relevance: Front-radar track source, one per track slot; README.md:32 lists these tracks as something to confirm survives. Possible object input for longitudinal and lead logic, not validated here.
- open: Track slot ID, lane and the NEW_SIGNAL fields are unnamed. The layout needs a scan against a known lead vehicle before use.

### 0x3c2 (bus 0) RADAR_TRACK_3c2
- `0:16 and 16:8` Integrity: DBC CHECKSUM (0|16) and COUNTER (16|8). Not analysed. (high; hyundai_mrr35_radar.dbc:130-131)
- `63:12 LE` LONG_DIST, longitudinal distance to track, unsigned, 0.05 m/bit (medium; hyundai_mrr35_radar.dbc:140 (same layout in all 32 RADAR_TRACK messages); spot-decode of one bus 0 0x3a8 sample gives 34.6 m)
- `76:12 LE signed` LAT_DIST, lateral distance, signed, 0.05 m/bit (medium; hyundai_mrr35_radar.dbc:141; spot-decode 11.85 m on the same sample)
- `88:14 LE signed` REL_SPEED, relative speed, signed, 0.01 m/s per bit (medium; hyundai_mrr35_radar.dbc:142; spot-decode -25.8 m/s on the same sample)
- `54:3 (big-endian in DBC)` STATE, track state (value set not mapped) (low; hyundai_mrr35_radar.dbc:138)
- `104:13 LE signed and 118:10 LE signed` LAT_DIST_ACCEL and REL_ACCEL (0.02 m/s2 per bit), DBC names only (low; hyundai_mrr35_radar.dbc:144-145)
- openpilot relevance: Front-radar track source, one per track slot; README.md:32 lists these tracks as something to confirm survives. Possible object input for longitudinal and lead logic, not validated here.
- open: Track slot ID, lane and the NEW_SIGNAL fields are unnamed. The layout needs a scan against a known lead vehicle before use.

### 0x3c3 (bus 0) RADAR_TRACK_963
- `63:12 (LE, DBC @1)` LONG_DIST, longitudinal distance, 0.05 m per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `76:12 (LE signed)` LAT_DIST, lateral distance, 0.05 m per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `88:14 (LE signed)` REL_SPEED, relative speed, 0.01 m/s per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `104:13 (LE signed)` LAT_DIST_ACCEL, lateral acceleration term, 1 per count (low; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `118:10 (LE signed)` REL_ACCEL, relative acceleration, 0.02 per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `54:3 (DBC big-endian start 54)` STATE, track state (low; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- openpilot relevance: Object track (distance, relative speed, accel) for a lead or nearby object if openpilot reads it; opendbc does not use this DBC per the fact sheet.
- open: Slot-to-object mapping and NEW_SIGNAL_* bits are unnamed; layout taken from the DBC and not validated against the log in this pass.

### 0x3c4 (bus 0) RADAR_TRACK_3c4
- `0:16 and 16:8` Integrity: DBC CHECKSUM (0|16) and COUNTER (16|8). Not analysed. (high; hyundai_mrr35_radar.dbc:130-131)
- `63:12 LE` LONG_DIST, longitudinal distance to track, unsigned, 0.05 m/bit (medium; hyundai_mrr35_radar.dbc:140 (same layout in all 32 RADAR_TRACK messages); spot-decode of one bus 0 0x3a8 sample gives 34.6 m)
- `76:12 LE signed` LAT_DIST, lateral distance, signed, 0.05 m/bit (medium; hyundai_mrr35_radar.dbc:141; spot-decode 11.85 m on the same sample)
- `88:14 LE signed` REL_SPEED, relative speed, signed, 0.01 m/s per bit (medium; hyundai_mrr35_radar.dbc:142; spot-decode -25.8 m/s on the same sample)
- `54:3 (big-endian in DBC)` STATE, track state (value set not mapped) (low; hyundai_mrr35_radar.dbc:138)
- `104:13 LE signed and 118:10 LE signed` LAT_DIST_ACCEL and REL_ACCEL (0.02 m/s2 per bit), DBC names only (low; hyundai_mrr35_radar.dbc:144-145)
- openpilot relevance: Front-radar track source, one per track slot; README.md:32 lists these tracks as something to confirm survives. Possible object input for longitudinal and lead logic, not validated here.
- open: Track slot ID, lane and the NEW_SIGNAL fields are unnamed. The layout needs a scan against a known lead vehicle before use.

### 0x3d0 (bus 0) [unnamed ACAN 0x3d0]
- `bytes 0-2` integrity field (CRC16 + counter on a >8-byte CAN-FD frame); not analysed (high; fact likely_crc_counter_bytes)
- `bytes 3-31` constant over the logs (high; fact varying_bytes empty apart from bytes 0-2)
- openpilot relevance: None known. Not in the replaced list.
- open: Who sends it and what the status means. Nothing in the logs changes, so a state change would need a different drive.

### 0x3d1 (bus 0) [unnamed ACAN 0x3d1]
- `bytes 0-2` integrity field (CRC16 + counter on a >8-byte CAN-FD frame); not analysed (high; fact likely_crc_counter_bytes)
- `bytes 3-31` constant over the logs on bus 0 (high; fact varying_bytes empty apart from bytes 0-2; STATIC_STARTUP.md:107 header)
- openpilot relevance: None on this bus. The bus-1 0x3D1 is the READY signal the report uses (see the bus-1 key, not in this worklist).
- open: Confirm that the bus-1 0x3D1 is the READY source, as the report says. This bus-0 frame never changes in the logs.

### 0x3d2 (bus 0) [ACAN_0x3d2_status]
- openpilot relevance: none known
- open: Whether the frame carries state in other cars or conditions. Sender not attributed.

### 0x3d3 (bus 0) [ACAN 0x3d3 static]
- openpilot relevance: none known
- open: Sender unattributed.

### 0x3d4 (bus 0) [ACAN 0x3d4, static content]
- openpilot relevance: none (no content)
- open: Sender; whether the constant body ever changes in a fault segment.

### 0x500 (bus 0) [ACAN_STATUS_0x500]
- `byte 3 (6 bits, bits 0:6, signed per scan)` vehicle speed, floor(m/s); stock occasionally sends 127 in reverse (high; LONG_COMMANDS.md:122 (match: stock 91%, ours 99.5%); README.md:67 (r=1.00); scan gps.speed ~ bits 24:6 signed r=+0.966)
- openpilot relevance: Speed status copy that openpilot's PE long replaces or mirrors on bus 0; a second speed source to check against 0x100 bytes 8-9.
- open: Sender is not attributed in README.md:19. Meaning of the 127 value in reverse is unexplained. Only byte 3 is decoded; the scan finds no other correlation.

### 0x7d8 (bus 0) [ACAN 0x7d8 diagnostic response]
- `byte 1` value 0x59 in the example payloads, the UDS positive-response SID for service 0x19 (low; fact example_payloads (03 59 02 89 ...); STATIC_STARTUP.md:86 for 0x7d0 request)
- openpilot relevance: Diagnostic only; openpilot does not need it for control. Could confirm DTC reads.
- open: Exact ISO-TP framing; which ECU answers; only 7 frames so hard to say more.

### 0x000 (bus 1) [unnamed 0x000 wake/shutdown frame]
- `bit 8 (byte 1 bit 0)` tracks doorOpen (scan r=+1.000, n=262 frames) (low; scan correlation on this key; sample too small to rely on)
- `byte 0, byte 1 (other bits), byte 3` vary (byte 0: 57 values, byte 3: 0x00/04/14/15/55); meaning unknown (low; fact varying_bytes)
- openpilot relevance: None known. Wake and shutdown only, so unlikely to matter while driving.
- open: Which ECU sends it, and what byte 3 and byte 0 encode. Whether the doorOpen bit is real or a coincidence of 262 frames.

### 0x035 (bus 1) ACCELERATOR
- `byte 3 mask 0x40 (DBC @30 BE)` READY, drive-ready state (high; STATIC_STARTUP.md:23 (verified, 100 Hz, valid CRC/counter); also STATIC_STARTUP.md:109)
- `40:8 (LE)` ACCELERATOR_PEDAL (medium; hyundai_canfd.dbc ACCELERATOR (not scanned))
- `28:1 (LE)` steerFaultTemporary correlate (high; canq scan: steerFaultTemporary ~ bits 28:1 r=-0.993)
- `34:1 / 33:1 (LE)` gearP / gearR correlates (scan) (medium; canq scan: gearP ~ bits 34:1 r=-0.987; gearR ~ bits 33:1 r=+0.960)
- openpilot relevance: READY and the pedal position are needed for engagement and for the long-control state.
- open: The scan gear bits (33-34) disagree with the DBC GEAR signal at bit 192 (byte 24); the DBC gear field was not checked.

### 0x04a (bus 1) IMU_01_10ms
- `24:4 LE` IMU_YawSigSta (byte 3 low nibble); DBC name only (low; hyundai_canfd.dbc IMU_01_10ms 24|4)
- `32:4 LE` IMU_LongAccelSigSta (byte 4 low nibble); DBC name only (low; hyundai_canfd.dbc IMU_01_10ms 32|4)
- `0:24 and bytes 8, 24, 26 integrity` Bytes 0-2 and 8, 24, 26 flagged integrity-like by the scan. Not analysed. (high; fact likely_crc_counter_bytes [0,1,2,8,24,26])
- openpilot relevance: IMU accelerations and yaw rate feed the car's own state; openpilot may read them from the ECAN IMU, not verified here.
- open: Scaling of the acceleration and yaw bytes 9-14 (not mapped); which bytes are values.

### 0x055 (bus 1) [ECAN_0x55_adasis_candidate]
- openpilot relevance: Possible map data, unconfirmed. Not used by openpilot.
- open: Whether the frame is map data, and what bytes 8 and 10 carry (16-bit style values, unverified). The 0x55 value in LONG_COMMANDS.md:114 is a gear code, unrelated to this frame.

### 0x060 (bus 1) ESP_STATUS
- `148:1 LE` BRAKE_PRESSED (byte 18 bit 4); byte 18 takes 0x05 and 0x15, which differ only in bit 4 (medium; hyundai_canfd.dbc ESP_STATUS 148|1; fact varying_bytes byte 18 values 05/15)
- `128:10 LE` BRAKE_PRESSURE (byte 16 with low bits of byte 17); hydraulic pressure, up to about 310 in holds (medium; hyundai_canfd.dbc 128|10; LONG_COMMANDS.md:89)
- `42:3 LE` TRACTION_AND_STABILITY_CONTROL (DBC name only) (low; hyundai_canfd.dbc ESP_STATUS 42|3; byte 5 constant in this key)
- `0:24 integrity` Bytes 0-2 integrity. Not analysed. (high; fact likely_crc_counter_bytes [0,1,2])
- openpilot relevance: Brake pressure and brake-pressed state are inputs to the long-control analysis (LONG_COMMANDS.md).
- open: Whether BRAKE_PRESSED matches the brake-lamp signal; bytes 7, 11, 17, 24 and 25 vary but are not mapped.

### 0x065 (bus 1) BRAKE
- `bytes 0-2` integrity field (CRC16 + counter on a >8-byte CAN-FD frame); not analysed (high; fact likely_crc_counter_bytes)
- `bits 40:16 (LE, signed)` BRAKE_POSITION (DBC name only, not checked) (low; dbc BRAKE)
- `bit 57:1` BRAKE_PRESSED (DBC name only; no scan or report evidence) (low; dbc BRAKE)
- `bit 192:1 (byte 24 bit 0)` tracks gear R (scan r=+0.985) (medium; scan gearR ~ bits 192:1)
- `bits 214:9` tracks vehicle speed (scan vEgo r=+0.998); unit not stated (medium; scan vEgo ~ bits 214:9)
- openpilot relevance: A speed and reverse source in the car bus. opendbc does not use it (used_by_opendbc_hyundai=false). ACAN 0x500 already carries speed for openpilot.
- open: Whether the DBC BRAKE_POSITION and BRAKE_PRESSED layout holds. Speed unit. Meaning of bytes 5, 13-14, 16-17 and 26-27 that also vary.

### 0x06f (bus 1) [ECAN_0x06f_unnamed_100hz]
- openpilot relevance: none known
- open: Whether bytes 0-2 are a checksum and counter, and what byte 4 flags. A quick canq timeline check (changes 0x6f --bus 1) showed only bytes 0-2 changing in the first 12 segments; it was inconclusive for byte 4.

### 0x08b (bus 1) [ECAN 0x08b, no DBC]
- `byte 2 bit 6` 0x40 seen rarely; meaning unknown (low; fact sheet varying_bytes byte 2 values 00/40)
- openpilot relevance: none established
- open: Meaning of byte 2 bit 6; sender.

### 0x090 (bus 1) [unnamed 0x090]
- `bytes 0-2` integrity field (CRC16 + counter on a >8-byte CAN-FD frame); not analysed (high; fact likely_crc_counter_bytes)
- `bytes 3, 5, 8-13` vary; meaning not decoded (low; fact varying_bytes)
- openpilot relevance: None known.
- open: Sender and what the varying bytes encode; whether they track speed or a wheel-based quantity (not tested).

### 0x0a0 (bus 1) WHEEL_SPEEDS
- `bytes 0-2` integrity field (CRC16 + counter on a >8-byte CAN-FD frame); not analysed (high; fact likely_crc_counter_bytes)
- `bits 56, 57, 58, 59 (1 bit each)` MOVING_FORWARD, MOVING_BACKWARD, MOVING_FORWARD2, MOVING_BACKWARD2 (DBC names only) (low; dbc WHEEL_SPEEDS)
- `bits 64:14, 80:14, 96:14, 112:14 (LE)` WHL_SpdFLVal, WHL_SpdFRVal, WHL_SpdRLVal, WHL_SpdRRVal (DBC names; scale not checked) (medium; dbc WHEEL_SPEEDS; scan overlap below)
- `bits 68:9` tracks vehicle speed (scan vEgo r=+0.997); overlaps the FL field (medium; scan vEgo ~ bits 68:9)
- `bits 84:9` tracks GPS speed (scan gps.speed r=+0.992); overlaps the FR field (medium; scan gps.speed ~ bits 84:9)
- openpilot relevance: The car speed source for openpilot; used_by_opendbc_hyundai=true. Keep the bit alignment consistent with the decoder.
- open: Scan bit offsets (68, 84) do not match the DBC field starts (64, 80). Which alignment the decoder uses should be checked. Scale and unit of the DBC speeds are not in the fact sheet.

### 0x0c0 (bus 1) [ECAN 0x0c0 static]
- open: The two report hits for this key are substring matches on "0x0C" in other rows (STATIC_STARTUP.md:40 for 0x200, MEDIA_HUD.md:66 for 0x47f), not about 0x0c0.

### 0x0c7 (bus 1) [ECAN_0xc7_wake_shutdown]
- openpilot relevance: none known
- open: What bytes 2-4 carry, and the wake-up or shutdown event that sends them.

### 0x0cb (bus 1) LFA_ALT
- `24:4` ADAS_ActvACISta (byte 3 low nibble); sampled values 0 (low; hyundai_canfd.dbc LFA_ALT 24|4; fact varying_bytes byte 3 values 00/10/20)
- `32:14 LE signed, 0.1 deg` ADAS_StrAnglReqVal, steering-angle request (bytes 4 and 5 low 6 bits) (medium; hyundai_canfd.dbc LFA_ALT 32|14@1-; byte 4 varies (250 values), byte 5 limited range)
- `0:24 integrity` Bytes 0-2 integrity. Not analysed. (high; fact likely_crc_counter_bytes [0,1,2])
- openpilot relevance: This is the stock steering-angle request that openpilot's sent copy replaces (one of the 14 replaced ECAN frames). Central to the lateral comparison in LAT_COMMANDS.md.
- open: Rate disagreement (90.46 Hz here vs 100 Hz in DRIVING_FINDINGS.md:6). ADAS_ACIAnglTqRedcGainVal and FCA_ESA fields are named in the DBC but not located here.

### 0x0cc (bus 1) [ECAN_0xcc_static]
- openpilot relevance: none known
- open: Whether it carries a value in other states. Not mentioned in any report.

### 0x0d2 (bus 1) [unnamed 0x0d2]
- `bytes 0-1` 10 values each, rare change; meaning unknown (low; fact varying_bytes (flip rate 0.00))
- openpilot relevance: None known.
- open: Sender and purpose.

### 0x0ea (bus 1) MDPS (opendbc name)
- `0:16 and 16:8` integrity (checksum and counter), not analysed (high; hyundai_canfd.dbc MDPS CHECKSUM 0|16, COUNTER 16|8)
- `64:12 (LE, 0.1 Nm, offset -204.8)` MDPS_OutTqVal, output torque (medium; hyundai_canfd.dbc MDPS_OutTqVal 64|12@1+ (0.1,-204.8); scan steeringTorqueEps ~ bits 65:10 r=+0.989)
- `101:9 (signed)` steering angle, as the scan sees it (low; scan steeringAngleDeg ~ bits 101:9 signed r=+0.991 (no DBC name))
- `144:4` MDPS_ADASAciActvSta_Lv2: 1 or 2 only, follows the ADAS Lv2 state, same in stock and ours (high; hyundai_canfd.dbc MDPS_ADASAciActvSta_Lv2 144|4; LAT_COMMANDS.md:67)
- `148:3` MDPS_ADAS_AciFltSig_Lv2: 4 = in Park (harmless), 2 = 0xCB missing (high; hyundai_canfd.dbc MDPS_ADAS_AciFltSig_Lv2 148|3; LAT_COMMANDS.md:69; STATIC_STARTUP.md:109)
- `149:2` steerFaultTemporary (scan name; anticorrelates with READY) (medium; scan steerFaultTemporary ~ bits 149:2 r=+0.998; STATIC_STARTUP.md:25)
- openpilot relevance: The steering feedback that openpilot lat and long read: active state, fault and torque. LAT_COMMANDS.md:70 fits an output torque model to our active frames (R2 0.73, medium).
- open: Angle field position (101:9 in scan) does not match a DBC name. The fault meaning for 2 'with 0xCB missing' is only seen once in park (LAT_COMMANDS.md:69).

### 0x0f5 (bus 1) [POWER_READY_STATE_0x0F5] (proposed; no DBC name)
- `0:16 and 16:8` integrity, not analysed (high; fact sheet likely CRC and counter bytes 0-2 (32-byte CAN-FD frame))
- `192:2` power state: 3 = READY; 2 = READY dropped or transition; 1 = pending start (high; STATIC_STARTUP.md:24 (agrees with 0x035 b30 on 234k samples), :66, :109, :134, :139, :154)
- `116:8` correlates with gearD (meaning not decoded) (low; scan gearD ~ bits 116:8 r=+0.957)
- openpilot relevance: READY state for openpilot startup. The report uses it as the READY check (STATIC_STARTUP.md:24) and as the value 1 "press brake + START" prompt (STATIC_STARTUP.md:154).
- open: Name and sender of the frame. The value 2 in the READY-dropped state and the meaning of the 116:8 field. Bytes 6-7 and 9-10 vary in a matched pattern, not analysed.

### 0x0ff (bus 1) [unnamed 0x0ff]
- `bytes 0-1` vary; meaning not decoded (low; fact varying_bytes)
- `byte 4` 0x00 or 0x05, rare switch; meaning unknown (low; fact varying_bytes (flip rate 0.00))
- openpilot relevance: None known.
- open: Meaning of byte 0-1 and byte 4. The report mentions attached to this key are address-matched false positives, so they carry no evidence for 0x0FF.

### 0x10a (bus 1) [VEHICLE_SPEED_0x10A] (proposed; no DBC name)
- `29:10 (signed, scan bit convention)` vehicle speed (matches vEgo) (medium; scan vEgo ~ bits 29:10 signed r=+0.996; gps.speed ~ bits 29:10 r=+0.990)
- `58:1 (byte 7 bit 2)` state flag that flips at the READY transition (low; STATIC_STARTUP.md:117 (0x10A b58 +0.05 at READY); STATIC_STARTUP.md:109; scan steerFaultTemporary ~ bits 58:1 r=-0.992)
- `0:16 and 16:8` integrity, not analysed (high; 32-byte CAN-FD frame rule)
- openpilot relevance: A speed source on ECAN, usable to check ego speed against 0x100 bytes 8-9 and 0x500 byte 3.
- open: Sender and the DBC name. The 10-bit speed is a scan result, not a checked decode; units and scale unknown.

### 0x11a (bus 1) FR_CMR_01_10ms (opendbc name, front camera)
- `0:16 and 16:8` CRC and counter, not analysed (high; hyundai_canfd.dbc FR_CMR_01_10ms FR_CMR_Crc1Val 0|16, FR_CMR_AlvCnt1Val 16|8)
- `24:2 and 26:3` HBA_SysOptSta and HBA_SysSta (DBC names); byte 3 has 4 values (low; hyundai_canfd.dbc FR_CMR_01_10ms HBA_SysOptSta 24|2, HBA_SysSta 26|3; fact sheet byte 3 (4 distinct))
- `39:3, 42:2, 45:3, 48:2, 50:2` FCA_Equip_MFC, HBA_OptUsmSta, FCAref_FusSta, DAW_LVDA_PUDis, DAW_LVDA_OptUsmSta (DBC names) (low; hyundai_canfd.dbc FR_CMR_01_10ms; nearly constant in the data)
- openpilot relevance: Camera-side status for forward collision and lane or high-beam assist. Not used by openpilot today.
- open: The DBC names are unverified in this data. The frame was not in the 14 replaced frames and it has no report entry.

### 0x123 (bus 1) [ECAN 0x123 wake/shutdown]
- openpilot relevance: none known
- open: HUD_FINDINGS.md:74 lists 0x123 in a road-name scan that found nothing; meaning unknown.

### 0x125 (bus 1) STEERING_SENSORS
- `40:8 (LE)` STEERING_RATE, steering rate (high; hyundai_canfd.dbc STEERING_SENSORS; scan steeringRateDeg ~ bits 40:8 r=+0.983)
- `24:16 (LE signed)` STEERING_ANGLE, steering angle (medium; hyundai_canfd.dbc STEERING_SENSORS; scan steeringAngleDeg ~ bits 29:9 r=+0.991 (scan window is not aligned to the DBC field))
- openpilot relevance: Measured steering angle and rate that openpilot uses for control and curvature checks.
- open: The scan window 29:9 and the DBC 24:16 disagree on the exact angle bits; the DBC layout is used here.

### 0x12a (bus 1) LFA
- `bits 38:3` LKA_SysIndReq: 1 standby, 2 active, 4 fault (steering-wheel lamp) (high; HUD_FINDINGS.md:39; LAT_COMMANDS.md:36-47 (0x12A crosstab))
- `bits 27:3` LKA_RcgSta. HUD_FINDINGS.md:40 reads it as lanes recognised; LAT_COMMANDS.md crosstab reads it as an ACI-active echo that goes to 3 on the same frame as steering. Conflict (medium; HUD_FINDINGS.md:40 vs LAT_COMMANDS.md:0x12A section)
- `bits 72:2` LKA_OnOffEquip2Sta: 1 when LFA is switched off by the user (report, medium) (medium; LAT_COMMANDS.md:36-47 (0x12A crosstab))
- `bits 60:4` LKA_SysWrn: 15 in system-fault frames (medium; LAT_COMMANDS.md:36-47 (0x12A crosstab))
- `bit 39` tracks cruise enabled and latActive (scan r=+0.997) (medium; scan cruiseEnabled ~ bits 39:1)
- `bytes 0-2` integrity field (CRC16 + counter on a >8-byte CAN-FD frame); not analysed (high; fact likely_crc_counter_bytes)
- openpilot relevance: Replaced by openpilot with a neutral template (README.md:13 and 0x12A status). Cosmetic lamp differences during gas override are reported (LAT_COMMANDS.md:36-47 (0x12A section)).
- open: Whether any ECU uses LKA_RcgSta (report says MDPS activates without it). Which field is "lanes recognised" if not this one.

### 0x130 (bus 1) GEAR_SHIFTER (opendbc name)
- `0:16 and 16:8` checksum and counter, not analysed (high; hyundai_canfd.dbc GEAR_SHIFTER CHECKSUM 0|16, COUNTER 16|8)
- `32:2` PARK_BUTTON (DBC name) (low; hyundai_canfd.dbc GEAR_SHIFTER PARK_BUTTON 32|2; byte 4 varies rarely (2 values))
- `40:3` KNOB_POSITION (DBC name) (low; hyundai_canfd.dbc GEAR_SHIFTER KNOB_POSITION 40|3; byte 5 has 5 values)
- `64:3` GEAR: bit 64 tracks P, bit 65 R, bit 66 D (medium; hyundai_canfd.dbc GEAR 64|3; scan gearP ~ bit 64 r=+0.959, gearR ~ bit 65 r=+0.958, gearD ~ bit 66 r=+0.995)
- openpilot relevance: Gear source for openpilot (used by opendbc Hyundai). The 0x100 byte 16 gear is a separate ADAS copy.
- open: The full enumeration of the 3-bit gear value (N, values 0-7) is not in the report. Bit meanings come from scan correlations, not from a validated table.

### 0x145 (bus 1) [ECAN 0x145 50 Hz 32-byte block]
- openpilot relevance: Unknown; could be a camera or radar data block.
- open: The Ford MRR_Detection_038 name in the FORD_CADS DBC is a different platform and is not adopted.

### 0x150 (bus 1) [unnamed 0x150]
- `bytes 0-2` integrity field (CRC16 + counter on a >8-byte CAN-FD frame); not analysed (high; fact likely_crc_counter_bytes)
- `bytes 21, 23` small value sets (0x00-0x04, 0x00-0x03); possibly counter or state; meaning unknown (low; fact varying_bytes)
- `bytes 25, 27` toggle between 0x7b/0x7c and 0x9e/0x9f; meaning unknown (low; fact top values)
- openpilot relevance: None known.
- open: Sender and purpose; whether the byte-25 and byte-27 toggles relate to anything else in the logs.

### 0x15b (bus 1) [unnamed 0x15b]
- `bits 24:2 (byte 3 low 2 bits)` tracks gear P (scan r=+0.982); observed values 09, 0a, 0b (medium; scan gearP ~ bits 24:2)
- `bytes 0-2` change in almost every frame (253-256 values); not treated as integrity (8-byte frame); meaning unknown (low; fact varying_bytes)
- `byte 6 bit 7` 0x00 or 0x80, rare; meaning unknown (low; fact varying_bytes)
- openpilot relevance: A gear-state candidate that runs at about 100 Hz; not used by opendbc per the fact sheet.
- open: Whether bytes 0-2 carry a CRC or counter (not verified for an 8-byte frame). Full gear value mapping.

### 0x160 (bus 1) ADRV_0x160
- `24:2 (LE)` AEB_SETTING, automatic emergency braking setting (medium; hyundai_canfd.dbc ADRV_0x160; not checked against data)
- `bit 102 (byte 12 bit 6)` toggles together with other fault bits during route-06 faults (low; HUD_FINDINGS.md:36 and :66)
- openpilot relevance: Replaced by openpilot in the emulated set (received 1_352 is the stock frame).
- open: The fault bit at 102 is a report observation only; AEB meaning not confirmed.

### 0x161 (bus 1) CCNC_0x161
- `200:8` SETSPEED_SPEED, set speed in display units (mph); 255 means cruise main off (high; HUD_FINDINGS.md:19: steps 29 to 38 as vCruise goes 47 to 61 km/h; scan vCruise bits 202:6 r=+0.994)
- `69:11 LE, 0.1 m` TARGET_DISTANCE, desired following distance; 204.6 means n/a (medium; HUD_FINDINGS.md:23 (copied from 0x1a0 bits 192:11); hyundai_canfd.dbc CCNC_0x161 69|11)
- `224:4` LFA_ICON; 1 = LFA standby (white) (medium; HUD_FINDINGS.md:27; hyundai_canfd.dbc 224|4)
- `212:4` HDA_ICON (DBC name only) (low; hyundai_canfd.dbc CCNC_0x161 212|4)
- `24:3 and 30:3` FCA_ICON and LKA_ICON (DBC names only) (low; hyundai_canfd.dbc CCNC_0x161 24|3, 30|3)
- `77:1 (inverted)` Anti-correlated with cruiseEnabled (scan r=-0.997) (medium; scanfast r=-0.997 with cruiseEnabled and carControl.enabled)
- `0:24 integrity` Bytes 0-2 integrity. Not analysed. (high; fact likely_crc_counter_bytes [0,1,2])
- openpilot relevance: Carries the set-speed and following-distance displays. openpilot sends a replacement copy (bus 129, not in this key), so this stock frame is the reference for HUD work (HUD_FINDINGS.md).
- open: Icon bit meanings beyond LFA_ICON; the 0x161 payload when openpilot's copy is sent.

### 0x162 (bus 1) CCNC_0x162
- `32:8 (LE)` SPEEDLIMIT, speed limit in mph; 0 none, 255 unavailable (high; HUD_FINDINGS.md:31 (relay of 0x1fa ISLW_SpdCluMainDis, same value about 97 percent of frames))
- `28:4 (LE)` SPEEDLIMIT_FLASH, 2 normal, 4 overspeed, 1 ISLA unavailable (high; HUD_FINDINGS.md:32 (route M-5 t=40.4-43 and 07-6 t=3-10))
- `40:8 (LE)` SIGNS, extra sign; 8 = STOP sign, 16, 2 and 19 also seen (high; HUD_FINDINGS.md:33 (24-3 t=13-18 frame shows a STOP sign))
- `216-249 (3-bit fields)` FAULT_* system-check flags for the cluster warnings (medium; HUD_FINDINGS.md:36 (route K segs 8-11))
- `64:5 / 69:11 / 80:7 (LE)` LEAD, LEAD_DISTANCE, LEAD_LATERAL (DBC names) (low; hyundai_canfd.dbc CCNC_0x162; LEAD_LATERAL=65 seen during faults (HUD_FINDINGS.md:36))
- `24:4 (LE)` COUNTRY (DBC name) (low; hyundai_canfd.dbc CCNC_0x162)
- openpilot relevance: This is the cluster speed-limit and sign display; openpilot emulates it (the 14 replaced frames include 0x162). Stock 0x162 appears in 218 segments and the emulated copy in 617 (HUD_FINDINGS.md:6).
- open: LEAD fields not verified; the fault-flag row is a report observation only.

### 0x165 (bus 1) SPAS1 (DBC name only)
- openpilot relevance: none established
- open: What this bus 1 frame carries; whether the bus 1 copy is the same status as the bus 2 camera 0x165.

### 0x16a (bus 1) SPAS2
- `bytes 0-2` integrity field (CRC16 + counter on a >8-byte CAN-FD frame); not analysed (high; fact likely_crc_counter_bytes)
- `bits 133:3 (LE)` BLINKER_CONTROL (DBC name only; coincide check with leftBlinker events did not show this frame in the top rows) (low; dbc SPAS2; canq.py coincide --event leftBlinker)
- `bits 120:2 (byte 15 bits 0-1)` tracks steerFaultTemporary (scan r=-0.978) (medium; scan steerFaultTemporary ~ bits 120:2)
- openpilot relevance: opendbc reads this message (used_by_opendbc_hyundai=true). Not in the replaced list.
- open: Blinker mapping unconfirmed; whether the steerFaultTemporary bit is a real fault flag or a side effect of the fault state.

### 0x170 (bus 1) [unnamed 0x170]
- `bytes 0-2` integrity field (CRC16 + counter on a >8-byte CAN-FD frame); not analysed (high; fact likely_crc_counter_bytes)
- `byte 8` 0x4c or 0x4d, rare switch; meaning unknown (low; fact varying_bytes)
- `bytes 13, 15` 0x00 or 0x04, rare; meaning unknown (low; fact varying_bytes)
- openpilot relevance: None known.
- open: Purpose; the rare byte-8 switch could be a counter-like value.

### 0x175 (bus 1) TCS (opendbc name; the report calls it ESC 0x175)
- `0:16 and 16:8` checksum and counter, not analysed (high; hyundai_canfd.dbc TCS CHECKSUM 0|16, COUNTER 16|8)
- `32:11 (0.01 m/s2, offset -10.23)` aBasis, longitudinal acceleration (DBC name) (medium; hyundai_canfd.dbc TCS aBasis 32|11 (0.01,-10.23); scan aEgo ~ bits 33:9 signed r=+0.972)
- `48:11 (signed)` ACCEL_REF_ACC (DBC name) (low; hyundai_canfd.dbc TCS ACCEL_REF_ACC 48|11)
- `68:1` ACC_REQ: 1 when cruise is enabled (follows ACCMode 1/2 by about 40 ms) (high; LONG_COMMANDS.md:85 (ACC_REQ bit 68); scan cruiseEnabled ~ bits 68:1 r=+1.000)
- `66-67 (report) or 67:2 (DBC)` ACCEnable: 0 whenever byte 7 is nonzero and in D; 3 with byte 7 = 0 (route N) (medium; LONG_COMMANDS.md:85; hyundai_canfd.dbc ACCEnable 67|2 (bit range differs, unresolved))
- `81:1` driver braking (DBC name DriverBraking); scan brakePressed ~ bit 81 r=+0.986 (medium; hyundai_canfd.dbc DriverBraking 81|1; scan brakePressed ~ bits 81:1 r=+0.986)
- `byte 8` ESC byte 8 = 0x01 at start-up (ACCEnable 0, SCC ready); used to find the ADAS fault state (medium; STATIC_STARTUP.md:134, :60, :191)
- openpilot relevance: The ACC request and enable flags openpilot's long control must match, plus driver braking and aBasis. LONG_COMMANDS.md:85 says ours sets ACC_REQ 33 ms after ACCMode (stock 41 ms).
- open: The DBC bit range for ACCEnable conflicts with the report (66-67 vs 67:2). EQUIP_MAYBE and NEW_SIGNAL bits are unnamed. The steerFaultTemporary anti-correlation at bit 136 (scan r=-0.953) is unexplained.

### 0x180 (bus 1) [ECAN 0x180, static content]
- openpilot relevance: none (no content)
- open: Sender; why the frame is only integrity bytes.

### 0x185 (bus 1) CAM_0x185
- openpilot relevance: Unknown.
- open: No signals defined; needs a field scan.

### 0x19a (bus 1) [ECAN_0x19a_unnamed]
- openpilot relevance: none known
- open: What bytes 10, 19 and 24 carry and the events that change them.

### 0x1a0 (bus 1) SCC_CONTROL
- `bytes 0-2` integrity field (CRC16 + counter on a >8-byte CAN-FD frame); not analysed (high; fact likely_crc_counter_bytes)
- `bits 24-34 (DBC ACC_ObjDist, LE)` lead distance, 0.1 m; 204.6 = none. Filled when not engaged if a lead is present (stock) (high; LONG_COMMANDS.md §1 table (line 12 onward); HUD_FINDINGS.md:34)
- `bits 35-43 (ACC_ObjRelSpd)` lead relative speed, 0.1 m/s; 34.6 = none (high; LONG_COMMANDS.md §1 table)
- `bit 46 (ObjValid, inverted)` 1 = no object; 0 with a lead (high; LONG_COMMANDS.md §1 table)
- `bit 47` 1 only in fault frames (high; LONG_COMMANDS.md §1 table)
- `bits 56-63 (byte 7)` ECU status, bit 0 = OK; 0x01 normal, 0x07 in fault episodes (high; LONG_COMMANDS.md §1 table)
- `bit 66 (MainMode_ACC)` 1 in modes 1, 2, 4 (cruise available) (high; LONG_COMMANDS.md §1 table)
- `bits 68-70 (ACCMode)` 0 off, 1 active, 2 gas override, 4 paused after brake cancel (high; LONG_COMMANDS.md §1 table)
- `bits 88-90 (DISTANCE_SETTING)` 2 in modes 1/2 (stock), 0 in modes 0/4; openpilot sends 7 when enabled (high value / low meaning; LONG_COMMANDS.md §1 table; scan cruiseEnabled ~ bits 89:1 r=+0.999)
- `bits 96-103 (byte 12, VSetDis)` set speed in mph = round(vCruise_kph x 0.6214); 0xFF when off (high; LONG_COMMANDS.md §1 table; scan vCruise ~ bits 98:6 r=+1.000)
- `bits 105-107 (SET_ME_2)` constant 4 (6 only in fault frames) (high; LONG_COMMANDS.md §1 table)
- `bits 128-138 (aReqValue) and 140-150 (aReqRaw)` acceleration request, 0.01 scale; aReqRaw is the controller target (high; LONG_COMMANDS.md §1 table)
- `bits 192-202 (desired distance)` desired gap; stock 5.0 + 1.11 v m at gap 2 (medium; LONG_COMMANDS.md §4 item 7)
- openpilot relevance: Generated by openpilot as the ACC/SCC frame for the car. The report documents the stock values it must match (modes, set speed, ObjValid, distance). Known mismatches in the logged versions are listed in LONG_COMMANDS.md §4.
- open: Meaning of DISTANCE_SETTING values 0/2/7 (value known, meaning low). Stock behaviour with a lead while engaged is not observed. The 0x1A0 handover and counter restart are described in LONG_COMMANDS.md §4 item 11.

### 0x1aa (bus 1) CRUISE_BUTTONS_ALT
- `48:8 (byte 6)` speed-like value, correlates with vEgo (r=+0.998), vEgoRaw (r=+0.998) and gps.speed (r=+0.992) (medium; canq scan: vEgo ~ bits 48:8 r=+0.998)
- `36:3 (LE)` CRUISE_BUTTONS, button press code (low; hyundai_canfd.dbc CRUISE_BUTTONS_ALT (press events not checked here))
- `34:1 / 41:1 / 39:1 / 30:1 (LE)` ADAPTIVE_CRUISE_MAIN_BTN, NORMAL_CRUISE_MAIN_BTN, LDA_BTN, DISTANCE_UNIT (low; hyundai_canfd.dbc CRUISE_BUTTONS_ALT (not checked))
- openpilot relevance: Cruise button presses and speed; openpilot reads it (used_by_opendbc_hyundai is true).
- open: The button bits are DBC-only; speed byte is a scan correlation, not a confirmed scale.

### 0x1b0 (bus 1) [ECAN_0x1b0_unnamed]
- openpilot relevance: none known
- open: Which ECU sends it and what bytes 11-25 mean. A payload-based scan could help.

### 0x1b5 (bus 1) FR_CMR_03_50ms
- `24:3 (LE)` Info_LftLnQualSta, left lane quality (medium; hyundai_canfd.dbc FR_CMR_03_50ms; HUD_FINDINGS.md:61)
- `27:2 (LE)` Info_LftLnDptSta, left lane departure state (low; hyundai_canfd.dbc FR_CMR_03_50ms)
- `29:14 (LE signed)` Info_LftLnPosVal, left lane position (low; hyundai_canfd.dbc FR_CMR_03_50ms)
- `43:10 (LE signed)` Info_LftLnHdingAnglVal, left lane heading (low; hyundai_canfd.dbc FR_CMR_03_50ms)
- `64:16 / 80:16 (LE signed)` Info_LftLnCvtrVal / Info_LftLnCrvtrDrvtvVal, left lane curvature and its derivative (low; hyundai_canfd.dbc FR_CMR_03_50ms)
- `96:3 onward (LE)` Info_RtLnQualSta and the matching right-lane fields (low; hyundai_canfd.dbc FR_CMR_03_50ms)
- openpilot relevance: Camera lane geometry used by LFA; opendbc already uses it. Lane quality may help explain LKA_RcgSta.
- open: Only the lane-quality bit is cited by the report; the geometry fields are DBC-only.

### 0x1ba (bus 1) ADAS_CMD_50_50ms
- `30:1 (LE)` leftBlindspot, left blind-spot object (high; canq scan: leftBlindspot ~ bits 30:1 r=+0.992)
- `32:1 (LE)` rightBlindspot, right blind-spot object (high; canq scan: rightBlindspot ~ bits 32:1 r=+1.000)
- `64:1 (LE)` gearD, drive gear state (scan) (medium; canq scan: gearD ~ bits 64:1 r=+0.972)
- `31:2 (BE) / 32:2 (LE)` BCW_LtIndSta / BCW_RtIndSta, BCW indicator state for the mirror lamps (medium; hyundai_canfd.dbc; HUD_FINDINGS.md:65 and :88)
- openpilot relevance: Blind-spot warning state for the mirror lamps; the replaced frame has to carry these bits.
- open: Mirror-lamp value mapping (0/1/2) taken from the report, not decoded further here.

### 0x1cf (bus 1) CRUISE_BUTTONS (opendbc name; decoded in the media report)
- `16:3 (byte 2 bits 0-2)` cruise buttons +, -, cancel and gap, as the report decodes them (medium; MEDIA_HUD.md:59 (report: 0x1cf CRUISE_BUTTONS bits 16:3); byte 2 has 5 values, flip 0.004)
- `19` ACC main button (medium; MEDIA_HUD.md:59)
- `23 and 25/27` LDA button and paddles (medium; MEDIA_HUD.md:59)
- `byte 0` 39 values, changes every frame, probably a counter or checksum; not analysed (low; fact sheet byte 0 (39 distinct, flip 0.99))
- openpilot relevance: Source of cruise button events for openpilot (set, resume, cancel, gap). Already read into carState.buttonEvents per MEDIA_HUD.md:60.
- open: The byte 0 role. The layout comes from the report (MEDIA_HUD.md:59-60); not re-checked here.

### 0x1da (bus 1) ADRV_0x1da (opendbc name)
- `0:16 and 16:8` integrity, not analysed (high; 32-byte CAN-FD frame rule; fact sheet)
- openpilot relevance: Replaced by openpilot's PE frame. The constant payload is easy to reproduce, so the replacement is low risk for this frame.
- open: The fault values seen in route K (HUD_FINDINGS.md:66) are not in the constant sample.

### 0x1e0 (bus 1) LFAHDA_CLUSTER
- `bit 47 (LFA_ICON, 2 bits 47-48)` LFA standby icon: 1 = standby (white); the LFA button toggles it (medium; HUD_FINDINGS.md:27)
- `bits 24, 26 (byte 3 0x02 to 0x07)` cluster "LFA/HDA fault" indication; set together in the fault routes (high; STATIC_STARTUP.md:42 (co-occurrence))
- `bit 31 (HDA_ICON, DBC name only)` HDA icon state; meaning not checked (low; dbc LFAHDA_CLUSTER)
- `bytes 0-2` integrity field (CRC16 + counter on a >8-byte CAN-FD frame); not analysed (high; fact likely_crc_counter_bytes)
- openpilot relevance: The cluster LFA/HDA icon and fault indicator come from this frame, so openpilot must reproduce it. The report says a fault shows here in the B and A routes.
- open: Whether bit 31 (HDA icon) is driven at all. Confirm the icon bit against the cluster behaviour.

### 0x1e5 (bus 1) BLINDSPOTS_FRONT_CORNER_1
- `30:2 (LE)` reverse/rear state, 2 while in reverse gear (1295 of 1500 reverse frames) (medium; HUD_FINDINGS.md:41)
- `24:1 (BE)` REVERSING per DBC (low; hyundai_canfd.dbc BLINDSPOTS_FRONT_CORNER_1; conflicts with HUD_FINDINGS.md:41)
- `88:1 (LE)` mostly 1 while stopped (low; HUD_FINDINGS.md:42 (scan + per-segment))
- openpilot relevance: Reverse state for the rear cross-traffic display; openpilot does not need it for control.
- open: Reconcile REVERSING at bit 24 (DBC) with the report bits 30:2; the crosstab in HUD_FINDINGS.md:41 is the stronger evidence.

### 0x1ea (bus 1) ADRV_0x1ea (opendbc name)
- `0:16 and 16:8` integrity, not analysed (high; 32-byte CAN-FD frame rule)
- `26, 28 (byte 3 bits 2 and 4)` ADAS fault flags, 0x08 to 0x1C in the fault episode (generic) (medium; STATIC_STARTUP.md:39 (co-occurrence high, meaning medium); the DBC calls the bit SET_ME_1C or NEW_SIGNAL_1)
- `32, 34 (byte 4 bits 0 and 2)` ADAS fault flags, 0x00 to 0x05 in the fault episode (medium; STATIC_STARTUP.md:39)
- openpilot relevance: Replaced by openpilot's PE frame, so the ADAS fault flags from the stock ECU are not sent. The fault state itself is the ADAS fault that openpilot must not show as stock.
- open: Whether the bits are the same in other fault types. Bytes 3 and 4 are the only varying data bytes, with 2 values each.

### 0x1eb (bus 1) [ECAN_0x1eb_wake_shutdown]
- openpilot relevance: none known
- open: What byte 3 values mean and which wake or shutdown event they track.

### 0x1f0 (bus 1) [ECAN_0x1f0_unnamed]
- `51:1 (byte 6 bit 3)` correlates with gearP (meaning not established) (low; scan gearP ~ bits 51:1 r=+0.957)
- openpilot relevance: none known
- open: Whether bit 51 is a P-related state or a coincidence of a low-rate change. No report mention.

### 0x1f5 (bus 1) [unnamed 0x1f5]
- `bytes 0-2` integrity field (CRC16 + counter on a >8-byte CAN-FD frame); not analysed (high; fact likely_crc_counter_bytes)
- `bytes 6, 16, 18, 20, 25, 31` two- or six-value bytes, rare change; meaning unknown (low; fact varying_bytes)
- `bytes 7, 10, 11, 12, 13, 17, 19, 21, 24, 30` many values, meaning unknown (low; fact varying_bytes)
- openpilot relevance: None known.
- open: Sender and what the varying fields encode. Could be a road or map message; not tested.

### 0x1fa (bus 1) FR_CMR_02_100ms
- `33:8` ISLW_SpdCluMainDis, speed-limit sign shown as the speed limit (mph) (high; HUD_FINDINGS.md:31 (about 97 percent time-aligned match with 0x162 SPEEDLIMIT); HUD_FINDINGS.md:37; hyundai_canfd.dbc 33|8)
- `bit not given` ISLA_SpdWrn; 1 = overspeed warning on 0x162 FLASH (medium; HUD_FINDINGS.md:32)
- `bit not given` ISLA_AddtnlSign; 8 = STOP sign on 0x162 SIGNS (medium; HUD_FINDINGS.md:33)
- `0:24 integrity` FR_CMR_Crc2Val and AlvCnt2Val (DBC) plus bytes 0-2. Not analysed. (high; hyundai_canfd.dbc FR_CMR_02 layout; fact likely_crc_counter_bytes [0,1,2])
- openpilot relevance: Speed-limit and sign source for the cluster; openpilot's use is not established in this key.
- open: Bit positions of ISLA_SpdWrn and ISLA_AddtnlSign; the full sign-type table.

### 0x200 (bus 1) ADRV_0x200
- `bit 28 (byte 3 bit 4)` forward safety / SCC subsystem fault; byte 3 0x0C to 0x1C in the B routes (medium; STATIC_STARTUP.md:40)
- `bit 39 (byte 4 bit 7)` same fault group; byte 4 0x40 to 0xC0 in the B routes (medium; STATIC_STARTUP.md:40)
- `bits 40, 42, 45 (byte 5)` same fault group; byte 5 0x1A to 0x3F in the B routes (medium; STATIC_STARTUP.md:40)
- `bytes 0-2` DBC names bytes 0-1 CHECKSUM and byte 2 COUNTER, but README.md:14 says this 8-byte frame has no HKG CRC. Not treated as integrity here (low; dbc ADRV_0x200 vs README.md:14)
- openpilot relevance: Replaced by openpilot. The fault bits flag a forward-safety or SCC unavailable state in the stock B-route, so a copy that leaves them zero reports the system as healthy.
- open: Whether bytes 0-2 are a counter or CRC (DBC and README disagree). Meaning of the DBC SET_ME constants.

### 0x205 (bus 1) [DRIVE_MODE_EV? length mismatch]
- `byte 3 (bits 24:8)` DRIVE_MODE (DBC name); observed values 0x01, 0x02, 0x05; mapping unknown (low; dbc DRIVE_MODE_EV; fact varying_bytes)
- `bytes 0-2` integrity field (CRC16 + counter on a >8-byte CAN-FD frame); not analysed (high; fact likely_crc_counter_bytes)
- openpilot relevance: Possibly the EV drive mode (the DBC name suggests it), which could matter for torque or regen. Not used by openpilot or opendbc per the fact sheet, though opendbc lists the name.
- open: What 0x01, 0x02 and 0x05 correspond to (Eco, Normal, Sport?). Not established from the logs.

### 0x20a (bus 1) [seatbelt-status candidate 0x20a]
- `bit 38 (byte 4 bit 6)` anticorrelates with seatbeltUnlatched (scan r=-0.967); the sign suggests the bit is set when the belt is buckled (medium; scan seatbeltUnlatched ~ bits 38:1)
- `byte 3 (bits 24-31)` values 0x48, 0x50, 0x51; meaning unknown (low; fact top values)
- `bytes 0-2` integrity field (CRC16 + counter on a >8-byte CAN-FD frame); not analysed (high; fact likely_crc_counter_bytes)
- openpilot relevance: A seatbelt-status candidate; not used by openpilot or opendbc per the fact sheet.
- open: Confirm the bit-38 polarity against a belt test; meaning of byte 3.

### 0x216 (bus 1) RADAR_0x216
- `bytes 0-2` integrity field (CRC16 + counter on a >8-byte CAN-FD frame); not analysed (high; fact likely_crc_counter_bytes)
- `bytes 3-31` constant over the logs (high; fact varying_bytes empty apart from bytes 0-2)
- openpilot relevance: None. The MRR30 DBC range does not apply to this car (README.md:22-23).
- open: Why the DBC has the name at all; the payload is constant.

### 0x225 (bus 1) [unnamed 0x225]
- `bytes 0-2` integrity field (CRC16 + counter on a >8-byte CAN-FD frame); not analysed (high; fact likely_crc_counter_bytes)
- `bytes 4, 9` many values, slow change; meaning unknown (low; fact varying_bytes)
- `bytes 5, 8, 13` two or three values each (0x20/0x21, 0x00/0x20, 0x01/0x03); meaning unknown (low; fact top values)
- openpilot relevance: None known.
- open: Sender and purpose.

### 0x235 (bus 1) [ECAN_0x235_unnamed]
- openpilot relevance: none known
- open: Which ECU sends it and what the data bytes mean.

### 0x250 (bus 1) [ECAN 0x250 24-byte]
- openpilot relevance: Unknown.
- open: No DBC name, no report mention, no scan. Meaning unknown.

### 0x255 (bus 1) [ECAN_0x255_unnamed]
- openpilot relevance: none known
- open: Which ECU sends it and what the varying bytes mean.

### 0x25a (bus 1) [unnamed 0x25a]
- `bytes 0-2` integrity field (CRC16 + counter on a >8-byte CAN-FD frame); not analysed (high; fact likely_crc_counter_bytes)
- `byte 24` values 0x0C and 0x0A (canq changes check at 54 s); meaning unknown (low; canq.py changes 0x25a --bus 1; fact varying_bytes (flip 0.62))
- `bytes 3, 12, 13, 18, 27, 28, 30` vary, mostly small sets; meaning unknown (low; fact varying_bytes)
- openpilot relevance: None known.
- open: What drives the byte-24 changes; the sender.

### 0x288 (bus 1) [unnamed 0x288]
- `bytes 0-2` change in every frame; for an 8-byte frame not treated as integrity; meaning unknown (low; fact varying_bytes; examples)
- `bytes 3-7` near-constant (examples 00 54 05 00 40) (medium; fact example payloads)
- openpilot relevance: None known.
- open: Whether bytes 0-2 are a 24-bit value, a counter-plus-CRC, or sensor data.

### 0x28e (bus 1) [unnamed 0x28e]
- `bytes 4-19 (4-byte words)` float32 big-endian in the examples (331.4, 331.5, 644.9, 473.0); meaning not established (low; my decode of fact example payloads (python struct check))
- `bytes 0-3` vary; meaning unknown (low; fact varying_bytes)
- openpilot relevance: None known. A map or path-type message would matter for long control, but nothing here shows that.
- open: Whether the float reading holds across the drive, and which quantity the four words describe. Sender unknown.

### 0x29a (bus 1) [ECAN_0x29a_unnamed]
- openpilot relevance: none known
- open: Whether bytes 0-2 are a checksum and counter on this 8-byte frame, and what it carries otherwise (no varying data bytes seen).

### 0x29b (bus 1) [ECAN 0x29b, sparse]
- openpilot relevance: none established
- open: Meaning; sender.

### 0x29e (bus 1) [unnamed 0x29e]
- `bytes 4-19 (4-byte words)` small float32 values in big-endian order in the examples; meaning not established (low; my decode of fact example payloads (python struct check))
- `bytes 0-3` vary; meaning unknown (low; fact varying_bytes)
- openpilot relevance: None known. If these are polynomial coefficients for a path or curve, they would matter for lateral planning; this is a guess and is not evidenced.
- open: Whether these are polynomial coefficients, and the sender. Compare with the 0x28e frame.

### 0x2aa (bus 1) [ECAN_0x2aa_state_transition]
- `136:1 (byte 17 bit 0)` state flag that flips at the READY transition (low; STATIC_STARTUP.md:109 (0x2AA b136) and :118 (0x2AA +0.09 after the READY change); scan steerFaultTemporary ~ bits 136:1 r=-0.990)
- `224:1 (byte 28 bit 0)` correlates with gearP (not established) (low; scan gearP ~ bits 224:1 r=+0.971)
- openpilot relevance: A READY-transition signal that openpilot could use for startup timing, if confirmed.
- open: Sender and DBC name. Whether bit 136 is the state itself or a side effect. Bytes 0-2 are integrity.

### 0x2af (bus 1) HOD_FD_01_100ms
- `18:3 (big-endian in DBC)` HOD_Dir_Status; value is byte 2 low three bits, observed 0 to 4 (medium; hyundai_canfd.dbc HOD_FD_01 18|3@0+; fact varying_bytes byte 2 values 00-04 (five values))
- `48:2` HOD_Option; byte 6 low two bits, constant 2 in all examples (low; hyundai_canfd.dbc 48|2; example payloads byte 6 = 02)
- `0:16 integrity` Bytes 0-1 flagged as likely CRC/counter by the scan. Not analysed. (high; fact likely_crc_counter_bytes [0,1])
- openpilot relevance: Unknown function; not used by openpilot and not referenced in any report.
- open: Meaning of HOD_Dir_Status values 0-4; bytes 4-5 (NEW_SIGNAL_2 and 3); what drives the changes (127 per minute).

### 0x2b0 (bus 1) [ECAN_0x2b0_unnamed]
- openpilot relevance: none known
- open: Meaning of bytes 10 and 11.

### 0x2b4 (bus 1) [ECAN 0x2b4, steering-fault state]
- `106:1 (byte 13 bit 2)` Tracks steerFaultTemporary (inverted) (medium; scanfast r=-0.983; STATIC_STARTUP.md:109, 118-119)
- openpilot relevance: Steering-fault state; may help time when lateral control is allowed to resume.
- open: Full map of the other varying bytes (5, 13, 23) and the state values; sender.

### 0x2b5 (bus 1) [VCU_status_0x2b5]
- `bit 46 (byte 5 bit 6)` ACC torque control active: 1 in mode 1, 0 in override or paused; same in stock and ours (99.9%) (high; LONG_COMMANDS.md:86; scan carControl.longActive ~ bit 46 r=+0.967)
- `bit 24 (byte 3 bit 0)` anticorrelates with steerFaultTemporary (scan r=-0.993) (medium; scan steerFaultTemporary ~ bits 24:1)
- `byte 24 (report only)` report says a READY signal rises here (STATIC_STARTUP.md:107-118); the fact sheet does not list byte 24 as varying and a 20-event canq sample showed no byte-24 change (low; STATIC_STARTUP.md:107-118 vs fact varying_bytes; canq.py changes 0x2b5 --bus 1)
- `bytes 0-2` integrity field (CRC16 + counter on a >8-byte CAN-FD frame); not analysed (high; fact likely_crc_counter_bytes)
- openpilot relevance: The powertrain view of ACC torque control. The report says it matches between stock and openpilot, so openpilot long control is visible to the VCU as expected.
- open: Byte 24 READY claim not reproduced on bus 1 here; the report may refer to another bus. Scale of the other varying fields.

### 0x2ba (bus 1) FR_CMR_04_40ms
- `bytes 0-1 and 2 (DBC CRC and counter names)` FR_CMR_Crc4Val and FR_CMR_AlvCnt4Val; integrity, not analysed (high; dbc FR_CMR_04_40ms; INTEG)
- `bits 24:2, 26:4, 30:2` IFSref_FR_CMR_Sta, IFSref_VehNumVal, IFSref_ILLAmbtSta (DBC names only) (low; dbc FR_CMR_04_40ms)
- `bits 32:9 onward (per vehicle slot)` IFSref_VehLftAngl1Val, IFSref_VehRtAngl1Val, IFSref_VehDst1Val and similar (DBC names only) (low; dbc FR_CMR_04_40ms)
- openpilot relevance: None found. Not used by opendbc. The report lists FR_CMR_01 as the ADAS map message source (HUD_FINDINGS.md:83-84), which is a separate frame.
- open: Whether the angle and distance fields are real camera geometry. Not checked against the drive.

### 0x2bf (bus 1) [ECAN 0x2bf static]
- open: None significant.

### 0x2c0 (bus 1) [unnamed 0x2c0]
- `bytes 0-2` integrity field (CRC16 + counter on a >8-byte CAN-FD frame); not analysed (high; fact likely_crc_counter_bytes)
- `bytes 11, 21, 22, 29, 30` vary; meaning not decoded (low; fact varying_bytes)
- openpilot relevance: None known.
- open: Sender and content.

### 0x2d1 (bus 1) [ECAN 0x2d1, head-unit candidate]
- `byte 2` Changes over 124 values; possibly position data, unverified (low; fact varying_bytes; HUD_FINDINGS.md:82)
- openpilot relevance: Head-unit GPS-related candidate; not used by openpilot.
- open: Whether byte 2 is latitude or another value; scale and units.

### 0x2d2 (bus 1) [head-unit GPS longitude 0x2d2]
- `bits 23:41 (signed)` longitude, scale 360/2^41 degrees; matches gpsLocationExternal to about 1e-4 deg (high; HUD_FINDINGS.md:43; HUD_FINDINGS.md:80)
- `bytes 0-2 (other bytes)` vary; not decoded beyond the longitude field (low; fact varying_bytes)
- openpilot relevance: A car-side GPS cross-check. Not used by openpilot for control.
- open: Latitude not located (HUD_FINDINGS.md:82 suggests 0x2d1, 0x2d4, 0x333, 0x334). Sender ECU is inferred from the report wording.

### 0x2d3 (bus 1) [head-unit speed value 0x2d3]
- `bits 20:8` speed-like value, correlates with vEgo (r=+0.997) and vEgoRaw (r=+0.997) (medium; canq scan: vEgo ~ bits 20:8 r=+0.997; HUD_FINDINGS.md:82)
- openpilot relevance: Another speed source from the head unit; possibly useful as a cross-check.
- open: Exact scale and sign; the scan window straddles bytes 2 and 3 and is not aligned to the report.

### 0x2d4 (bus 1) [ECAN 0x2d4, head-unit candidate]
- `byte 4` Steps up by one at each change (monotone counter-like), possibly a count (low; canq changes 0x2d4 bus 1 (timeline); fact varying_bytes byte 4 171 values)
- openpilot relevance: Not used by openpilot.
- open: Whether byte 4 is a count, time or another quantity; whether latitude sits elsewhere in the frame.

### 0x2dc (bus 1) [unnamed 0x2dc, multiplexed]
- `mux selector (not identified)` 12 pages; selector byte not located (low; HUD_FINDINGS.md:86; fact varying_bytes)
- `bytes 0-13` change on most frames (page rotation or content); meaning not decoded (low; fact varying_bytes)
- openpilot relevance: None known. Possibly map or identity data (the report guesses static).
- open: Find the selector byte, then decode each page. Confirm whether the content is constant per page as the report says.

### 0x2e0 (bus 1) MANUAL_SPEED_LIMIT_ASSIST
- `62:1 (LE)` steerFaultTemporary correlate (state bit) (medium; canq scan: steerFaultTemporary ~ bits 62:1 r=-0.993; STATIC_STARTUP.md:109)
- `26:2 / 38:1 (LE)` MSLA_STATUS / MSLA_ENABLED (low; hyundai_canfd.dbc MANUAL_SPEED_LIMIT_ASSIST (not checked))
- `55:8 (BE)` MAX_SPEED, manual max speed (low; hyundai_canfd.dbc (not checked against data))
- `144:8 (LE)` MAX_SPEED_COPY, duplicate of MAX_SPEED (low; hyundai_canfd.dbc)
- openpilot relevance: Manual speed-limit assist state and max speed; openpilot uses this DBC (used_by_opendbc_hyundai is true).
- open: The steerFaultTemporary correlation is a state bit, not a speed field; MAX_SPEED value not checked.

### 0x2e5 (bus 1) [ECAN 0x2e5, almost constant]
- openpilot relevance: none established
- open: Meaning of the rare changes; sender.

### 0x2e8 (bus 1) [static 0x2e8]
- openpilot relevance: none (constant)
- open: Sender and purpose.

### 0x2f6 (bus 1) [ECAN 0x2f6 start-up]
- openpilot relevance: none known
- open: Meaning unknown.

### 0x2f9 (bus 1) [ECAN_0x2f9_unnamed_pulse]
- openpilot relevance: none known
- open: Which event changes bytes 0-2 and 4.

### 0x2fa (bus 1) [unnamed 0x2fa]
- `bytes 0-2` integrity field (CRC16 + counter on a >8-byte CAN-FD frame); not analysed (high; fact likely_crc_counter_bytes)
- `bytes 4, 8, 15, 22` vary; meaning not decoded (low; fact varying_bytes)
- openpilot relevance: None known.
- open: Sender and content.

### 0x2fb (bus 1) [ECAN 0x2fb slow]
- openpilot relevance: none known
- open: Meaning unknown.

### 0x2ff (bus 1) [static 0x2ff, integrity bytes only]
- openpilot relevance: none (no content)
- open: Sender.

### 0x301 (bus 1) [ECAN 0x301, text stream]
- openpilot relevance: none established
- open: Whether the scan's integrity flag is right for this message, and what the text is.

### 0x30a (bus 1) [ECAN 0x30a, sparse changes]
- openpilot relevance: none established
- open: Meaning of the rare changes; sender.

### 0x315 (bus 1) [static 0x315, integrity bytes only]
- openpilot relevance: none (no content)
- open: Sender.

### 0x31a (bus 1) [unnamed 0x31a]
- `bytes 0-2` integrity field (CRC16 + counter on a >8-byte CAN-FD frame); not analysed (high; fact likely_crc_counter_bytes)
- `bytes 8-21` many values; not decoded (low; fact varying_bytes; HUD_FINDINGS.md:85 (candidate only))
- openpilot relevance: If it is ADASIS-like map data it would matter for speed and curve planning; the report only calls it a candidate.
- open: Whether it is map data; the sender; the field layout.

### 0x31f (bus 1) [static 0x31f]
- openpilot relevance: none (constant)
- open: Sender and purpose.

### 0x320 (bus 1) [unnamed 0x320]
- `bytes 0-2` integrity field (CRC16 + counter on a >8-byte CAN-FD frame); not analysed (high; fact likely_crc_counter_bytes)
- `bytes 3, 5, 6, 12, 13, 15-17, 25, 28, 31` small value sets (2-6 values each); meaning unknown (low; fact varying_bytes)
- `byte 25` 0x00 to 0x05 and 0xff (6 values); meaning unknown (low; fact top values)
- openpilot relevance: None known.
- open: Sender and purpose.

### 0x321 (bus 1) [ECAN 0x321, almost constant]
- openpilot relevance: none established
- open: Meaning of byte 23.

### 0x325 (bus 1) [ECAN 0x325, state bits]
- openpilot relevance: none established
- open: Field meanings; sender.

### 0x330 (bus 1) [ECAN 0x330 32-byte]
- openpilot relevance: Unknown; possibly head-unit or map data.
- open: HUD_FINDINGS.md:82 suggests trying 0x2d1, 0x2d4, 0x333 and 0x334 for latitude, not 0x330.

### 0x331 (bus 1) [unnamed 0x331]
- `byte 0 bit 7` switches between 0x11 and 0x91 (rare); meaning unknown (low; fact varying_bytes (flip 0.00))
- `byte 1` 0xef or 0xff, rare; meaning unknown (low; fact varying_bytes (flip 0.00))
- openpilot relevance: None known.
- open: What triggers the rare switches. The head-unit frames 0x332 and 0x371 are in the report, but 0x331 is not.

### 0x332 (bus 1) [head-unit GPS longitude candidate, 0x332]
- `23:41 LE signed` GPS longitude, 360/2^41 deg per bit (report layout, same as 0x2d2) (medium; HUD_FINDINGS.md:80-81; not re-verified here)
- openpilot relevance: Position context for the HUD and the drive logs; not used by openpilot.
- open: Re-check the layout on this frame; the report gives no check of 0x332 by itself.

### 0x333 (bus 1) [head-unit speed-like field, 0x333]
- `36:8 LE` Speed-like value; correlates with vEgo and gps.speed (scale not fitted) (medium; scanfast r=+0.980 (vEgo), +0.983 (gps.speed))
- openpilot relevance: Speed source for the head-unit display; not used by openpilot in this key.
- open: Scale and units; whether this is a stable vehicle speed or GPS speed; latitude is still not found.

### 0x334 (bus 1) [head-unit 0x334 8-byte]
- openpilot relevance: Possibly a GPS latitude field; not verified.
- open: HUD_FINDINGS.md:82 lists 0x334 as a latitude candidate to try, not tested.

### 0x33a (bus 1) [ECAN_0x33a_unnamed]
- openpilot relevance: none known
- open: Meaning of bytes 8 and 10 and the sender.

### 0x345 (bus 1) ADRV_0x345
- `bit 30 (byte 3 bit 6)` lane/LFA-side fault: 0x15 to 0x55 in the A routes only (medium; STATIC_STARTUP.md:41)
- `bit 35 (byte 4 bit 3)` same fault group: 0x00 to 0x08 in the A routes only (medium; STATIC_STARTUP.md:41)
- `bytes 0-2` DBC names checksum and counter, but README.md:14 says this 8-byte 0x345 has no HKG CRC. Not treated as integrity (low; dbc ADRV_0x345 vs README.md:14)
- openpilot relevance: Replaced by openpilot. A copy that leaves the fault bits at zero reports the lane system as healthy, which the report says is not the stock behaviour in the A routes.
- open: Whether the bit-30 and bit-35 states are the only fault content. The DBC checksum/counter vs no-CRC conflict.

### 0x34a (bus 1) [ECAN 0x34a 1 Hz static]
- open: None significant.

### 0x351 (bus 1) [unnamed 0x351]
- `byte 0 bit 5` flips between 0xDF and 0xFF; meaning unknown (low; fact varying_bytes and examples)
- openpilot relevance: None known.
- open: What the bit-5 flip means and how often it changes.

### 0x352 (bus 1) [ECAN 0x352 float pair candidate]
- `bytes 0-3 (LE float32?)` possible first float32 (bytes 0-2 are the mantissa, byte 3 the exponent-carrying top byte) (low; HUD_FINDINGS.md:85 hypothesis; byte 3 values 0x40 in the example payloads)
- `bytes 4-7 (LE float32?)` possible second float32, byte 7 = 0x40 in the examples (low; HUD_FINDINGS.md:85 hypothesis; example payloads)
- openpilot relevance: Unknown; a float pair could be a position or a map value.
- open: Float hypothesis not verified; the physical quantity is unknown.

### 0x353 (bus 1) [ECAN_0x353_float_pairs]
- `bytes 0-3 (float32 LE)` a float32 value, first of the pair; meaning not established (low; my check of example payload 0000404071c41c3e (0x40400000 = 3.0); HUD_FINDINGS.md:85)
- `bytes 4-7 (float32 LE)` a float32 value, second of the pair; meaning not established (low; my check of the same payload (0x3E1CC471 = 0.15); HUD_FINDINGS.md:85)
- openpilot relevance: none known
- open: What the float pairs represent (for example a position, distance or curvature). Not established.

### 0x354 (bus 1) [unnamed 0x354]
- `bytes 0-3 (LE float32 in examples)` values near 0.36-0.37; not established (low; my decode of example payloads; HUD_FINDINGS.md:85 (report candidate))
- `bytes 4-7 (LE float32 in examples)` one example gives about 23.3; others zero; not established (low; my decode of example payloads)
- openpilot relevance: If these are map or path floats (the report guesses ADASIS), they would matter for planning. Not established.
- open: Confirm the float layout; identify the quantity. Compare with 0x352 and 0x353.

### 0x355 (bus 1) [ECAN_0x355_identification]
- openpilot relevance: none (identification only)
- open: The mux page map. The identification string is not reproduced here by design.

### 0x357 (bus 1) [unnamed 0x357]
- `bytes 0-2` integrity field (CRC16 + counter on a >8-byte CAN-FD frame); not analysed (high; fact likely_crc_counter_bytes)
- `byte 16` changes often (flip 0.68); meaning unknown (low; fact varying_bytes)
- `byte 18` values 0x03, 0x07, 0x08, 0x0B, 0x0D; meaning unknown (low; fact top values)
- openpilot relevance: None known.
- open: Sender and content.

### 0x35a (bus 1) [ECAN_0x35a_unnamed]
- openpilot relevance: none known
- open: What bytes 0 and 1 carry and what makes them change.

### 0x360 (bus 1) [ECAN 0x360 32-byte]
- openpilot relevance: Unknown.
- open: The MEDIA_HUD.md:65 mirror claim is not checked here.

### 0x36a (bus 1) BLINDSPOTS_FRONT_CORNER_2 (opendbc name)
- `24:8 (byte 3)` SIDE_DETECT_STATE (DBC name); one bit tracks the right blind spot (medium; hyundai_canfd.dbc BLINDSPOTS_FRONT_CORNER_2 SIDE_DETECT_STATE 24|8; scan rightBlindspot ~ bits 27:1 r=+0.985 (bit 27 = byte 3 bit 3))
- `0:16 and 16:8` checksum and counter, not analysed (high; hyundai_canfd.dbc CHECKSUM 0|16, COUNTER 16|8)
- openpilot relevance: Blind-spot input for openpilot (used by opendbc Hyundai); the right side bit is the one tied to the warning.
- open: The left-side bit and the meaning of the other state values in byte 3 (4 distinct values). Scan result only; not checked against a warning event.

### 0x36f (bus 1) [ECAN_0x36f_unnamed]
- openpilot relevance: none known
- open: Meaning of bytes 0 and 1.

### 0x371 (bus 1) UTC date and time (head unit)
- `0-1 (16-bit LE)` Year (high; HUD_FINDINGS.md:44; example ea07 is 2026)
- `byte 2` Month (high; HUD_FINDINGS.md:44)
- `byte 3` Day (high; HUD_FINDINGS.md:44)
- `byte 4` Hour (high; HUD_FINDINGS.md:44)
- `byte 5` Minute (high; HUD_FINDINGS.md:44)
- `byte 6` Second, per the report; the scan also lists byte 6 as likely integrity, which conflicts. Not analysed further. (medium; HUD_FINDINGS.md:44; fact likely_crc_counter_bytes [6])
- openpilot relevance: Clock source for the logs; not used by openpilot.
- open: Resolve the byte 6 conflict between the report (seconds) and the scan flag.

### 0x372 (bus 1) [unnamed 0x372]
- `bytes 0-1, 2-3, 4-5 (16-bit pairs, hypothesis)` three values that rise together (examples 0x00c7 to 0x00d4, 0x0066 to 0x0078, 0x00aa to 0x00ae); meaning unknown (low; fact examples and varying_bytes)
- `bytes 6-7` 0xff 0xff in the examples; meaning unknown (low; fact examples)
- openpilot relevance: None known.
- open: Whether the pairs are 16-bit values and what quantity they count; no scan or report correlation was run.

### 0x373 (bus 1) [ECAN 0x373 1 Hz slow]
- openpilot relevance: Unknown.
- open: The UTC clock is at 0x371 per HUD_FINDINGS.md:81, not this ID; the byte 2 ramp meaning is open.

### 0x374 (bus 1) [unnamed 0x374]
- `byte 2` 0x0C or 0x0D; meaning unknown (low; fact top values)
- `byte 6` 0xDA to 0xDE (5 values); meaning unknown (low; fact varying_bytes)
- `bytes 0, 1, 4, 5` vary; meaning unknown (low; fact varying_bytes)
- openpilot relevance: None known.
- open: Sender and content.

### 0x37f (bus 1) [ECAN 0x37f, constant text]
- openpilot relevance: none established
- open: Meaning of bytes 0-1; what the fixed text identifies.

### 0x380 (bus 1) [ADAS_0x380? length mismatch]
- `bit 83 (DBC STOP_SIGN, byte 10)` outside the 8-byte payload, so the DBC layout does not apply to this frame (low; dbc ADAS_0x380 vs fact length 8)
- `bytes 0-6` vary; meaning not decoded (low; fact varying_bytes)
- openpilot relevance: opendbc lists this name (used_by_opendbc_hyundai=true), but the STOP sign shown on the cluster comes from 0x162 SIGNS (HUD_FINDINGS.md:33).
- open: Whether the 24-byte DBC layout is for a different frame or length. STOP sign source is already known from 0x162.

### 0x382 (bus 1) [ECAN_0x382_state_bits]
- openpilot relevance: none known
- open: Which bits are the 2-4 bit states the report describes, and their events. The report does not name the bits.

### 0x383 (bus 1) [ECAN 0x383, no DBC]
- openpilot relevance: none established
- open: Field meanings; sender.

### 0x384 (bus 1) [ECAN_0x384_unnamed]
- openpilot relevance: none known
- open: Meaning of bytes 0-3 and of the constant 0x21 in byte 7.

### 0x385 (bus 1) [unnamed 0x385]
- `bytes 0-2` change in every frame (128 to 256 values); not treated as integrity for an 8-byte frame; meaning unknown (low; fact varying_bytes)
- `byte 7` 0x03 in the examples (medium; fact example payloads)
- openpilot relevance: None known.
- open: Whether bytes 0-2 are a counter-plus-CRC or sensor data.

### 0x386 (bus 1) [ECAN 0x386 static]
- open: None significant.

### 0x388 (bus 1) [ECAN_0x388_static]
- openpilot relevance: none known
- open: Whether the constant text-like bytes identify something. Not in any report.

### 0x38a (bus 1) [unnamed 0x38a]
- `bytes 0-2` integrity field (CRC16 + counter on a >8-byte CAN-FD frame); not analysed (high; fact likely_crc_counter_bytes)
- `byte 3` 0x3E in all examples (constant); meaning unknown (low; fact example payloads)
- openpilot relevance: None known.
- open: Whether byte 3 is a constant type or version field.

### 0x38c (bus 1) [ECAN_0x38c_adas_status] (replaced ECAN frame)
- `0:16 and 16:8` integrity, not analysed (high; 32-byte CAN-FD frame rule; fact sheet)
- openpilot relevance: Replaced by openpilot's PE frame. Its constant payload makes the replacement low risk, provided the counter and CRC are right.
- open: Whether the stock payload ever changes in other states; HUD_FINDINGS.md:66 says only route-06 faults changed other frames.

### 0x392 (bus 1) [ECAN 0x392, start-up frame]
- openpilot relevance: none established
- open: Field meanings; sender.

### 0x393 (bus 1) [ECAN 0x393, start-up frame]
- openpilot relevance: none established
- open: Field meanings; sender.

### 0x394 (bus 1) [ECAN_0x394_unnamed]
- openpilot relevance: none known
- open: Meaning of bytes 0 and 1, and the events that change them.

### 0x3a0 (bus 1) [ECAN 0x3a0 16-byte status]
- openpilot relevance: Unknown; listed among status frames in README.md:19.
- open: Sender and meaning unresolved.

### 0x3a4 (bus 1) [ECAN 0x3a4 static]
- open: None significant.

### 0x3a6 (bus 1) [ECAN 0x3a6 8-byte; DBC name RADAR_TRACK_3a6 does not fit]
- `40:1 (scan convention, byte 5 bit 0)` gearP, park gear state (inverted) (medium; canq scan: gearP ~ bits 40:1 r=-0.984)
- openpilot relevance: Another gear-state source on the main ECAN.
- open: The DBC track name is wrong for this frame; the bus-0 and bus-2 0x3a6 frames are the 24-byte tracks (0_934 is not in this worklist; 2_934 is).

### 0x3a8 (bus 1) [ECAN_0x3a8_unnamed] (opendbc RADAR_TRACK_3a8 is a 24-byte ACAN radar frame and does not fit this 8-byte bus 1 frame)
- openpilot relevance: none known
- open: What byte 6 flags. Whether the DBC name is a bus-0 match only.

### 0x3a9 (bus 1) [RADAR_TRACK_3a9? length mismatch]
- `bytes 0-7` constant over the logs (example 4d 33 0e 92 04 00 00 00) (high; fact varying_bytes empty; dbc length 24 vs logged length 8)
- openpilot relevance: None. The bus-0 and bus-2 0x3a9 frames carry the track layout (see those keys).
- open: Why an 8-byte constant copy of a radar slot appears on bus 1 (gateway status frame?).

### 0x3ac (bus 1) [RADAR_TRACK_3ac? length mismatch]
- `bytes 0-7` constant over the logs (example 97 f4 20 d7 05 00 00 00) (high; fact varying_bytes empty; dbc length 24 vs logged length 8)
- openpilot relevance: None. The bus-0 0x3ac track slot (its own key) is the layout that matters.
- open: Why an 8-byte constant copy appears on bus 1.

### 0x3ad (bus 1) [ECAN_0x3ad_static] (opendbc RADAR_TRACK_3ad is a 24-byte ACAN radar frame and does not fit this 8-byte bus 1 frame)
- openpilot relevance: none known
- open: Whether the constant value changes in other states.

### 0x3b0 (bus 1) [ECAN 0x3b0, 8-byte frame; RADAR_TRACK_3b0 DBC name does not fit]
- openpilot relevance: none established
- open: Meaning and sender of this 8-byte ECAN frame.

### 0x3b1 (bus 1) [ECAN 0x3b1, 8-byte frame; RADAR_TRACK_3b1 DBC name does not fit]
- openpilot relevance: none established
- open: Meaning and sender.

### 0x3b2 (bus 1) [ECAN 0x3b2, 8-byte frame; RADAR_TRACK_3b2 DBC name does not fit]
- openpilot relevance: none established
- open: Meaning and sender.

### 0x3b5 (bus 1) [ECAN 0x3b5, 32-byte frame; RADAR_TRACK_3b5 DBC name does not fit]
- openpilot relevance: none established
- open: Meaning; sender.

### 0x3c1 (bus 1) BLINKER_STALKS
- `30:1 (BE, byte 3 mask 0x40)` LEFT_BLINKER (high; hyundai_canfd.dbc BLINKER_STALKS; canq.py coincide --event leftBlinker: byte 3 lift 22.3, hit 72 percent vs base 3.2 percent)
- `32:1 (BE)` RIGHT_BLINKER (medium; hyundai_canfd.dbc BLINKER_STALKS (not scanned for rightBlinker))
- `18:1 / 26:1 (BE)` HIGHBEAM_FORWARD / HIGHBEAM_BACKWARD (low; hyundai_canfd.dbc BLINKER_STALKS (not checked))
- `21:2 (BE)` LIGHT_KNOB_POSITION (low; hyundai_canfd.dbc BLINKER_STALKS (not checked))
- openpilot relevance: Turn-signal and high-beam stalk input used by the blinker logic.
- open: Bytes 0-1 also react to blinker events (lift 11.4); their role is not separated from the stalk position.

### 0x3c2 (bus 1) [RADAR_TRACK_3c2? length mismatch]
- `bytes 0-1` vary (17 and 13 distinct values); meaning not decoded (low; fact varying_bytes)
- `byte 2` 0x01, 0x02 or 0x03; meaning unknown (low; fact top values)
- `byte 3` 0x40 or 0x44; meaning unknown (low; fact top values)
- openpilot relevance: None established.
- open: Whether this 8-byte bus-1 frame carries a short or summary track; the DBC length mismatch is the main obstacle.

### 0x3c3 (bus 1) [ECAN 0x3c3, 8-byte frame; RADAR_TRACK_3c3 DBC name does not fit]
- openpilot relevance: none established
- open: Meaning and sender.

### 0x3ca (bus 1) [ECAN 0x3ca static]
- open: None significant.

### 0x3cf (bus 1) [ECAN 0x3cf static]
- open: None significant.

### 0x3d1 (bus 1) [ECAN_0x3d1_power_state] (proposed; no DBC name)
- `24:2 (byte 3 bits 0-1)` power or READY state; the report matches 3 to READY and uses it as a candidate, along with 0x0F5 and 0x035 b30 (medium; STATIC_STARTUP.md:24-25 (agrees with 0x035 b30 and 0x0F5 on 234k samples); :109 state table (0x3D1 [24:2]); :134 (0x3D1 0x21 at start), :139 (0x3D1 0x31/0x39/0x42))
- `byte 3 (other bits)` other state values during start-up (0x21, 0x31, 0x39, 0x42), not decoded (low; STATIC_STARTUP.md:134, :139)
- `bytes 0-2` change 9-10 percent of frames (integrity bytes) (low; fact sheet byte 0 (flip 0.091); 8-byte frame, no rule applied)
- openpilot relevance: Second READY-state source for openpilot startup, cross-checked against 0x0F5 and 0x035 b30 in the report.
- open: Whether bytes 0-2 are integrity (8-byte frame, so unknown). The full value table for byte 3.

### 0x3e0 (bus 1) [ECAN 0x3e0 8-byte]
- openpilot relevance: none known
- open: Meaning unknown.

### 0x3e1 (bus 1) [unnamed 0x3e1]
- `bytes 0-1` vary; meaning not decoded (low; fact varying_bytes)
- `bytes 2-3` 0x00, 0x11, 0x12 (byte 2); 0x00, 0x05, 0x15 (byte 3); meaning unknown (low; fact top values)
- openpilot relevance: None known.
- open: Sender and content.

### 0x3e2 (bus 1) [ECAN_0x3e2_unnamed]
- openpilot relevance: none known
- open: Meaning of bytes 0 and 1.

### 0x3e5 (bus 1) [ECAN_0x3e5_unnamed]
- openpilot relevance: none known
- open: Meaning of bytes 0 and 1.

### 0x3e6 (bus 1) [unnamed 0x3e6]
- `bytes 0-1` 12 values each; meaning not decoded (low; fact varying_bytes)
- openpilot relevance: None known.
- open: Sender and content.

### 0x3f0 (bus 1) [ECAN_0x3f0_unnamed_map_candidate]
- openpilot relevance: Possible map or speed-limit data for ADAS, but unconfirmed. Not used by openpilot.
- open: Whether this is a map-data frame, and what bytes 3, 5, 6, 8 and 9 carry. Bytes 0-2 are integrity.

### 0x3f5 (bus 1) [ECAN_0x3f5_unnamed_map_candidate]
- `80:8 (byte 10)` candidate field, not decoded (low; HUD_FINDINGS.md:85 lists 80:8; byte 10 is the varying byte at bit 80 (my check, 25 distinct values))
- `200:7 (byte 25)` candidate field, not decoded (low; HUD_FINDINGS.md:85 lists 200:7; byte 25 varies (42 distinct, flip 0.52, my check))
- `232:5 (byte 29)` candidate field, not decoded (low; HUD_FINDINGS.md:85 lists 232:5; byte 29 varies (30 distinct, flip 0.52, my check))
- openpilot relevance: Possible map or ADAS data source. Not used by openpilot today.
- open: The meaning of the candidate fields is unconfirmed. Byte 4 and 11 are fixed at two values (00/01), possibly flags. Bytes 0-2 are integrity.

### 0x3f7 (bus 1) [unnamed 0x3f7]
- `byte 4` slow-changing value, 254 distinct values; meaning unknown (low; fact varying_bytes)
- `byte 5` 0x00 or 0x01, rarely changes (low; fact varying_bytes)
- openpilot relevance: None known.
- open: Sender, and whether byte 4 is a timer, odometer-like count or counter.

### 0x3f8 (bus 1) [static 0x3f8]
- openpilot relevance: none (constant)
- open: Sender and purpose.

### 0x3fb (bus 1) [ECAN 0x3fb wake/shutdown frame]
- open: Meaning unknown; too few frames to decode.

### 0x400 (bus 1) [ECAN 0x400 8-byte]
- `byte 4` changes near left-turn-signal events (lift 9.8, hit 72 percent vs base 7.4 percent in a +/-0.5 s window) (low; canq.py coincide --event leftBlinker (this pass))
- openpilot relevance: Possibly a cluster or body status relay; not confirmed.
- open: Hyundai DBC name CLU_CFG11 (hyundai_can.dbc, Vehicle_Type at bit 0) is for a different frame layout and is not adopted here.

### 0x403 (bus 1) [ECAN_0x403_startup]
- openpilot relevance: none known
- open: Which event drives byte 3 (00, 02, 03, 04, 0b, 40). The report places it near gear, brake or start-up events, but this is not checked per frame.

### 0x405 (bus 1) [ECAN_0x405_unnamed]
- openpilot relevance: none known
- open: Meaning of the rare changes in bytes 0, 1, 5 and 7.

### 0x408 (bus 1) [static ASCII 0x408]
- openpilot relevance: none (constant)
- open: Sender and what the digit string identifies.

### 0x409 (bus 1) [ECAN 0x409 static]
- open: None significant.

### 0x40c (bus 1) [ASCII_ID_0x40c]
- `bytes 0-7` constant ASCII text, part or software ID-like (medium; MEDIA_HUD.md:89 (constant 'AYDE3221' in our logs); example payload 4159444533323231)
- openpilot relevance: none (identification only)
- open: Exact string meaning. Not checked against the car's part data.

### 0x40d (bus 1) [ECAN_0x40d_static]
- openpilot relevance: none known
- open: Whether it has a role in another state. Not mentioned in any report.

### 0x410 (bus 1) [ECAN 0x410, no DBC]
- `byte 7` Moves by one at each change (0xd2 to 0xd5 in the timeline); possible counter (low; canq changes 0x410 bus 1 (timeline))
- openpilot relevance: none established
- open: Whether bytes 0-1 move together as a 16-bit value; sender and meaning.

### 0x411 (bus 1) DOORS_SEATBELTS
- `24:1 (LE)` DRIVER_DOOR, driver door open (high; hyundai_canfd.dbc DOORS_SEATBELTS; scan doorOpen bits 24:1 r=+1.000)
- `42:1 (BE)` DRIVER_SEATBELT, driver belt (scan shows it as seatbeltUnlatched, sign inverted) (high; hyundai_canfd.dbc; scan seatbeltUnlatched bits 42:1 r=-0.968)
- `34:1 (BE)` PASSENGER_DOOR (medium; hyundai_canfd.dbc DOORS_SEATBELTS (not scanned))
- `36:1 (BE)` PASSENGER_SEATBELT (medium; hyundai_canfd.dbc DOORS_SEATBELTS (not scanned))
- `52:1 / 56:1 (BE)` DRIVER_REAR_DOOR / PASSENGER_REAR_DOOR (medium; hyundai_canfd.dbc DOORS_SEATBELTS (not scanned))
- openpilot relevance: Driver door and seatbelt state (seatbeltUnlatched, doorOpen) are used by openpilot logic.
- open: Only the driver door and belt bits were scan-checked; passenger and rear bits are DBC-only.

### 0x412 (bus 1) [unnamed 0x412]
- `bytes 0-1` vary (30 and 15 distinct values); meaning unknown (low; fact varying_bytes)
- `byte 5` 0x00 or 0x0c, rare changes (low; fact varying_bytes)
- openpilot relevance: None known.
- open: Sender and purpose.

### 0x413 (bus 1) BLINKERS
- `8:1 (BE)` LEFT_STALK, left turn signal (high; hyundai_canfd.dbc BLINKERS; scan leftBlinker bits 8:1 r=+0.989)
- `10:1 (BE)` RIGHT_STALK, right turn signal (high; hyundai_canfd.dbc BLINKERS; scan rightBlinker bits 10:1 r=+0.990)
- `20:1 / 22:1 (BE)` LEFT_LAMP / RIGHT_LAMP (medium; hyundai_canfd.dbc BLINKERS (not scanned))
- `59:1 / 61:1 / 62:1 (BE)` LEFT_LAMP_ALT / RIGHT_LAMP_ALT / USE_ALT_LAMP (low; hyundai_canfd.dbc BLINKERS (not scanned))
- openpilot relevance: Turn-signal state is used by openpilot (blinker events in the logs).
- open: Lamp bits not checked against data.

### 0x414 (bus 1) [ECAN_0x414_startup]
- `byte 4 and byte 5` two-state flags (00 or 01), possibly the start-up or gear pulse (low; fact sheet varying bytes (2 distinct each); MEDIA_HUD.md:64 places 0x414 near start-up)
- openpilot relevance: none known
- open: What the rare changes in byte 0 (46 distinct values) and the flags in bytes 4 and 5 mean.

### 0x416 (bus 1) [unnamed 0x416]
- `bytes 0-7` constant over the logs (high; fact varying_bytes empty)
- openpilot relevance: None known.
- open: Purpose; a constant frame could be an ID or capability frame.

### 0x417 (bus 1) [unnamed 0x417]
- `bytes 0-7` constant over the logs (high; fact varying_bytes empty)
- openpilot relevance: None known.
- open: Purpose; sibling of 0x416.

### 0x418 (bus 1) [ECAN 0x418 gear-correlated status]
- `30:1 (scan convention, byte 3 bit 6)` gearP, park gear state (medium; canq scan: gearP ~ bits 30:1 r=+0.985)
- openpilot relevance: Gear state from the ECAN, a possible cross-check for gear.
- open: Only the park bit is correlated. Reverse or drive bits not found. MEDIA_HUD.md:64 lists 0x418 as a start-up candidate.

### 0x41a (bus 1) [unnamed 0x41a]
- `bit 50:1 (byte 6 bit 2)` tracks gear R (scan r=+0.983) (medium; scan gearR ~ bits 50:1)
- `bytes 0, 1, 4, 5, 6 (other bits)` vary; meaning unknown (low; fact varying_bytes)
- openpilot relevance: A gear-state candidate. Not used by openpilot or opendbc per the fact sheet.
- open: Whether the gear flag is consistent with the other gear frames (0x422 uses bit 50 for gear P). Meaning of the other varying bytes.

### 0x41b (bus 1) [unnamed 0x41b]
- `bytes 0-1` vary; meaning unknown (low; fact varying_bytes)
- `byte 3` 0x00, 0x06 or 0x09 (low; fact top values)
- `byte 6` 0x10 or 0x20 (low; fact top values)
- openpilot relevance: None known.
- open: Sender and purpose; whether it relates to the gear frames 0x41a and 0x422.

### 0x41c (bus 1) [ECAN 0x41c state]
- `byte 1 high nibble` looks like a 4-bit counter (steps 8, 9, a, b ...) (low; canq.py changes 0x41c --bus 1 (this pass))
- `byte 4` values 0x00, 0x02, 0x04 switch in the timeline; probably a state (low; canq.py changes 0x41c --bus 1 (this pass))
- openpilot relevance: Unknown; could be a charging or energy state (report guess only).
- open: Byte 0 changes almost every frame, which could be a checksum. Burst rate is unexplained.

### 0x41f (bus 1) [ECAN_0x41f_static]
- openpilot relevance: none known
- open: Whether it carries a value in other states. Not mentioned in any report.

### 0x422 (bus 1) [unnamed 0x422]
- `bit 50:1 (byte 6 bit 2)` tracks gear P (scan r=+0.979) (medium; scan gearP ~ bits 50:1; MEDIA_HUD.md:64 association)
- `byte 2` values 0x10, 0x11, 0x50, 0x51, 0x90, 0x91; meaning unknown (low; fact top values)
- openpilot relevance: Gear-state candidate; openpilot does not use it per the fact sheet.
- open: Bit 50 is reported as gear R for 0x41a and gear P here; the two cannot both be simple gear flags. Confirm against the gear frame in the atlas.

### 0x425 (bus 1) [ECAN_0x425_startup]
- openpilot relevance: none known
- open: What bytes 0 and 1 carry and which event changes them. The report links the frame to start-up but this is not checked per frame.

### 0x427 (bus 1) [unnamed 0x427]
- `byte 2` counts 0x00, 0x01, 0x02, 0x03 in the examples; meaning unknown (low; fact varying_bytes and examples)
- `bytes 0-1` four values each, changing with byte 2; meaning unknown (low; fact varying_bytes)
- openpilot relevance: None known.
- open: Whether byte 2 is a 2-bit counter and bytes 0-1 a 16-bit value.

### 0x429 (bus 1) [ECAN_0x429_unnamed]
- openpilot relevance: none known
- open: Meaning of the four-value bytes 0-2. They may be an integrity field, which is not analysed here.

### 0x42a (bus 1) [ECAN 0x42a, no DBC]
- openpilot relevance: none established
- open: Field meanings and sender.

### 0x430 (bus 1) [ECAN 0x430 static]
- open: None significant.

### 0x432 (bus 1) [ECAN 0x432 slow]
- openpilot relevance: none known
- open: Meaning unknown; rare changes suggest a slow state.

### 0x434 (bus 1) [static 0x434]
- openpilot relevance: none (constant)
- open: Sender and purpose.

### 0x435 (bus 1) [unnamed 0x435]
- `byte 7 (bits 56:8, signed)` tracks vehicle speed (scan vEgo r=+0.986); unit not verified (medium; scan vEgo ~ bits 56:8 signed)
- `bit 30 (byte 3 bit 6)` tracks gear P (scan r=+0.979) (medium; scan gearP ~ bits 30:1)
- `bytes 0-1` vary (256 and 15 distinct); meaning unknown (low; fact varying_bytes)
- openpilot relevance: A speed source candidate; not used by opendbc.
- open: Speed unit and scale for the signed byte; meaning of bytes 0-1.

### 0x437 (bus 1) [static 0x437]
- openpilot relevance: none (constant)
- open: Sender and purpose.

### 0x440 (bus 1) [ECAN 0x440 static]
- open: None significant.

### 0x442 (bus 1) [ECAN 0x442, no DBC]
- `bytes 5-6` Few values in 0x20 steps; possible state codes, unverified (low; fact sheet varying_bytes (3-4 values each))
- openpilot relevance: none established
- open: Meaning of the stepped values and what triggers them.

### 0x444 (bus 1) [unnamed 0x444]
- `byte 3` 0x00, 0x20, 0x40 or 0x60; meaning unknown (low; fact top values; MEDIA_HUD.md:64 association only)
- `byte 5` 0x50, 0x51, 0x54 or 0x55; meaning unknown (low; fact top values; MEDIA_HUD.md:64 association only)
- openpilot relevance: None known.
- open: Whether the gear and start-up association is real; what the state bits mean.

### 0x445 (bus 1) [ECAN 0x445, START-press pulse]
- `42 (byte 5 bit 2)` 0.2 s pulse at every START press and at power-off (medium; STATIC_STARTUP.md:123, 139, 141)
- `bytes 0-1` Vary; meaning not mapped (low; fact sheet varying_bytes)
- openpilot relevance: Marks the start sequence on the bus. Could help detect start events in logs.
- open: Full field map; sender; what the pulse signals inside the ECU.

### 0x448 (bus 1) STEERING_WHEEL_MEDIA_BUTTONS (opendbc names MODE_BUTTON and CUSTOM_BUTTON do not fit this car)
- `0:8` checksum, changes every frame (integrity, not analysed) (high; MEDIA_HUD.md:27-28 table; fact varying bytes 0 (42 distinct, flip 1.0))
- `12:4` counter (cycles 15 values, 0 skipped) (high; MEDIA_HUD.md:27-28 table)
- `26:2` rocker A, direction 1 (seek or track next, inferred); 0 released, 1 pressed (medium; MEDIA_HUD.md:44 (183 presses, 46 segments); the button exists (high), its function is inferred)
- `28:2` rocker A, direction 2 (seek or track previous, inferred) (medium; MEDIA_HUD.md:45 (24 presses, often after 26 presses))
- `24:2` probable mute or audio toggle, toggles 0x60d bit 22 (medium; MEDIA_HUD.md:46 (4 of 4 presses toggle 0x60d bit 22))
- `34:2 and 38:2` rocker B (volume, likely), 34 direction 1 and 38 direction 2 or another button (low; MEDIA_HUD.md:47-48)
- `30:2, 32:2, 36:2, bytes 5-7` never pressed in logs; probably voice, phone, mode and custom buttons (low; MEDIA_HUD.md:49)
- openpilot relevance: Wheel-button input that could drive openpilot controls, for example the set/resume or cancel path. Only the button presence is confirmed.
- open: Whether the rocker and mute meanings are correct: MEDIA_HUD.md:51-53 notes they are inferred and section 6 has the test. Volume, track changes and play state are not visible on ECAN (MEDIA_HUD.md:55). The decode is from the report and was not re-checked here.

### 0x449 (bus 1) [ECAN 0x449 slow]
- openpilot relevance: none known
- open: Meaning unknown. Could be a slow state; no correlation found in this pass.

### 0x44b (bus 1) [ECAN 0x44b, text and counter-like byte]
- `bytes 2-4` Printable ASCII version-style text (three characters) (medium; example payloads and canq changes timeline)
- `byte 5` Steps through 0x10-0x14 about once per second; possible counter (low; canq changes 0x44b bus 1 (timeline))
- openpilot relevance: Identification or version text; not used by openpilot.
- open: Sender; whether byte 5 is a counter; whether byte 0 values (02, 0a) are a state.

### 0x454 (bus 1) [ECAN 0x454, no DBC]
- openpilot relevance: none established
- open: Field meanings and sender.

### 0x455 (bus 1) [ECAN_0x455_static]
- openpilot relevance: none known
- open: Whether it changes in other states. Not mentioned in any report.

### 0x465 (bus 1) [ECAN_0x465_wake_shutdown]
- openpilot relevance: none known
- open: The event that triggers the burst (MEDIA_HUD.md:15 and HUD_FINDINGS.md:73 say wake-up, shutdown or one drive). Bytes 0-2 and 6 are not decoded.

### 0x472 (bus 1) [ECAN 0x472 8-byte]
- openpilot relevance: none known
- open: Meaning of the rest of the payload unknown.

### 0x475 (bus 1) [ECAN 0x475, no DBC]
- openpilot relevance: none established
- open: Meaning of byte 0 values and sender.

### 0x476 (bus 1) [ECAN 0x476, no DBC]
- openpilot relevance: none established
- open: Field meanings and sender.

### 0x477 (bus 1) [ECAN 0x477, no DBC]
- openpilot relevance: none established
- open: Meaning of the byte 3 toggle.

### 0x47f (bus 1) HVAC_TOUCH_BUTTONS
- `byte 3 (0xC0 to 0xD0 or 0xC4)` pulses on some events; not aligned with 0x448 (wheel media buttons) (medium; MEDIA_HUD.md:65)
- `DBC bits 8, 12, 20, 22, 24, 26, 28, 40, 44, 48, 52 (big-endian)` AUTO, SYNC, FR/RR_DEFROST, FAN_SPEED_UP/DOWN, AIR_DIRECTION, AC, DRIVER_ONLY, RECIRC, HEAT button flags (DBC names only) (low; dbc HVAC_TOUCH_BUTTONS; not checked on logs)
- openpilot relevance: None known. Could show climate button presses if the mapping is confirmed.
- open: Which button drives the byte-3 pulse. Only about 20 events, so the mapping is weak.

### 0x485 (bus 1) [unnamed 0x485]
- `bytes 0-7` constant over the logs (high; fact varying_bytes empty)
- openpilot relevance: None known.
- open: Purpose; a constant 1 Hz frame could be an ID or heartbeat.

### 0x488 (bus 1) [ECAN 0x488 slow]
- openpilot relevance: none known
- open: Meaning unknown.

### 0x489 (bus 1) [ECAN_0x489_unnamed]
- openpilot relevance: none known
- open: Meaning of the bytes 0 and 1 values.

### 0x48a (bus 1) [ECAN_0x48a_unnamed_16byte]
- openpilot relevance: none known
- open: Meaning of byte 3 (0xA5) and of byte 4 (two values, rare). Not in any report.

### 0x48f (bus 1) [ECAN 0x48f, steering-fault correlate]
- `49:1 (byte 6 bit 1)` Tracks steerFaultTemporary (scan) (medium; scanfast r=+0.959; fact sheet byte 6 values 00/26)
- openpilot relevance: Possible steering-fault status visible on the bus; untested beyond the scan.
- open: Whether it is a steering fault or a generic status; the other varying bytes 0-1 are not mapped.

### 0x496 (bus 1) [ECAN 0x496 slow]
- openpilot relevance: none known
- open: Meaning unknown.

### 0x4a3 (bus 1) [ECAN_0x4a3_unnamed]
- openpilot relevance: none known
- open: What bytes 0-1 carry and what event changes them.

### 0x4a9 (bus 1) [ECAN 0x4a9 wake/shutdown]
- open: Too few frames to decode.

### 0x4ab (bus 1) [ECAN 0x4ab wake/shutdown]
- open: Too few frames to decode.

### 0x4b4 (bus 1) [ECAN 0x4b4 8-byte]
- openpilot relevance: none known
- open: Meaning unknown; byte 0 could be a counter or a checksum.

### 0x4b8 (bus 1) [ECAN 0x4b8-0x4bf mux, 0xff fill]
- openpilot relevance: none established
- open: Mux selector and per-mux fields; sender.

### 0x4b9 (bus 1) [ECAN 0x4b9, 0x4b8-0x4bf mux member]
- openpilot relevance: none established
- open: Mux selector; per-mux fields; sender.

### 0x4ba (bus 1) [unnamed 0x4ba]
- `all 8 bytes` all-0xFF frames appear among normal frames (canq changes, segment 3 at about 2.4 s and 32.4-32.8 s) (medium; canq.py changes 0x4ba --bus 1; MEDIA_HUD.md:15-16)
- `bytes 0-7 (normal frames)` vary; meaning not decoded (low; fact varying_bytes)
- openpilot relevance: None known. The 0xFF frames look like invalid or not-available placeholders, so a consumer should ignore them.
- open: Whether the 0xFF frames are a fill mux or a real state. Which ECU sends it and what the other frames carry.

### 0x4be (bus 1) [unnamed 0x4be]
- `byte 0` 11 values (sample 00, 97, a7); meaning unknown (low; fact varying_bytes and examples)
- `byte 6-7` low-count values (00, 08, ff; 04, 0c, 14, 1c, 40, ff); meaning unknown (low; fact top values)
- openpilot relevance: None known.
- open: Whether it is the 0xFF-fill mux named in MEDIA_HUD.md; the sample is too sparse for a rate or a sender.

### 0x4bf (bus 1) [ECAN_0x4bf_diagnostic_mux]
- openpilot relevance: none known; it is not used by openpilot, and it is a diagnostic-style mux
- open: Which mux page carries the 0x07c6-0x07d0 values, and whether the frame is a response to a diagnostic request. Only the report's description was used.

### 0x4cb (bus 1) [ECAN 0x4cb, sparse]
- openpilot relevance: none established
- open: Meaning; sender.

### 0x4cd (bus 1) [ECAN 0x4cd, sparse]
- openpilot relevance: none established
- open: Meaning; sender.

### 0x4d5 (bus 1) [ECAN_0x4d5_wake_shutdown]
- openpilot relevance: none known
- open: What byte 0 (104 values) and bytes 1-3 carry, and the event that makes the frame appear.

### 0x4d7 (bus 1) [unnamed 0x4d7]
- `bytes 0-7` constant over the logs (high; fact varying_bytes empty)
- openpilot relevance: None known.
- open: Purpose.

### 0x4d8 (bus 1) CLUSTER_INFO (opendbc name)
- `0:1` DISTANCE_UNIT (1 in every sample; km or miles not confirmed) (low; hyundai_canfd.dbc CLUSTER_INFO DISTANCE_UNIT 0|1; example payloads all start 0x7D (bit 0 = 1))
- `byte 7` rarely changing value (4 distinct), not decoded (low; fact sheet varying bytes (byte 7, flip 0.001))
- openpilot relevance: none known for openpilot logic; unit flag might matter for HUD speed units
- open: Whether DISTANCE_UNIT is km or miles, and what byte 7 carries. MEDIA_HUD.md:119 describes cluster-type frames seen only through the gateway.

### 0x4dd (bus 1) [ECAN_0x4dd_unnamed]
- openpilot relevance: none known
- open: Meaning of byte 4 (0x08 vs 0x0C) and the event that changes it.

### 0x4df (bus 1) [unnamed 0x4df]
- `byte 2` 0x08 or 0x0C, rare switch; meaning unknown (low; fact varying_bytes (flip rate 0.00))
- openpilot relevance: None known.
- open: What the 0x08/0x0C switch means and when it happens.

### 0x4e5 (bus 1) [ECAN 0x4e5, sparse]
- openpilot relevance: none established
- open: Meaning; sender; why it appears only in some drives.

### 0x4eb (bus 1) LOCAL_TIME2
- `15:5 (BE)` HOURS, 0-23 in the examples (medium; hyundai_canfd.dbc LOCAL_TIME2; example payloads 815f0a2c -> 11, 819f2104 -> 19)
- `21:6 (BE)` MINUTES (medium; hyundai_canfd.dbc LOCAL_TIME2; example 0x0a -> 10)
- `24:6 (LE)` SECONDS, 60 distinct values changing every frame (medium; hyundai_canfd.dbc LOCAL_TIME2; byte 3 distinct=60, flip rate 1.0)
- openpilot relevance: Clock time for logs and for timestamping; not used for control.
- open: Time zone and source not checked. The fact sheet lists byte 3 as a likely counter, which matches the seconds field.

### 0x4f0 (bus 1) LOCAL_TIME (opendbc name)
- `12:5 (Motorola, byte 1 low 5 bits)` HOURS (DBC name) (low; hyundai_canfd.dbc LOCAL_TIME HOURS 12|5@0+)
- `21:6 (Motorola, byte 2 low 6 bits)` MINUTES (DBC name) (low; hyundai_canfd.dbc LOCAL_TIME MINUTES 21|6@0+; byte 2 has 60 distinct values (fact sheet))
- `31:8 (byte 3)` SECONDS (DBC name), byte 3 takes 60 distinct values, flip rate 1.0 (medium; hyundai_canfd.dbc LOCAL_TIME SECONDS 31|8@0+ (0-59); fact sheet byte 3 (60 distinct, flip 1.0, my check))
- openpilot relevance: A clock source for openpilot if the head unit time is not used. Not used today.
- open: Whether the decoded time matches the car clock, and whether the frame also carries a date. Byte 0 constant in this sample. Byte 1 has 16 values.

### 0x4f1 (bus 1) [ECAN_0x4f1_static]
- openpilot relevance: none known
- open: Whether it changes in other states. Not mentioned in any report.

### 0x4f2 (bus 1) [ECAN 0x4f2 state value]
- openpilot relevance: Possibly an energy or charging state; not confirmed.
- open: The charging guess in MEDIA_HUD.md:104 is not backed by a scan or event check here.

### 0x4f3 (bus 1) [unnamed 0x4f3]
- `byte 4` 0x00, 0x40 or 0xC0; rare switch, meaning unknown (low; fact varying_bytes (flip rate 0.00))
- openpilot relevance: None known.
- open: What triggers the byte-4 switch.

### 0x4fa (bus 1) [ECAN 0x4fa, version string pages]
- `bytes 28-31` Four pages of printable ASCII that cycle; together a version-style string (medium; MEDIA_HUD.md:90, MEDIA_HUD.md:107, MEDIA_HUD.md:119)
- openpilot relevance: Identification only; not used by openpilot.
- open: Which bytes are the page selector (no selector identified in this key); the other varying bytes 3, 6, 8, 10, 11 are not mapped.

### 0x4fe (bus 1) [ECAN 0x4fe static]
- open: None significant.

### 0x500 (bus 1) [unnamed bus-1 0x500]
- `bytes 0-31` constant over the logs (high; fact varying_bytes empty)
- openpilot relevance: None known. Not in the replaced list.
- open: Whether this bus-1 0x500 appears in other cars or modes. Its relation to ACAN 0x500 is unknown.

### 0x51f (bus 1) [static 0x51f]
- openpilot relevance: none (constant)
- open: Sender and purpose.

### 0x570 (bus 1) [static 0x570]
- openpilot relevance: none (constant)
- open: Sender and purpose.

### 0x57a (bus 1) [ECAN 0x57a static]
- open: None significant.

### 0x60d (bus 1) [ECAN_0x60d_audio_state] (1 Hz audio-status-like frame in MEDIA_HUD.md)
- `22 (byte 2 bit 6, 0x40)` active flag: 1 = muted or audio-active (toggled by 0x448 slot-24 presses); also set for the first 2-20 s of some drives (medium; MEDIA_HUD.md:75 table; MEDIA_HUD.md:46 (toggle on 4 of 4 presses))
- `32:3 (byte 4 low 3 bits)` audio mode-type value (0 or 5), long episodes only (low; MEDIA_HUD.md:76 (two long episodes, moving))
- `bytes 0-1, 3, 5-7` constant in every sample (high; fact sheet (only bytes 2 and 4 vary))
- openpilot relevance: Only the mute-type flag and one extra mode are visible on ECAN, so openpilot could at most read muted or not muted (MEDIA_HUD.md:78).
- open: The meaning of bit 22 and the 32:3 mode value. Volume level, track and play state are not visible (MEDIA_HUD.md:78-79).

### 0x730 (bus 1) [UDS request to ADAS 0x730]
- `byte 0` ISO-TP single-frame length 3 (medium; example payloads 0322f187..., 0322f1b0...)
- `byte 1` service 0x22 ReadDataByIdentifier (also 0x10 session control at STATIC_STARTUP.md:135) (medium; example payloads; STATIC_STARTUP.md:135)
- `bytes 2-3` data identifier F1 87 or F1 B0 in the examples (low; example payloads; identifier meanings not checked)
- openpilot relevance: Firmware or part-number queries at startup. Not used in control. Relevant only to the diagnostic workflow.
- open: Which identifiers mean what; whether the request is sent by openpilot or by another tool on this bus.

### 0x738 (bus 1) [UDS response from ADAS 0x738]
- `byte 0` ISO-TP length (2 or 4 in the examples) (medium; example payloads 026803aa..., 0462f1b001...)
- `byte 1` positive-response SID (0x68 = reply to 0x28, 0x62 = reply to 0x22) (medium; example payloads; UDS convention (SID + 0x40))
- openpilot relevance: Diagnostic reply only; no control role.
- open: Data identifiers in the replies are not decoded here.

### 0x791 (bus 1) [UDS_0x791_request]
- `byte 0` ISO-TP single-frame length 3 (medium; example payload 0322f18755555555 (my check, ISO-TP reading))
- `bytes 1-3` UDS service 0x22, DID 0xF187; rest 0x55 padding (medium; example payload; MEDIA_HUD.md:14 (openpilot F187 reads))
- openpilot relevance: Diagnostic traffic: openpilot's own fingerprint reads use this kind of request (MEDIA_HUD.md:14). Not a control frame.
- open: Whether this request is openpilot's or another tester's. The response address is not in this key.

### 0x7b3 (bus 1) [UDS request 0x7b3]
- `byte 1-3` ReadDataByIdentifier 0x22 with identifier F1 87 or F1 B0 in the examples (low; example payloads)
- openpilot relevance: Diagnostic request to a second ECU address; no control role.
- open: Which ECU answers; the 0x7B3 identity is not confirmed beyond the address pattern.

### 0x7b7 (bus 1) [UDS 0x7B7 request (19 02 0D)]
- `bytes 0-3` ISO-TP single frame, length 3; UDS 0x19 02 0D (DTC by status mask, mask 0x0D) (high; STATIC_STARTUP.md:86 (payload); service meaning is the standard UDS convention, not checked on this log)
- `bytes 4-7` 0x55 padding (high; fact example payloads)
- openpilot relevance: None. Diagnostic traffic that is not openpilot (per the report). openpilot’s own reads are F187/F1B0/F1B1 on 0x730 (MEDIA_HUD.md:14).
- open: MEDIA_HUD.md:14 lists a 0x19 DTC read on 0x7xx among the UDS queries and does not say who sends it; STATIC_STARTUP.md:86 says it is not openpilot. The response frame is 0x7D8 (see that key).

### 0x7bb (bus 1) [UDS response 0x7bb]
- `byte 1` positive-response SID 0x62 (reply to 0x22) (medium; example payloads 0462f1b001..., 100d62f187...)
- openpilot relevance: Diagnostic reply only.
- open: Identity of the replying ECU and the identifier content.

### 0x7bf (bus 1) [UDS_0x7bf_response]
- `byte 0` ISO-TP single-frame length 3 (medium; example payload 03590289aaaaaaaa (my check))
- `bytes 1-3` UDS positive response 0x59 to service 0x19, subfunction 0x02 (low; example payload; MEDIA_HUD.md:14 (0x19 DTC read on 0x7xx))
- openpilot relevance: Diagnostic response only. Not a control frame.
- open: Which ECU answers, and the DTC status byte value. Not decoded further.

### 0x7c4 (bus 1) [UDS/ISO-TP traffic, 0x7c4]
- `byte 0` ISO-TP PCI: 0x03 single frame, 0x30 flow control (medium; example payloads 0322f18755555555, 3000005555555555)
- `byte 1-2` UDS service 0x22 (read data by identifier) and DID high byte 0xF1 (medium; example payloads)
- openpilot relevance: Diagnostic only; not used by openpilot.
- open: Which ECU answers 0x7C4 and which DIDs are read; direction of each frame.

### 0x7cc (bus 1) [UDS response, 0x7cc]
- openpilot relevance: Diagnostic only; not used by openpilot.
- open: Which ECU sends it; scan flag on all bytes conflicts with the ISO-TP structure and should be checked by a person.

### 0x7d0 (bus 1) [UDS_0x7d0_dtc_request]
- `bytes 1-3` UDS service 0x19, subfunction 0x02, status mask 0x0D (high; example payload 0319020d55555555; STATIC_STARTUP.md:86)
- openpilot relevance: Diagnostic only; openpilot does not send it. It explains the DTC responses seen on the ADAS ECU.
- open: The response address for 0x7d0 is not in this key. The report says the answer carries DTCs 0x68B086 and 0x68AA87 (STATIC_STARTUP.md:86).

### 0x7d8 (bus 1) [UDS 0x7D8 response (59 02 ...)]
- `byte 0` ISO-TP length (0x03 or 0x07) (high; fact example payloads)
- `byte 1 = 0x59` 0x19 + 0x40, UDS positive response to service 0x19 (checked by arithmetic, standard convention) (medium; fact example payloads; convention)
- `byte 3 = 0x89` availability or status mask in the report (0x89 = active plus warning lamp) (medium; STATIC_STARTUP.md:88)
- `bytes 4-6 (example 56 0c 87)` DTC in the example is 0x560C87; the report names DTCs 0x68B086 and 0x68AA87, so the example does not match the report (low; fact example payloads vs STATIC_STARTUP.md:87)
- `byte 7 = 0x08` status 0x08 (confirmed, lamp off) per the report (medium; STATIC_STARTUP.md:88)
- openpilot relevance: None. Diagnostic response only. Its DTCs are the ADAS fault codes the report discusses.
- open: Exact responding ECU. The DTC in the example (0x560C87) does not match the two DTCs the report names. Only seven frames in this sample, so the full response is not seen.

### 0x100 (bus 2) [ACCELERATOR_BRAKE_ALT? length mismatch]
- `32:1 LE` BRAKE_PRESSED (byte 4 bit 0) (medium; hyundai_canfd.dbc ACCELERATOR_BRAKE_ALT SG BRAKE_PRESSED 32|1; not checked against data)
- `176:1 LE` ACCELERATOR_PEDAL_PRESSED (byte 22 bit 0) (medium; hyundai_canfd.dbc ACCELERATOR_BRAKE_ALT SG ACCELERATOR_PEDAL_PRESSED 176|1; not checked)
- `0:24 integrity` Bytes 0-2 integrity. Not analysed. (high; fact likely_crc_counter_bytes [0,1,2])
- openpilot relevance: Driver brake and accelerator-pedal state. Possible input for override checks, unverified.
- open: Whether this bus 2 copy shows the same gear byte 16 as ACAN 0x100 (LONG_COMMANDS.md:114); whether the brake bit matches the brake-lamp signal.

### 0x110 (bus 2) LKAS_ALT
- `82:14 LE signed` ADAS_StrAnglReqVal, 0.1 deg per bit; bytes 10-11 are where the varying bytes sit (medium; hyundai_canfd.dbc LKAS_ALT SG ADAS_StrAnglReqVal 82|14; fact varying bytes 10 and 11; STATIC_STARTUP.md:94)
- `41:11 LE` StrTqReqVal, steering torque request, offset -1024; near constant in this log (low; hyundai_canfd.dbc LKAS_ALT 41|11; fact shows bytes 5 to 6 near constant)
- `24:3 LE` LKA_OptUsmSta (byte 3); byte 3 is constant in this log (low; hyundai_canfd.dbc LKAS_ALT 24|3; fact varying_bytes)
- `38:3 LE` LKA_SysIndReq (byte 4); constant in this log (low; hyundai_canfd.dbc LKAS_ALT 38|3; fact varying_bytes)
- `0:24 integrity` Bytes 0-2 integrity. Not analysed. (high; fact likely_crc_counter_bytes [0,1,2])
- openpilot relevance: Angle request and wheel-angle mirror; relevant to lateral control and to the spoof that STATIC_STARTUP.md describes.
- open: Which copy openpilot spoofs (bus 128 or a different bus) is not in this key. The 0x110 meaning of the flags when engaged is not shown.

### 0x165 (bus 2) [SPAS1? length mismatch]
- `byte 3 (probable)` fault-linked state; value 0x02 normal, 0x1B during the fault (low; STATIC_STARTUP.md:17; example payloads show byte 3 = 0x02 and the field has 2 values)
- openpilot relevance: A camera-side fault indicator; openpilot already uses the SPAS1 name in opendbc.
- open: The byte is inferred from the example value 0x02; the report does not name the byte.

### 0x230 (bus 2) [camera-side 0x230, no DBC]
- openpilot relevance: none established
- open: Field meanings and sender; byte 6 flips often (0.83) and is the best starting point.

### 0x235 (bus 2) [camera-side 0x235 32-byte block]
- openpilot relevance: Unknown; could be lane or object data.
- open: No DBC name for this Hyundai ID, no report mention.

### 0x236 (bus 2) [CAM_BUS_0x236_unnamed]
- openpilot relevance: none known; camera-side frames are the ones openpilot spoofs for some addresses (0x110, 0x362)
- open: Which camera function this is and what its data bytes mean.

### 0x237 (bus 2) [unnamed camera-side 0x237]
- `bytes 0-2` integrity field (CRC16 + counter on a >8-byte CAN-FD frame); not analysed (high; fact likely_crc_counter_bytes)
- `bytes 3-23` vary (flip rates 0.08-0.60); byte 3 takes 0x00, 0x09, 0x23, 0x24, 0x28; meaning not decoded (low; fact varying_bytes and examples)
- openpilot relevance: None known. Not in the replaced list.
- open: Whether this is the camera-side copy of an ACAN 0x23x frame, and what the constant block is.

### 0x238 (bus 2) [unnamed camera-side 0x238]
- `bytes 0-2` integrity field (CRC16 + counter on a >8-byte CAN-FD frame); not analysed (high; fact likely_crc_counter_bytes)
- `bytes 3-23` vary (flip rates 0.08-0.50); byte 3 takes 0x00, 0x09, 0x23, 0x24, 0x28; meaning not decoded (low; fact varying_bytes and examples)
- openpilot relevance: None known.
- open: As for 0x237: relation to the ACAN 0x23x family.

### 0x239 (bus 2) [CAM_BUS_0x239_unnamed]
- openpilot relevance: none known
- open: Which camera function this is and what the changing bytes mean.

### 0x23a (bus 2) [camera-side 0x23a 32-byte block]
- openpilot relevance: Unknown.
- open: No DBC name, no report mention.

### 0x23b (bus 2) [camera-side 0x23b, no DBC]
- openpilot relevance: none established
- open: Field meanings; sender; whether the shared constant tail is a common header.

### 0x23c (bus 2) [camera-side 0x23c, no DBC]
- openpilot relevance: none established
- open: Field meanings.

### 0x23d (bus 2) [camera-side 0x23d 32-byte block]
- openpilot relevance: Unknown.
- open: No DBC name for the Hyundai ID here; the gwm_haval 0x23d name is a different car.

### 0x23e (bus 2) [CAM_BUS_0x23e_unnamed]
- openpilot relevance: none known
- open: Which camera function it is, and the meaning of bytes 3-23.

### 0x23f (bus 2) [unnamed camera-side 0x23f]
- `bytes 0-2` integrity field (CRC16 + counter on a >8-byte CAN-FD frame); not analysed (high; fact likely_crc_counter_bytes)
- `byte 3` 0x00 or 0x23; meaning unknown (low; fact top values)
- `bytes 4-23` change in rare steps (flip rate about 0.01); meaning unknown (low; fact varying_bytes)
- openpilot relevance: None known.
- open: What the rare steps are.

### 0x240 (bus 2) RADAR_0x240 (opendbc name, 16-byte FRONT_RADAR entry; this frame is 32 bytes)
- openpilot relevance: none known; the name does not match the frame length, so no decode is used
- open: Real layout of this 32-byte frame; which of the two radar sources sends it.

### 0x241 (bus 2) [camera-side 0x241 32-byte slow block]
- openpilot relevance: Unknown; mostly stable content.
- open: The 0x241 DBC name in other platforms is not this car.

### 0x242 (bus 2) [camera-side 0x242, no DBC]
- openpilot relevance: none established
- open: Which rare changes match driving or fault events.

### 0x243 (bus 2) [camera-side 0x243 near-static]
- openpilot relevance: none known
- open: Could be a configuration or calibration frame; no evidence.

### 0x244 (bus 2) [camera-side 0x244, no DBC]
- openpilot relevance: none established
- open: Which rare changes match any event.

### 0x245 (bus 2) [unnamed camera-side 0x245]
- `bytes 0-2` integrity field (CRC16 + counter on a >8-byte CAN-FD frame); not analysed (high; fact likely_crc_counter_bytes)
- `bytes 3-31` constant over the logs (high; fact varying_bytes empty apart from bytes 0-2)
- openpilot relevance: None known.
- open: Purpose of the constant block.

### 0x246 (bus 2) [unnamed camera-side 0x246]
- `bytes 0-2` integrity field (CRC16 + counter on a >8-byte CAN-FD frame); not analysed (high; fact likely_crc_counter_bytes)
- `bytes 3-31` constant over the logs (high; fact varying_bytes empty apart from bytes 0-2)
- openpilot relevance: None known.
- open: Purpose of the constant block.

### 0x247 (bus 2) [CAM_BUS_0x247_static]
- openpilot relevance: none known
- open: Whether the constant payload differs in other camera states. Not mentioned in any report.

### 0x248 (bus 2) [camera-side 0x248 static]
- open: None significant.

### 0x360 (bus 2) [unnamed 0x360 (bus-2 copy)]
- `byte 14 (bits 112-119)` mirror of 0x2B4 bits 32-39 per the report; constant on bus 2 here, so unverified for this key (low; MEDIA_HUD.md:65 (bus-1 context); fact varying_bytes)
- `byte 4` 0x09 to 0x0C (4 values); meaning unknown (low; fact top values)
- `bytes 18, 22, 26, 30` small value sets (0x01-0x03, 0x0f-0x20); meaning unknown (low; fact top values)
- `bytes 0-2` integrity field (CRC16 + counter on a >8-byte CAN-FD frame); not analysed (high; fact likely_crc_counter_bytes)
- openpilot relevance: None known.
- open: Confirm which bus carries the 0x360 state the report describes (bus 1 per context). This bus-2 copy looks different.

### 0x361 (bus 2) [camera-side 0x361, no DBC]
- openpilot relevance: none established
- open: Field meanings; the relation to the bus 0 0x361 is unknown.

### 0x362 (bus 2) CAM_0x362
- `56:2 (LE)` LEFT_LANE_LINE, left lane-line type (low; hyundai_canfd.dbc CAM_0x362 (not checked against data))
- `60:2 (LE)` RIGHT_LANE_LINE, right lane-line type (low; hyundai_canfd.dbc CAM_0x362 (not checked against data))
- openpilot relevance: Lane-line information from the camera; openpilot emulated it in one build (STATIC_STARTUP.md:93).
- open: The DBC gives 34 signals but only the two lane-line types are named; no byte separates the fault segments (STATIC_STARTUP.md:99).

### 0x363 (bus 2) [camera-side 0x363 32-byte]
- openpilot relevance: Unknown.
- open: The palisade_2023 DBC has RADAR_0x363 with FCA_ESA at bit 8, but that is a different model file and is not confirmed for this car.

### 0x364 (bus 2) [CAM_BUS_0x364_unnamed]
- openpilot relevance: none known
- open: Sender and what the varying bytes carry.

### 0x365 (bus 2) [camera-side 0x365, static content]
- openpilot relevance: none (no content)
- open: Sender and purpose of the constant body.

### 0x366 (bus 2) [camera-side 0x366, static content]
- openpilot relevance: none (no content)
- open: Sender and purpose of the constant body.

### 0x380 (bus 2) ADAS_0x380
- `83:1 (LE, byte 10 bit 3)` STOP_SIGN per the DBC; plausible because cluster 0x162 shows SIGNS=8 for a stop sign (low; hyundai_canfd.dbc ADAS_0x380; HUD_FINDINGS.md:33 (0x162 SIGNS=8 = STOP))
- openpilot relevance: Stop-sign detection from the camera; potentially useful for longitudinal planning.
- open: Bit 83 not checked against a stop-sign event; byte 10 has 12 values so other bits may matter.

### 0x395 (bus 2) [STATUS_0x395] (README status frame, sender not attributed)
- openpilot relevance: README.md:32 asks whether the 0x395 status frame survives the handover; not checked here.
- open: Sender, meaning of bytes 6, 8, 9, 10 and 11.

### 0x3a0 (bus 2) [camera-side 0x3a0, no DBC]
- openpilot relevance: none established
- open: Sender, field meanings, and whether this is the same status content as the bus 0 copy.

### 0x3a5 (bus 2) RADAR_TRACK_3a5
- `bytes 0-2` integrity field (CRC16 + counter on a >8-byte CAN-FD frame); not analysed (high; fact likely_crc_counter_bytes)
- `54:3 (DBC Motorola)` STATE, track state 0-7 (DBC name only) (low; hyundai_mrr35_radar.dbc BO_ block)
- `63:12 (LE, unsigned)` LONG_DIST, longitudinal distance, scale 0.05 m (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- `76:12 (LE, signed)` LAT_DIST, lateral distance, scale 0.05 m (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- `88:14 (LE, signed)` REL_SPEED, relative speed, scale 0.01 (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- `104:13 (LE, signed)` LAT_DIST_ACCEL, scale 1 (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- `118:10 (LE, signed)` REL_ACCEL, relative acceleration, scale 0.02 (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- openpilot relevance: Would give track data if decoded; this is the bus-2 copy. opendbc does not use it.
- open: Fact sheet puts this bus-2 copy at 12.5 Hz, while README.md:20 gives the radar tracks at 20 Hz on bus 0. README.md:24 says 0x3A5 x32 is on bus 0. Why the bus-2 copy is slower is unknown (README.md:46-48 says bus-2 copies can be relay pass-through in ELM327 mode). Layout unverified on logs.

### 0x3a6 (bus 2) RADAR_TRACK_934
- `63:12 (LE, DBC @1)` LONG_DIST, longitudinal distance, 0.05 m per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `76:12 (LE signed)` LAT_DIST, lateral distance, 0.05 m per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `88:14 (LE signed)` REL_SPEED, relative speed, 0.01 m/s per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `104:13 (LE signed)` LAT_DIST_ACCEL, lateral acceleration term, 1 per count (low; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `118:10 (LE signed)` REL_ACCEL, relative acceleration, 0.02 per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `54:3 (DBC big-endian start 54)` STATE, track state (low; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- openpilot relevance: Object track (distance, relative speed, accel) if openpilot reads the camera-side copy; opendbc does not use this DBC.
- open: Slot-to-object mapping and NEW_SIGNAL_* bits are unnamed; the bus-2 copy runs at about 12.5 Hz while the bus-0 copies run at about 20 Hz.

### 0x3a7 (bus 2) RADAR_TRACK_3a7
- `0:16 and 16:8` Integrity: DBC CHECKSUM (0|16) and COUNTER (16|8). Not analysed. (high; hyundai_mrr35_radar.dbc:130-131)
- `63:12 LE` LONG_DIST, longitudinal distance to track, unsigned, 0.05 m/bit (medium; hyundai_mrr35_radar.dbc:140 (same layout in all 32 RADAR_TRACK messages); spot-decode of one bus 0 0x3a8 sample gives 34.6 m)
- `76:12 LE signed` LAT_DIST, lateral distance, signed, 0.05 m/bit (medium; hyundai_mrr35_radar.dbc:141; spot-decode 11.85 m on the same sample)
- `88:14 LE signed` REL_SPEED, relative speed, signed, 0.01 m/s per bit (medium; hyundai_mrr35_radar.dbc:142; spot-decode -25.8 m/s on the same sample)
- `54:3 (big-endian in DBC)` STATE, track state (value set not mapped) (low; hyundai_mrr35_radar.dbc:138)
- `104:13 LE signed and 118:10 LE signed` LAT_DIST_ACCEL and REL_ACCEL (0.02 m/s2 per bit), DBC names only (low; hyundai_mrr35_radar.dbc:144-145)
- openpilot relevance: Front-radar track source, one per track slot; README.md:32 lists these tracks as something to confirm survives. Possible object input for longitudinal and lead logic, not validated here.
- open: Track slot ID, lane and the NEW_SIGNAL fields are unnamed. The layout needs a scan against a known lead vehicle before use.

### 0x3a8 (bus 2) RADAR_TRACK_3a8
- `0:16 and 16:8` Integrity: DBC CHECKSUM (0|16) and COUNTER (16|8). Not analysed. (high; hyundai_mrr35_radar.dbc:130-131)
- `63:12 LE` LONG_DIST, longitudinal distance to track, unsigned, 0.05 m/bit (medium; hyundai_mrr35_radar.dbc:140 (same layout in all 32 RADAR_TRACK messages); spot-decode of one bus 0 0x3a8 sample gives 34.6 m)
- `76:12 LE signed` LAT_DIST, lateral distance, signed, 0.05 m/bit (medium; hyundai_mrr35_radar.dbc:141; spot-decode 11.85 m on the same sample)
- `88:14 LE signed` REL_SPEED, relative speed, signed, 0.01 m/s per bit (medium; hyundai_mrr35_radar.dbc:142; spot-decode -25.8 m/s on the same sample)
- `54:3 (big-endian in DBC)` STATE, track state (value set not mapped) (low; hyundai_mrr35_radar.dbc:138)
- `104:13 LE signed and 118:10 LE signed` LAT_DIST_ACCEL and REL_ACCEL (0.02 m/s2 per bit), DBC names only (low; hyundai_mrr35_radar.dbc:144-145)
- openpilot relevance: Front-radar track source, one per track slot; README.md:32 lists these tracks as something to confirm survives. Possible object input for longitudinal and lead logic, not validated here.
- open: Track slot ID, lane and the NEW_SIGNAL fields are unnamed. The layout needs a scan against a known lead vehicle before use.

### 0x3a9 (bus 2) RADAR_TRACK_937
- `63:12 (LE, DBC @1)` LONG_DIST, longitudinal distance, 0.05 m per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `76:12 (LE signed)` LAT_DIST, lateral distance, 0.05 m per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `88:14 (LE signed)` REL_SPEED, relative speed, 0.01 m/s per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `104:13 (LE signed)` LAT_DIST_ACCEL, lateral acceleration term, 1 per count (low; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `118:10 (LE signed)` REL_ACCEL, relative acceleration, 0.02 per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `54:3 (DBC big-endian start 54)` STATE, track state (low; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- openpilot relevance: Object track (distance, relative speed, accel) if openpilot reads the camera-side copy; opendbc does not use this DBC.
- open: Slot-to-object mapping and NEW_SIGNAL_* bits are unnamed; the bus-2 copy runs at about 12.5 Hz while the bus-0 copies run at about 20 Hz.

### 0x3aa (bus 2) RADAR_TRACK_3aa (MRR35 track template)
- `0:16 and 16:8` integrity, not analysed (high; hyundai_mrr35_radar.dbc RADAR_TRACK_3aa template)
- `54:3` STATE (track state) (low; hyundai_mrr35_radar.dbc RADAR_TRACK_3aa STATE 54|3; not verified on bus 2)
- `63:12 unsigned` LONG_DIST, 0.05 m (low; hyundai_mrr35_radar.dbc RADAR_TRACK_3aa 63|12)
- `88:14 signed` REL_SPEED, 0.01 units (low; hyundai_mrr35_radar.dbc RADAR_TRACK_3aa 88|14)
- openpilot relevance: Possible second radar-track source. Not used by openpilot.
- open: Whether the bus 2 track is the same radar as the ACAN track, and whether its layout matches the DBC.

### 0x3ab (bus 2) RADAR_TRACK_3ab
- `bytes 0-2` integrity field (CRC16 + counter on a >8-byte CAN-FD frame); not analysed (high; fact likely_crc_counter_bytes)
- `54:3 (DBC Motorola)` STATE, track state 0-7 (DBC name only) (low; hyundai_mrr35_radar.dbc BO_ block)
- `63:12 (LE, unsigned)` LONG_DIST, longitudinal distance, scale 0.05 m (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- `76:12 (LE, signed)` LAT_DIST, lateral distance, scale 0.05 m (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- `88:14 (LE, signed)` REL_SPEED, relative speed, scale 0.01 (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- `104:13 (LE, signed)` LAT_DIST_ACCEL, scale 1 (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- `118:10 (LE, signed)` REL_ACCEL, relative acceleration, scale 0.02 (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- openpilot relevance: Would give track data if decoded; this is the bus-2 copy. opendbc does not use it.
- open: Bus-2 copy at 12.5 Hz versus 20 Hz on bus 0 (README.md:20). Layout unverified on logs.

### 0x3ac (bus 2) RADAR_TRACK_3ac
- `bytes 0-2` integrity field (CRC16 + counter on a >8-byte CAN-FD frame); not analysed (high; fact likely_crc_counter_bytes)
- `54:3 (DBC Motorola)` STATE, track state 0-7 (DBC name only) (low; hyundai_mrr35_radar.dbc BO_ block)
- `63:12 (LE, unsigned)` LONG_DIST, longitudinal distance, scale 0.05 m (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- `76:12 (LE, signed)` LAT_DIST, lateral distance, scale 0.05 m (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- `88:14 (LE, signed)` REL_SPEED, relative speed, scale 0.01 (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- `104:13 (LE, signed)` LAT_DIST_ACCEL, scale 1 (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- `118:10 (LE, signed)` REL_ACCEL, relative acceleration, scale 0.02 (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- openpilot relevance: Would give track data if decoded; this is the bus-2 copy. opendbc does not use it.
- open: Bus-2 copy at 12.5 Hz versus 20 Hz on bus 0 (README.md:20). Layout unverified on logs.

### 0x3ad (bus 2) RADAR_TRACK_3ad (MRR35 track template)
- `0:16 and 16:8` integrity, not analysed (high; hyundai_mrr35_radar.dbc RADAR_TRACK_3ad template)
- `54:3, 63:12, 88:14` STATE, LONG_DIST and REL_SPEED under the DBC template (low; hyundai_mrr35_radar.dbc RADAR_TRACK_3ad (same offsets as 3a5))
- openpilot relevance: Possible second radar-track source. Not used by openpilot.
- open: Whether the bus 2 track matches the DBC layout; sender not established.

### 0x3ae (bus 2) RADAR_TRACK_942
- `63:12 (LE, DBC @1)` LONG_DIST, longitudinal distance, 0.05 m per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `76:12 (LE signed)` LAT_DIST, lateral distance, 0.05 m per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `88:14 (LE signed)` REL_SPEED, relative speed, 0.01 m/s per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `104:13 (LE signed)` LAT_DIST_ACCEL, lateral acceleration term, 1 per count (low; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `118:10 (LE signed)` REL_ACCEL, relative acceleration, 0.02 per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `54:3 (DBC big-endian start 54)` STATE, track state (low; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- openpilot relevance: Object track (distance, relative speed, accel) if openpilot reads the camera-side copy; opendbc does not use this DBC.
- open: Slot-to-object mapping and NEW_SIGNAL_* bits are unnamed; the bus-2 copy runs at about 12.5 Hz while the bus-0 copies run at about 20 Hz.

### 0x3af (bus 2) RADAR_TRACK_3af
- `0:16 and 16:8` Integrity: DBC CHECKSUM (0|16) and COUNTER (16|8). Not analysed. (high; hyundai_mrr35_radar.dbc:130-131)
- `63:12 LE` LONG_DIST, longitudinal distance to track, unsigned, 0.05 m/bit (medium; hyundai_mrr35_radar.dbc:140 (same layout in all 32 RADAR_TRACK messages); spot-decode of one bus 0 0x3a8 sample gives 34.6 m)
- `76:12 LE signed` LAT_DIST, lateral distance, signed, 0.05 m/bit (medium; hyundai_mrr35_radar.dbc:141; spot-decode 11.85 m on the same sample)
- `88:14 LE signed` REL_SPEED, relative speed, signed, 0.01 m/s per bit (medium; hyundai_mrr35_radar.dbc:142; spot-decode -25.8 m/s on the same sample)
- `54:3 (big-endian in DBC)` STATE, track state (value set not mapped) (low; hyundai_mrr35_radar.dbc:138)
- `104:13 LE signed and 118:10 LE signed` LAT_DIST_ACCEL and REL_ACCEL (0.02 m/s2 per bit), DBC names only (low; hyundai_mrr35_radar.dbc:144-145)
- openpilot relevance: Front-radar track source, one per track slot; README.md:32 lists these tracks as something to confirm survives. Possible object input for longitudinal and lead logic, not validated here.
- open: Track slot ID, lane and the NEW_SIGNAL fields are unnamed. The layout needs a scan against a known lead vehicle before use.

### 0x3b0 (bus 2) RADAR_TRACK_3b0
- `0:16 and 16:8` Integrity: DBC CHECKSUM (0|16) and COUNTER (16|8). Not analysed. (high; hyundai_mrr35_radar.dbc:130-131)
- `63:12 LE` LONG_DIST, longitudinal distance to track, unsigned, 0.05 m/bit (medium; hyundai_mrr35_radar.dbc:140 (same layout in all 32 RADAR_TRACK messages); spot-decode of one bus 0 0x3a8 sample gives 34.6 m)
- `76:12 LE signed` LAT_DIST, lateral distance, signed, 0.05 m/bit (medium; hyundai_mrr35_radar.dbc:141; spot-decode 11.85 m on the same sample)
- `88:14 LE signed` REL_SPEED, relative speed, signed, 0.01 m/s per bit (medium; hyundai_mrr35_radar.dbc:142; spot-decode -25.8 m/s on the same sample)
- `54:3 (big-endian in DBC)` STATE, track state (value set not mapped) (low; hyundai_mrr35_radar.dbc:138)
- `104:13 LE signed and 118:10 LE signed` LAT_DIST_ACCEL and REL_ACCEL (0.02 m/s2 per bit), DBC names only (low; hyundai_mrr35_radar.dbc:144-145)
- openpilot relevance: Front-radar track source, one per track slot; README.md:32 lists these tracks as something to confirm survives. Possible object input for longitudinal and lead logic, not validated here.
- open: Track slot ID, lane and the NEW_SIGNAL fields are unnamed. The layout needs a scan against a known lead vehicle before use.

### 0x3b1 (bus 2) RADAR_TRACK_945
- `63:12 (LE, DBC @1)` LONG_DIST, longitudinal distance, 0.05 m per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `76:12 (LE signed)` LAT_DIST, lateral distance, 0.05 m per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `88:14 (LE signed)` REL_SPEED, relative speed, 0.01 m/s per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `104:13 (LE signed)` LAT_DIST_ACCEL, lateral acceleration term, 1 per count (low; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `118:10 (LE signed)` REL_ACCEL, relative acceleration, 0.02 per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `54:3 (DBC big-endian start 54)` STATE, track state (low; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- openpilot relevance: Object track (distance, relative speed, accel) if openpilot reads the camera-side copy; opendbc does not use this DBC.
- open: Slot-to-object mapping and NEW_SIGNAL_* bits are unnamed; the bus-2 copy runs at about 12.5 Hz while the bus-0 copies run at about 20 Hz.

### 0x3b2 (bus 2) RADAR_TRACK_3b2 (MRR35 track template)
- `0:16 and 16:8` integrity, not analysed (high; hyundai_mrr35_radar.dbc RADAR_TRACK_3b2 template)
- `54:3, 63:12, 88:14` STATE, LONG_DIST and REL_SPEED under the DBC template (low; hyundai_mrr35_radar.dbc RADAR_TRACK_3b2 (same offsets as 3a5))
- openpilot relevance: Possible second radar-track source. Not used by openpilot.
- open: Whether the bus 2 track matches the DBC layout; sender not established.

### 0x3b3 (bus 2) RADAR_TRACK_3b3
- `bytes 0-2` integrity field (CRC16 + counter on a >8-byte CAN-FD frame); not analysed (high; fact likely_crc_counter_bytes)
- `54:3 (DBC Motorola)` STATE, track state 0-7 (DBC name only) (low; hyundai_mrr35_radar.dbc BO_ block)
- `63:12 (LE, unsigned)` LONG_DIST, longitudinal distance, scale 0.05 m (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- `76:12 (LE, signed)` LAT_DIST, lateral distance, scale 0.05 m (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- `88:14 (LE, signed)` REL_SPEED, relative speed, scale 0.01 (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- `104:13 (LE, signed)` LAT_DIST_ACCEL, scale 1 (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- `118:10 (LE, signed)` REL_ACCEL, relative acceleration, scale 0.02 (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- openpilot relevance: Would give track data if decoded; this is the bus-2 copy. opendbc does not use it.
- open: Bus-2 copy at 12.5 Hz versus 20 Hz on bus 0 (README.md:20). Layout unverified on logs.

### 0x3b4 (bus 2) RADAR_TRACK_3b4
- `bytes 0-2` integrity field (CRC16 + counter on a >8-byte CAN-FD frame); not analysed (high; fact likely_crc_counter_bytes)
- `54:3 (DBC Motorola)` STATE, track state 0-7 (DBC name only) (low; hyundai_mrr35_radar.dbc BO_ block)
- `63:12 (LE, unsigned)` LONG_DIST, longitudinal distance, scale 0.05 m (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- `76:12 (LE, signed)` LAT_DIST, lateral distance, scale 0.05 m (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- `88:14 (LE, signed)` REL_SPEED, relative speed, scale 0.01 (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- `104:13 (LE, signed)` LAT_DIST_ACCEL, scale 1 (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- `118:10 (LE, signed)` REL_ACCEL, relative acceleration, scale 0.02 (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- openpilot relevance: Would give track data if decoded; this is the bus-2 copy. opendbc does not use it.
- open: Bus-2 copy at 12.5 Hz versus 20 Hz on bus 0 (README.md:20). Layout unverified on logs.

### 0x3b5 (bus 2) RADAR_TRACK_3b5
- `0:16 and 16:8` Integrity: DBC CHECKSUM (0|16) and COUNTER (16|8). Not analysed. (high; hyundai_mrr35_radar.dbc:130-131)
- `63:12 LE` LONG_DIST, longitudinal distance to track, unsigned, 0.05 m/bit (medium; hyundai_mrr35_radar.dbc:140 (same layout in all 32 RADAR_TRACK messages); spot-decode of one bus 0 0x3a8 sample gives 34.6 m)
- `76:12 LE signed` LAT_DIST, lateral distance, signed, 0.05 m/bit (medium; hyundai_mrr35_radar.dbc:141; spot-decode 11.85 m on the same sample)
- `88:14 LE signed` REL_SPEED, relative speed, signed, 0.01 m/s per bit (medium; hyundai_mrr35_radar.dbc:142; spot-decode -25.8 m/s on the same sample)
- `54:3 (big-endian in DBC)` STATE, track state (value set not mapped) (low; hyundai_mrr35_radar.dbc:138)
- `104:13 LE signed and 118:10 LE signed` LAT_DIST_ACCEL and REL_ACCEL (0.02 m/s2 per bit), DBC names only (low; hyundai_mrr35_radar.dbc:144-145)
- openpilot relevance: Front-radar track source, one per track slot; README.md:32 lists these tracks as something to confirm survives. Possible object input for longitudinal and lead logic, not validated here.
- open: Track slot ID, lane and the NEW_SIGNAL fields are unnamed. The layout needs a scan against a known lead vehicle before use.

### 0x3b6 (bus 2) RADAR_TRACK_3b6 (MRR35 track template)
- `0:16 and 16:8` integrity, not analysed (high; hyundai_mrr35_radar.dbc RADAR_TRACK_3b6 template)
- `54:3, 63:12, 88:14` STATE, LONG_DIST and REL_SPEED under the DBC template (low; hyundai_mrr35_radar.dbc RADAR_TRACK_3b6 (same offsets as 3a5))
- openpilot relevance: Possible second radar-track source. Not used by openpilot.
- open: Whether the bus 2 track matches the DBC layout; sender not established.

### 0x3b7 (bus 2) RADAR_TRACK_951
- `63:12 (LE, DBC @1)` LONG_DIST, longitudinal distance, 0.05 m per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `76:12 (LE signed)` LAT_DIST, lateral distance, 0.05 m per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `88:14 (LE signed)` REL_SPEED, relative speed, 0.01 m/s per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `104:13 (LE signed)` LAT_DIST_ACCEL, lateral acceleration term, 1 per count (low; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `118:10 (LE signed)` REL_ACCEL, relative acceleration, 0.02 per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `54:3 (DBC big-endian start 54)` STATE, track state (low; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- openpilot relevance: Object track (distance, relative speed, accel) if openpilot reads the camera-side copy; opendbc does not use this DBC.
- open: Slot-to-object mapping and NEW_SIGNAL_* bits are unnamed; the bus-2 copy runs at about 12.5 Hz while the bus-0 copies run at about 20 Hz.

### 0x3b8 (bus 2) RADAR_TRACK_3b8
- `0:16 and 16:8` Integrity: DBC CHECKSUM (0|16) and COUNTER (16|8). Not analysed. (high; hyundai_mrr35_radar.dbc:130-131)
- `63:12 LE` LONG_DIST, longitudinal distance to track, unsigned, 0.05 m/bit (medium; hyundai_mrr35_radar.dbc:140 (same layout in all 32 RADAR_TRACK messages); spot-decode of one bus 0 0x3a8 sample gives 34.6 m)
- `76:12 LE signed` LAT_DIST, lateral distance, signed, 0.05 m/bit (medium; hyundai_mrr35_radar.dbc:141; spot-decode 11.85 m on the same sample)
- `88:14 LE signed` REL_SPEED, relative speed, signed, 0.01 m/s per bit (medium; hyundai_mrr35_radar.dbc:142; spot-decode -25.8 m/s on the same sample)
- `54:3 (big-endian in DBC)` STATE, track state (value set not mapped) (low; hyundai_mrr35_radar.dbc:138)
- `104:13 LE signed and 118:10 LE signed` LAT_DIST_ACCEL and REL_ACCEL (0.02 m/s2 per bit), DBC names only (low; hyundai_mrr35_radar.dbc:144-145)
- openpilot relevance: Front-radar track source, one per track slot; README.md:32 lists these tracks as something to confirm survives. Possible object input for longitudinal and lead logic, not validated here.
- open: Track slot ID, lane and the NEW_SIGNAL fields are unnamed. The layout needs a scan against a known lead vehicle before use.

### 0x3b9 (bus 2) RADAR_TRACK_3b9
- `0:16 and 16:8` Integrity: DBC CHECKSUM (0|16) and COUNTER (16|8). Not analysed. (high; hyundai_mrr35_radar.dbc:130-131)
- `63:12 LE` LONG_DIST, longitudinal distance to track, unsigned, 0.05 m/bit (medium; hyundai_mrr35_radar.dbc:140 (same layout in all 32 RADAR_TRACK messages); spot-decode of one bus 0 0x3a8 sample gives 34.6 m)
- `76:12 LE signed` LAT_DIST, lateral distance, signed, 0.05 m/bit (medium; hyundai_mrr35_radar.dbc:141; spot-decode 11.85 m on the same sample)
- `88:14 LE signed` REL_SPEED, relative speed, signed, 0.01 m/s per bit (medium; hyundai_mrr35_radar.dbc:142; spot-decode -25.8 m/s on the same sample)
- `54:3 (big-endian in DBC)` STATE, track state (value set not mapped) (low; hyundai_mrr35_radar.dbc:138)
- `104:13 LE signed and 118:10 LE signed` LAT_DIST_ACCEL and REL_ACCEL (0.02 m/s2 per bit), DBC names only (low; hyundai_mrr35_radar.dbc:144-145)
- openpilot relevance: Front-radar track source, one per track slot; README.md:32 lists these tracks as something to confirm survives. Possible object input for longitudinal and lead logic, not validated here.
- open: Track slot ID, lane and the NEW_SIGNAL fields are unnamed. The layout needs a scan against a known lead vehicle before use.

### 0x3ba (bus 2) RADAR_TRACK_954
- `63:12 (LE, DBC @1)` LONG_DIST, longitudinal distance, 0.05 m per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `76:12 (LE signed)` LAT_DIST, lateral distance, 0.05 m per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `88:14 (LE signed)` REL_SPEED, relative speed, 0.01 m/s per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `104:13 (LE signed)` LAT_DIST_ACCEL, lateral acceleration term, 1 per count (low; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `118:10 (LE signed)` REL_ACCEL, relative acceleration, 0.02 per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `54:3 (DBC big-endian start 54)` STATE, track state (low; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- openpilot relevance: Object track (distance, relative speed, accel) if openpilot reads the camera-side copy; opendbc does not use this DBC.
- open: Slot-to-object mapping and NEW_SIGNAL_* bits are unnamed; the bus-2 copy runs at about 12.5 Hz while the bus-0 copies run at about 20 Hz.

### 0x3bb (bus 2) RADAR_TRACK_3bb (MRR35 track template)
- `0:16 and 16:8` integrity, not analysed (high; hyundai_mrr35_radar.dbc RADAR_TRACK_3bb template)
- `54:3, 63:12, 88:14` STATE, LONG_DIST and REL_SPEED under the DBC template (low; hyundai_mrr35_radar.dbc RADAR_TRACK_3bb (same offsets as 3a5))
- openpilot relevance: Possible second radar-track source. Not used by openpilot.
- open: Whether the bus 2 track matches the DBC layout; sender not established.

### 0x3bc (bus 2) RADAR_TRACK_3bc
- `bytes 0-2` integrity field (CRC16 + counter on a >8-byte CAN-FD frame); not analysed (high; fact likely_crc_counter_bytes)
- `54:3 (DBC Motorola)` STATE, track state 0-7 (DBC name only) (low; hyundai_mrr35_radar.dbc BO_ block)
- `63:12 (LE, unsigned)` LONG_DIST, longitudinal distance, scale 0.05 m (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- `76:12 (LE, signed)` LAT_DIST, lateral distance, scale 0.05 m (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- `88:14 (LE, signed)` REL_SPEED, relative speed, scale 0.01 (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- `104:13 (LE, signed)` LAT_DIST_ACCEL, scale 1 (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- `118:10 (LE, signed)` REL_ACCEL, relative acceleration, scale 0.02 (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- openpilot relevance: Would give track data if decoded; this is the bus-2 copy. opendbc does not use it.
- open: Bus-2 copy at 12.5 Hz versus 20 Hz on bus 0 (README.md:20). Layout unverified on logs.

### 0x3bd (bus 2) RADAR_TRACK_3bd
- `bytes 0-2` integrity field (CRC16 + counter on a >8-byte CAN-FD frame); not analysed (high; fact likely_crc_counter_bytes)
- `54:3 (DBC Motorola)` STATE, track state 0-7 (DBC name only) (low; hyundai_mrr35_radar.dbc BO_ block)
- `63:12 (LE, unsigned)` LONG_DIST, longitudinal distance, scale 0.05 m (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- `76:12 (LE, signed)` LAT_DIST, lateral distance, scale 0.05 m (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- `88:14 (LE, signed)` REL_SPEED, relative speed, scale 0.01 (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- `104:13 (LE, signed)` LAT_DIST_ACCEL, scale 1 (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- `118:10 (LE, signed)` REL_ACCEL, relative acceleration, scale 0.02 (DBC) (medium; hyundai_mrr35_radar.dbc layout, not checked on logs)
- openpilot relevance: Would give track data if decoded; this is the bus-2 copy. opendbc does not use it.
- open: Bus-2 copy at 12.5 Hz versus 20 Hz on bus 0 (README.md:20). Layout unverified on logs.

### 0x3be (bus 2) RADAR_TRACK_3be (MRR35 track template)
- `0:16 and 16:8` integrity, not analysed (high; hyundai_mrr35_radar.dbc RADAR_TRACK_3be template)
- `54:3, 63:12, 88:14` STATE, LONG_DIST and REL_SPEED under the DBC template (low; hyundai_mrr35_radar.dbc RADAR_TRACK_3be (same offsets as 3a5))
- openpilot relevance: Possible second radar-track source. Not used by openpilot.
- open: Whether the bus 2 track matches the DBC layout; sender not established.

### 0x3bf (bus 2) RADAR_TRACK_959
- `63:12 (LE, DBC @1)` LONG_DIST, longitudinal distance, 0.05 m per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `76:12 (LE signed)` LAT_DIST, lateral distance, 0.05 m per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `88:14 (LE signed)` REL_SPEED, relative speed, 0.01 m/s per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `104:13 (LE signed)` LAT_DIST_ACCEL, lateral acceleration term, 1 per count (low; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `118:10 (LE signed)` REL_ACCEL, relative acceleration, 0.02 per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `54:3 (DBC big-endian start 54)` STATE, track state (low; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- openpilot relevance: Object track (distance, relative speed, accel) if openpilot reads the camera-side copy; opendbc does not use this DBC.
- open: Slot-to-object mapping and NEW_SIGNAL_* bits are unnamed; the bus-2 copy runs at about 12.5 Hz while the bus-0 copies run at about 20 Hz.

### 0x3c0 (bus 2) RADAR_TRACK_3c0
- `0:16 and 16:8` Integrity: DBC CHECKSUM (0|16) and COUNTER (16|8). Not analysed. (high; hyundai_mrr35_radar.dbc:130-131)
- `63:12 LE` LONG_DIST, longitudinal distance to track, unsigned, 0.05 m/bit (medium; hyundai_mrr35_radar.dbc:140 (same layout in all 32 RADAR_TRACK messages); spot-decode of one bus 0 0x3a8 sample gives 34.6 m)
- `76:12 LE signed` LAT_DIST, lateral distance, signed, 0.05 m/bit (medium; hyundai_mrr35_radar.dbc:141; spot-decode 11.85 m on the same sample)
- `88:14 LE signed` REL_SPEED, relative speed, signed, 0.01 m/s per bit (medium; hyundai_mrr35_radar.dbc:142; spot-decode -25.8 m/s on the same sample)
- `54:3 (big-endian in DBC)` STATE, track state (value set not mapped) (low; hyundai_mrr35_radar.dbc:138)
- `104:13 LE signed and 118:10 LE signed` LAT_DIST_ACCEL and REL_ACCEL (0.02 m/s2 per bit), DBC names only (low; hyundai_mrr35_radar.dbc:144-145)
- openpilot relevance: Front-radar track source, one per track slot; README.md:32 lists these tracks as something to confirm survives. Possible object input for longitudinal and lead logic, not validated here.
- open: Track slot ID, lane and the NEW_SIGNAL fields are unnamed. The layout needs a scan against a known lead vehicle before use.

### 0x3c1 (bus 2) RADAR_TRACK_3c1
- `0:16 and 16:8` Integrity: DBC CHECKSUM (0|16) and COUNTER (16|8). Not analysed. (high; hyundai_mrr35_radar.dbc:130-131)
- `63:12 LE` LONG_DIST, longitudinal distance to track, unsigned, 0.05 m/bit (medium; hyundai_mrr35_radar.dbc:140 (same layout in all 32 RADAR_TRACK messages); spot-decode of one bus 0 0x3a8 sample gives 34.6 m)
- `76:12 LE signed` LAT_DIST, lateral distance, signed, 0.05 m/bit (medium; hyundai_mrr35_radar.dbc:141; spot-decode 11.85 m on the same sample)
- `88:14 LE signed` REL_SPEED, relative speed, signed, 0.01 m/s per bit (medium; hyundai_mrr35_radar.dbc:142; spot-decode -25.8 m/s on the same sample)
- `54:3 (big-endian in DBC)` STATE, track state (value set not mapped) (low; hyundai_mrr35_radar.dbc:138)
- `104:13 LE signed and 118:10 LE signed` LAT_DIST_ACCEL and REL_ACCEL (0.02 m/s2 per bit), DBC names only (low; hyundai_mrr35_radar.dbc:144-145)
- openpilot relevance: Front-radar track source, one per track slot; README.md:32 lists these tracks as something to confirm survives. Possible object input for longitudinal and lead logic, not validated here.
- open: Track slot ID, lane and the NEW_SIGNAL fields are unnamed. The layout needs a scan against a known lead vehicle before use.

### 0x3c2 (bus 2) RADAR_TRACK_962
- `63:12 (LE, DBC @1)` LONG_DIST, longitudinal distance, 0.05 m per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `76:12 (LE signed)` LAT_DIST, lateral distance, 0.05 m per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `88:14 (LE signed)` REL_SPEED, relative speed, 0.01 m/s per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `104:13 (LE signed)` LAT_DIST_ACCEL, lateral acceleration term, 1 per count (low; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `118:10 (LE signed)` REL_ACCEL, relative acceleration, 0.02 per count (medium; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- `54:3 (DBC big-endian start 54)` STATE, track state (low; hyundai_mrr35_radar.dbc RADAR_TRACK_* (same layout on all 3a5-3c4 track IDs))
- openpilot relevance: Object track (distance, relative speed, accel) if openpilot reads the camera-side copy; opendbc does not use this DBC.
- open: Slot-to-object mapping and NEW_SIGNAL_* bits are unnamed; the bus-2 copy runs at about 12.5 Hz while the bus-0 copies run at about 20 Hz.

### 0x3c3 (bus 2) RADAR_TRACK_3c3 (MRR35 track template)
- `0:16 and 16:8` integrity, not analysed (high; hyundai_mrr35_radar.dbc RADAR_TRACK_3c3 template)
- `54:3, 63:12, 88:14` STATE, LONG_DIST and REL_SPEED under the DBC template (low; hyundai_mrr35_radar.dbc RADAR_TRACK_3c3 (same offsets as 3a5))
- openpilot relevance: Possible second radar-track source. Not used by openpilot.
- open: Whether the bus 2 track matches the DBC layout; sender not established.

### 0x3c4 (bus 2) RADAR_TRACK_3c4
- `0:16 and 16:8` Integrity: DBC CHECKSUM (0|16) and COUNTER (16|8). Not analysed. (high; hyundai_mrr35_radar.dbc:130-131)
- `63:12 LE` LONG_DIST, longitudinal distance to track, unsigned, 0.05 m/bit (medium; hyundai_mrr35_radar.dbc:140 (same layout in all 32 RADAR_TRACK messages); spot-decode of one bus 0 0x3a8 sample gives 34.6 m)
- `76:12 LE signed` LAT_DIST, lateral distance, signed, 0.05 m/bit (medium; hyundai_mrr35_radar.dbc:141; spot-decode 11.85 m on the same sample)
- `88:14 LE signed` REL_SPEED, relative speed, signed, 0.01 m/s per bit (medium; hyundai_mrr35_radar.dbc:142; spot-decode -25.8 m/s on the same sample)
- `54:3 (big-endian in DBC)` STATE, track state (value set not mapped) (low; hyundai_mrr35_radar.dbc:138)
- `104:13 LE signed and 118:10 LE signed` LAT_DIST_ACCEL and REL_ACCEL (0.02 m/s2 per bit), DBC names only (low; hyundai_mrr35_radar.dbc:144-145)
- openpilot relevance: Front-radar track source, one per track slot; README.md:32 lists these tracks as something to confirm survives. Possible object input for longitudinal and lead logic, not validated here.
- open: Track slot ID, lane and the NEW_SIGNAL fields are unnamed. The layout needs a scan against a known lead vehicle before use.

### 0x3d0 (bus 2) [camera-side 0x3d0, static content]
- openpilot relevance: none (no content)
- open: Sender; whether the zero body changes in a fault segment (README.md:32 asks whether it survives).

### 0x3d1 (bus 2) [unnamed camera-side 0x3d1]
- `bytes 0-2` integrity field (CRC16 + counter on a >8-byte CAN-FD frame); not analysed (high; fact likely_crc_counter_bytes)
- `bytes 3-31` constant over the logs on bus 2 (high; fact varying_bytes empty apart from bytes 0-2; STATIC_STARTUP.md:107)
- openpilot relevance: None on this bus.
- open: Why the bus-2 copy never shows the READY state that bus 1 shows.

### 0x3d2 (bus 2) [camera-side 0x3d2 static]
- open: None significant.

### 0x3d3 (bus 2) [CAM_BUS_0x3d3_static]
- openpilot relevance: none known
- open: Whether it has a role in other states.

### 0x3d4 (bus 2) [unnamed camera-side 0x3d4]
- `bytes 0-2` integrity field (CRC16 + counter on a >8-byte CAN-FD frame); not analysed (high; fact likely_crc_counter_bytes)
- `bytes 3-31` constant over the logs (high; fact varying_bytes empty apart from bytes 0-2)
- openpilot relevance: None known.
- open: Who sends it and why the bus-2 copy exists.

### 0x500 (bus 2) [camera-side 0x500 speed frame]
- `byte 3` floor(vehicle speed in m/s), 0 when stopped, 127 seen in reverse (medium; LONG_COMMANDS.md:122 (report match rate))
- openpilot relevance: Speed-mirror frame; openpilot emulates it (0x500 is in the replaced set, on ACAN). The speed value is a coarse integer in m/s.
- open: Whether bus-2 0x500 is the same message as the ACAN 0x500 in the replaced list; the Hyundai ACU14 DBC name (hyundai_can.dbc) has a different layout and is not adopted.

### 0x7d0 (bus 2) [UDS 0x7D0 request on bus 2 (19 02 0D)]
- `bytes 0-3` ISO-TP single frame, length 3; UDS 0x19 02 0D (high; STATIC_STARTUP.md:86 payload; fact example payloads)
- `bytes 4-7` 0x55 padding (high; fact example payloads)
- openpilot relevance: None. Diagnostic traffic, not openpilot (per the report).
- open: Whether the bus-2 copy is a relay of the bus-1 request (the report says bus-2 copies can be relay pass-through in ELM327 mode, README.md:46-48). Sender still unconfirmed.

### 0x100 (bus 128) ACCELERATOR_BRAKE_ALT (opendbc name); openpilot-sent copy of 0x100
- `bytes 4-5, 6-7, 8-9` yaw rate, steering angle and vehicle speed as sent by PE (same layout as the received frame) (medium; README.md:52-66 layout of the received frame; scan steeringAngleDeg ~ bits 53:9 r=+1.000 and vEgo ~ bits 67:10 r=+0.999 (our own state))
- `bytes 12-13 = 0xFF 0x1F` 0x1FFF invalid marker, kept invalid by PE (medium; README.md:52-66 (bytes 12-13 PE keeps invalid); fact sheet example payloads)
- `byte 16` gear 0x55 (D) in every sample, even in reverse (medium; LONG_COMMANDS.md:114 ('Ours always 0x55, even in reverse'))
- `byte 20 bit 5 (mask 0x20)` cruise or longActive flag (low; scan carControl.longActive ~ bits 165:1 r=+0.998 (bit 165 = byte 20 bit 5); README.md:63 says 0xA0 = cruise engaged)
- openpilot relevance: This is the heartbeat frame openpilot sends in place of the ADAS ECU. A car-side check of its counter, CRC and gear byte would validate PE long.
- open: Whether a constant D in reverse is acceptable to the car (LONG_COMMANDS.md:114). The 0x08 bit of byte 20 is still unexplained. Integrity bytes 0-2 (CRC and counter) are not analysed.

### 0x110 (bus 128) LKAS_ALT (opendbc name); openpilot-sent copy of 0x110
- `38:3 (LKA_SysIndReq)` LKA system indicator request (DBC name); scan finds bit 38 negatively correlated with cruiseEnabled (low; hyundai_canfd.dbc LKAS_ALT LKA_SysIndReq 38|3; scan cruiseEnabled ~ bits 38:1 r=-0.997)
- `41:11 (StrTqReqVal, offset -1024)` steering torque request (DBC name) (low; hyundai_canfd.dbc LKAS_ALT StrTqReqVal 41|11 (1,-1024))
- `60:4` LKA_SysWrn warning (DBC name) (low; hyundai_canfd.dbc LKAS_ALT LKA_SysWrn 60|4)
- `82:14 signed, 0.1 deg` ADAS_StrAnglReqVal, requested steering angle (medium; hyundai_canfd.dbc ADAS_StrAnglReqVal 82|14@1- (0.1); scan steeringAngleDeg ~ bits 88:7 r=+0.994 (our own angle))
- `64:8 (Damping_Gain)` damping gain (DBC name, CGW) (low; hyundai_canfd.dbc LKAS_ALT Damping_Gain 64|8)
- `bytes 0-2` integrity (CRC and counter), not analysed (high; hyundai_canfd.dbc LKAS_ALT CHECKSUM 0|16, COUNTER 16|8)
- openpilot relevance: Steering request path of PE lat and long: openpilot's angle request is sent here. Gaps and counter errors were ruled out as a cause of a fault (STATIC_STARTUP.md:98-99).
- open: Sign of the bit-38 correlation and the exact role of LKA_SysIndReq in our frame are unverified. Bytes 10-12 are unexplained. 0x110 is not in the replaced list, so the car still sees its own frame unless the camera is silenced; not checked.

### 0x362 (bus 128) CAM_0x362 (opendbc name); openpilot-sent copy of 0x362
- `0:16 and 16:8` integrity (checksum and counter), not analysed (high; hyundai_canfd.dbc CAM_0x362 CHECKSUM 0|16, COUNTER 16|8)
- `56:2` LEFT_LANE_LINE (DBC name, 2-bit line state) (low; hyundai_canfd.dbc CAM_0x362 LEFT_LANE_LINE 56|2)
- `60:2` RIGHT_LANE_LINE (DBC name, 2-bit line state) (low; hyundai_canfd.dbc CAM_0x362 RIGHT_LANE_LINE 60|2)
- `58:2 and 62:2` SET_ME_0 fields (DBC names, fixed zero in the DBC) (low; hyundai_canfd.dbc CAM_0x362 SET_ME_0 58|2, SET_ME_0_2 62|2)
- `bytes 3-31` BYTE3 to BYTE31, unnamed in DBC; no meaning found (low; hyundai_canfd.dbc CAM_0x362 BYTE3-BYTE31; scan finds no correlation)
- openpilot relevance: Lane-line data that openpilot sends in place of the camera frame. The reports say it was not used in the content checks: no byte separated fault from clean segments (STATIC_STARTUP.md:99).
- open: Meaning of the unnamed bytes, and whether the lane-line values we send match what the car expects. Whether the camera-side 0x362 (received, bus 2 or bus 0) differs. No scan correlation was found.

### 0x500 (bus 128) [ACAN_SPEED_0x500 (openpilot-sent copy)]
- `byte 3 bits 24:6` vehicle speed, floor(m/s); the report says the stock frame matches the same value and carries it 91% of the time, ours 99.5% (high; LONG_COMMANDS.md:122 (item 12); scan vEgo ~ bits 24:6 r=+0.996)
- `bytes 4-15` zero in all examples and in the report ("the rest is 0") (medium; LONG_COMMANDS.md:122)
- `bytes 0-2` integrity field (CRC16 + counter on a >8-byte CAN-FD frame); not analysed (high; fact likely_crc_counter_bytes)
- openpilot relevance: Openpilot-generated speed frame. The report says stock occasionally sends 127 in reverse, which the copy does not reproduce.
- open: README.md:67 still calls the 0x500 frame "not yet decoded"; LONG_COMMANDS.md:122 is the later note. Reverse behaviour (stock 127 in reverse) is not matched. Received bus-0 0x500 has its own key, not in this worklist.

### 0x0cb (bus 129) LFA_ALT
- `32:14 (LE signed)` ADAS_StrAnglReqVal, steering angle request (high; hyundai_canfd.dbc LFA_ALT plus scan: steeringAngleDeg ~ bits 37:8 signed r=+0.991 (inside the DBC field); carControl.steeringAngleDeg r=+0.989)
- `24:4 (LE)` ADAS_ActvACISta, ACC/LFA active state (low; hyundai_canfd.dbc LFA_ALT (not checked))
- `28:4 (LE)` ADAS_ActvACILvl2Sta, level-2 active state (low; hyundai_canfd.dbc LFA_ALT (not checked))
- `48:8 (LE)` ADAS_ACIAnglTqRedcGainVal, steering torque reduction gain (low; hyundai_canfd.dbc LFA_ALT)
- `56:2 / 64:8 (LE)` FCA_ESA_ActvSta / FCA_ESA_TqBstGainVal, emergency steering assist (low; hyundai_canfd.dbc LFA_ALT)
- openpilot relevance: This is the steering-angle request openpilot sends. The 0xCB is in the replaced-frame set, so this copy is what the car sees from openpilot.
- open: The scan window 37:8 is narrower than the DBC 14-bit field; scale of the angle is taken from the DBC.

### 0x12a (bus 129) LFA (opendbc name); openpilot-sent copy of 0x12A
- `27:3` LKA_RcgSta: 3 = lanes recognised (only while stock LFA is active) (medium; HUD_FINDINGS.md:40 (stock frame, route M-4/07-6))
- `38:3` LKA_SysIndReq: 1 standby, 2 active, 4 fault, 0 off (high; HUD_FINDINGS.md:39 (crosstab with engaged; route K faults give 4); LAT_COMMANDS.md:36-40 state table)
- `28:4` ADAS_ActvACILvl2Sta: 0 fault or not ready, 1 standby, 2 steering request (medium; LAT_COMMANDS.md:32)
- `60:4` LKA_SysWrn (fault state SysWrn 15 with SysInd 4) (low; LAT_COMMANDS.md:32 (route drive K))
- `72` LKA_OnOffEquip2 (1 = LFA switched off) (medium; LAT_COMMANDS.md:36-40 state table (25 segments))
- `bytes 0-2` integrity (CRC and counter), not analysed (high; hyundai_canfd.dbc LFA CHECKSUM 0|16, COUNTER 16|8 (integrity); 16-byte CAN-FD frame rule)
- openpilot relevance: Replaces the ADAS ECU LFA status frame. The lane-keep state we send must match what the cluster and car expect. HUD_FINDINGS.md:61 suggests deriving LKA_RcgSta from lane quality.
- open: Whether the emulated LFA status (LKA_RcgSta=3 whenever lanes are recognised) is right when stock LFA is not active. The sent copy's bytes 4-15 are not decoded in this batch.

### 0x160 (bus 129) ADRV_0x160 (openpilot-sent copy)
- `byte 12 bit 102` general "ADAS system fault present" in the stock frame (0xA8 normal, 0xE8 with fault); the copy shows 0xA8 in its examples (medium; STATIC_STARTUP.md:37; fact example payloads)
- `bits 27-28 (b3), 54 (b6), 98, 100 (b12), 115, 117 (b14)` SCC/FCA unavailable, latched, in the stock fault routes (B only) (medium; STATIC_STARTUP.md:38)
- `bits 24:2` AEB_SETTING (DBC name only) (low; dbc ADRV_0x160)
- `bytes 0-2` integrity field (CRC16 + counter on a >8-byte CAN-FD frame); not analysed (high; fact likely_crc_counter_bytes)
- openpilot relevance: One of the 14 frames openpilot must generate so the car and cluster see a normal ADAS state. The fault bits are what the cluster reads as an ADAS fault.
- open: AEB_SETTING meaning. Whether the copy ever sets fault bits (the examples show normal values only). Byte 3 and byte 12 variation of the copy was not tested beyond the examples.

### 0x161 (bus 129) CCNC_0x161 (opendbc name); openpilot-sent copy of 0x161
- `200:8` SETSPEED_SPEED in display units (mph); 255 = cruise main off (high; HUD_FINDINGS.md:19 (steps follow vCruise, 07-6))
- `208:4` SETSPEED: 0 off, 1 standby, 3 engaged (high; HUD_FINDINGS.md:20 (crosstab with carState.cruiseState, 24.7k frames))
- `181:3` SETSPEED_HUD: 0 off, 1 standby, 2 engaged, 3 engaged with gas override (high; HUD_FINDINGS.md:21)
- `66:3` TARGET: 1 = engaged gap marker drawn (high; HUD_FINDINGS.md:22; scan cruiseEnabled ~ bits 66:1 r=+0.998)
- `69:11` TARGET_DISTANCE, desired following distance in 0.1 m (high; HUD_FINDINGS.md:23 (copied from 0x1a0 bits 192:11))
- `189:3 and 192:4` DISTANCE_CAR (own car graphic) and DISTANCE_SPACING (high; HUD_FINDINGS.md:24)
- `184:5` DISTANCE_LEAD: 1 = lead car in gap graphic (medium; HUD_FINDINGS.md:26 (only 6 frames))
- `224:4` LFA_ICON: 1 = LFA standby (medium; HUD_FINDINGS.md:27)
- `192:1` cruiseAvailable correlate (low; scan cruiseAvailable ~ bits 192:1 r=+0.961)
- `bytes 0-2` integrity, not analysed (high; dbc CCNC_0x161 layout)
- openpilot relevance: Main openpilot-to-cluster HUD path for set speed, engagement, lead and target icons. HUD_FINDINGS.md:55-57 says our emulation sends DISTANCE_LEAD=0 and never shows the speed-limit sign, so those are gaps to fix.
- open: Emulated lead icon and speed-limit relay (0x162) are off (HUD_FINDINGS.md:55-57). The 14 unknown lane and surround icons were never set in stock logs (HUD_FINDINGS.md:64).

### 0x162 (bus 129) CCNC_0x162 (openpilot-sent copy)
- `bits 32:8` SPEEDLIMIT in mph; 0 none, 255 unavailable; relayed from camera 0x1fa ISLW_SpdCluMainDis (high; HUD_FINDINGS.md:31)
- `bits 28:4` SPEEDLIMIT_FLASH: 2 normal, 4 overspeed, 1 unavailable (high; HUD_FINDINGS.md:32; example payload byte 3 = 0x27 gives 2)
- `bits 40:8` SIGNS: extra sign from 0x1fa ISLA_AddtnlSign; 8 = STOP (high; HUD_FINDINGS.md:33)
- `bits 69:11` LEAD_DISTANCE, 0.1 m, 204.6 = none; identical to 0x1a0 ACC_ObjDist (high; HUD_FINDINGS.md:34)
- `bits 64:5` LEAD: 1 = lead icon shown (standby) (medium; HUD_FINDINGS.md:35)
- `bits 24:4` COUNTRY (DBC name only); example value 7 (low; dbc CCNC_0x162; example payload)
- `bits 216-249` FAULT_* flags, 3 bits each, cluster system-check warnings (medium; HUD_FINDINGS.md:36)
- `bytes 0-2` integrity field (CRC16 + counter on a >8-byte CAN-FD frame); not analysed (high; fact likely_crc_counter_bytes)
- openpilot relevance: Drives the cluster speed-limit, STOP sign and lead icons. Openpilot builds it from its own lead and camera data, so any mismatch shows on the dash.
- open: Whether the copy relays 0x1fa values the same way stock does (report describes the stock relay). LEAD_LATERAL (bits 80:7) meaning. Whether openpilot sets the fault flags at all.

### 0x1a0 (bus 129) SCC_CONTROL (openpilot-sent copy of 0x1a0)
- `24:11 LE` ACC_ObjDist, 0.1 m per bit; 204.6 means none (medium; hyundai_canfd.dbc SCC_CONTROL 24|11; example payload bytes 3-4 give 204.6 (HUD_FINDINGS.md:34 uses the same none value))
- `35:9 LE` ACC_ObjRelSpd, 0.1 m/s per bit, offset -16.4 (low; hyundai_canfd.dbc SCC_CONTROL 35|9; not checked)
- `46:1` ObjValid (low; hyundai_canfd.dbc SCC_CONTROL 46|1; not checked)
- `66:1` MainMode_ACC; scan cruiseAvailable (medium; hyundai_canfd.dbc 66|1; scanfast r=+0.977 with cruiseAvailable (openpilot's own state))
- `88:1` cruiseEnabled (scan) (medium; scanfast r=+0.997 with cruiseEnabled; openpilot's own state)
- `97:7` vCruise (scan) (medium; scanfast r=+0.982 with vCruise; openpilot's own state)
- `68:1` carControl.longActive (scan) (medium; scanfast r=+0.997 with carControl.longActive; openpilot's own state)
- `192:11` Desired following distance, copied into 0x161 TARGET_DISTANCE (medium; HUD_FINDINGS.md:23 (about 5 m plus 1.12 s x v))
- `0:24 integrity` Bytes 0-2 integrity. Not analysed. (high; fact likely_crc_counter_bytes [0,1,2])
- openpilot relevance: This is the frame openpilot sends in place of the ECAN 0x1A0 from the ADAS ECU; one of the 14 replaced frames. Relevant to the long-control path (LONG_COMMANDS.md).
- open: Stock 0x1A0 is not in this key, so the field meanings are from the DBC and report. The bytes that change in the sent frame (16-17, 3-4) need a check against the stock frame.

### 0x1ba (bus 129) ADAS_CMD_50_50ms (openpilot-sent copy)
- `bit 64` BCA_Sta: 1 in D (also at standstill), 0 in P/R; "ours matches" stock (high; LAT_COMMANDS.md:54)
- `bits 62:2` BCA_OnOffEquip2Sta, always 2 in both stock and ours (high; LAT_COMMANDS.md:54)
- `bits 59:3` BCW_IndSta, always 1 in both stock and ours (high; LAT_COMMANDS.md:54)
- `bit 32 (overlap of BCW_LtIndSta 31:2 and BCW_RtIndSta 32:2)` ours sets it in 34.9k frames, mostly with no blind-spot object; stock set it in 17 frames. The report says stock does not use 0x1BA as the blind-spot indicator (medium; LAT_COMMANDS.md:57-58)
- `bit 32 / bit 30` scan on this copy: rightBlindspot ~ bit 32 r=+0.983, leftBlindspot ~ bits 30:2 r=+0.973. This conflicts with the report reading that bit 32 is set without a blind-spot object (low; scan correlations on this key)
- `bytes 0-2` integrity field (CRC16 + counter on a >8-byte CAN-FD frame); not analysed (high; fact likely_crc_counter_bytes)
- openpilot relevance: Carries the blind-spot and corner-alert status that the car uses for mirror lamps (HUD_FINDINGS.md:88). The bit-32 behaviour is flagged as a possible bug in the logged versions (LAT_COMMANDS.md:58).
- open: Scan says bit 32 tracks the right blind-spot object, but the report says it is set with no object. The current code may differ from the logged versions. Bit 16:8 (counter) and bytes 3-23 beyond the named fields are unverified.

### 0x1da (bus 129) ADRV_0x1da (openpilot-sent copy of 0x1da)
- openpilot relevance: none (constant copy); replaces the ECAN 0x1DA frame.
- open: Whether the constant copy is the whole purpose of the frame.

### 0x1e0 (bus 129) LFAHDA_CLUSTER (openpilot-sent copy of 0x1e0)
- `31:1` HDA_ICON (DBC) (medium; hyundai_canfd.dbc LFAHDA_CLUSTER 31|1; body constant in this copy)
- `47:2` LFA_ICON (DBC); report says bit 47 of 0x1e0 drives the cluster LFA icon (medium; hyundai_canfd.dbc 47|2; HUD_FINDINGS.md:27)
- `24 and 26 (stock only)` Co-occur with the cluster LFA/HDA fault indication in stock 0x1e0 (not in the sent copy) (medium; STATIC_STARTUP.md:42)
- `0:24 integrity` Bytes 0-2 integrity. Not analysed. (high; fact likely_crc_counter_bytes [0,1,2])
- openpilot relevance: openpilot's copy of the cluster-icon frame; the sent body does not change, so it shows no icon state.
- open: Whether openpilot is intentionally sending no icon state, and what the 0x1e0 fault bits look like on the sent side.

### 0x1e5 (bus 129) BLINDSPOTS_FRONT_CORNER_1 (openpilot-sent copy)
- `bits 30:2, 32:3, 80:1` reverse/rear state: 2, 2, 1 in reverse gear (stock). Bits 30:2 = 2 in 1295 of 1500 reverse frames (high; HUD_FINDINGS.md:41 (state), LAT_COMMANDS.md:60)
- `bit 24` REVERSING (DBC name); conflicts with the report, which puts the reverse state at bits 30/32/80 (low; dbc BLINDSPOTS_FRONT_CORNER_1)
- `bit 88 (byte 11 bit 0)` low-speed/standstill flag: 1 when v below about 1 m/s, 0 above about 1.6-1.9 m/s; always 1 in P (high; STATIC_STARTUP.md table (0x1E5 row))
- `bytes 0-2` integrity field (CRC16 + counter on a >8-byte CAN-FD frame); not analysed (high; fact likely_crc_counter_bytes)
- openpilot relevance: Reverse and rear state reach the cluster and mirror lamps. The report says ours sets none of the reverse bits in the logged versions and that the current code adds _create_ccnc_reverse_status (LAT_COMMANDS.md:60-61).
- open: DBC REVERSING at bit 24 disagrees with the report bits 30/32/80. Which bit the cluster reads is unverified. The consumer of bit 88 is unknown (STATIC_STARTUP.md table).

### 0x1ea (bus 129) ADRV_0x1ea (openpilot-sent copy of 0x1ea)
- `26, 28, 32, 34 (stock only)` Flip during stock ADAS fault segments; generic ADAS fault indication (medium; STATIC_STARTUP.md:39; HUD_FINDINGS.md:66)
- `0:24 integrity` Bytes 0-2 integrity. Not analysed. (high; fact likely_crc_counter_bytes [0,1,2])
- openpilot relevance: Replaced ADAS-ECU frame; openpilot's copy is constant, so it carries no fault state.
- open: Which of the NEW_SIGNAL fields are the fault bits in the stock frame; this copy does not show them.

### 0x200 (bus 129) ADRV_0x200 (openpilot-sent copy of 0x200)
- `28, 39, 40, 42, 45 (stock only)` Flip in stock forward-safety or SCC fault segments (medium; STATIC_STARTUP.md:40)
- `0:24 integrity` Bytes 0-2 integrity. Not analysed. (high; fact likely_crc_counter_bytes [0,1,2])
- openpilot relevance: Replaced ADAS-ECU frame; openpilot's copy is constant.
- open: Which stock bits are the subsystem fault flags (report medium confidence).

### 0x345 (bus 129) ADRV_0x345
- `byte 0-2` varying bytes flagged as integrity fields by the scan (not analysed) (low; fact likely_crc_counter_bytes)
- openpilot relevance: Emulated so the cluster sees the 0x345 state; needed for the HUD replacement.
- open: HUD_FINDINGS.md:66 says bits 30/35 of the stock 0x345 toggle during route-6 faults; the sent copy has no named fields to compare against.

### 0x38c (bus 129) [openpilot-sent 0x38c, static]
- openpilot relevance: Replacement frame to keep the cluster/ADAS state set; its contents are static in stock.
- open: The hyundai_can.dbc RSPA11 layout is for 0x38c on the classic bus and was not confirmed for this CAN-FD car.

### 0x730 (bus 129) [openpilot-sent UDS request to ADAS ECU 0x730]
- `byte 0` ISO-TP single-frame length (02 or 03) (medium; example payloads 0210030000000000, 023e800000000000)
- `byte 1` UDS service: 0x10 (session control), 0x28 (communication control), 0x3E (tester present) (high; STATIC_STARTUP.md:135 (02 10 03 on 0x730), example payloads)
- `byte 2` UDS sub-function: 0x03 (extended session) or 0x80 (suppress positive response) (medium; example payloads; STATIC_STARTUP.md:135 (03 28 03 01))
- openpilot relevance: Shows the diagnostic queries openpilot sends to the ADAS ECU at startup. STATIC_STARTUP.md:86 records 19 02 0D sent after faults on this address.
- open: Responses are on the 0x738 side and not part of this key. Whether the ADAS ECU answers every request is not shown here.

## Review notes (lead check of annotator flags)
- **0x175 TCS ACCEnable is not a conflict.** The DBC entry is `67|2@0+`, which is big-endian and covers bits 67-66. That equals the report's bits 66:2. Data: bits 66:2 take only 0 (normal) or 3 (fault). ACC_REQ is bit 68.
- **DBC names are length-matched in the merge.** An address-only lookup had put names like BLINKER_STALKS on 24-byte radar frames, and radar names on 8/32-byte bus-1 frames. Those now show as `[name? length mismatch]`.
- **0x1E5 reverse:** the DBC REVERSING@24 does not apply to the EV6. In stock drives, reverse sets byte 3 bit 7, byte 4 bit 1 and byte 10 bit 0 (89-97 % of reverse frames, never otherwise). panos-ev6 uses those bits.
- **ACAN 0x100:** opendbc's ACCELERATOR_BRAKE_ALT layout does not fit the EV6 ACAN frame. Use the README decode: yaw, angle and speed in bytes 4-9, byte 20 = 0xA0 while engaged, and byte 16 is a gear code according to LONG_COMMANDS.md.
- **0x1BA bit 32 in openpilot's sent copy follows rightBlindspot by design** (BCW_RtIndSta in the sender). The stock ECU rarely sets it (LAT_COMMANDS.md). This is a parity difference, not stale code.
- **0x2B5 "byte 24" means bit 24** (byte 3 bit 0), the READY-family bit. It is not a byte-24 field.
- **Annotation reliability:** the annotators made claims only with evidence and checked a sample against the data. Status "unknown" (162) means no evidence yet, not "no meaning".
