# Lock the doors after you leave

Goal: car off for about a minute, driver's door opened then closed, so lock. On/off and delay on the comma's screen.

**State: the lock state is decoded. Whether the comma can lock the car is not known. Nothing here sends anything.**

## Decoded (bus 1, 0x411 DOORS_SEATBELTS, about 5 a second)
| Bit | Meaning | Confidence |
|---|---|---|
| 22, 28, 30 | 1 = unlocked, 0 = locked. Always move together | Good. 68 changes in two sets of drives; no lock button press was seen |
| 24 | Driver's door open | Good (public definition, seen) |
| 34, 52, 56 | Passenger, driver-side rear, passenger-side rear open | Public definition; hardly seen here |
| 42, 36 | Driver, passenger belt latched | Good |

- 0x414 bit 37 repeats the lock state.
- Earlier drives locked 0.4 s after leaving Park and unlocked 0.4 s after Park. Later drives stay locked in Park.
- **Not found:** a lock command, the trunk, the hood, the key, or someone in a seat. A latched belt is the only sign of a person.

## Can the comma lock it?
| Question | Answer |
|---|---|
| Is the body computer reachable? | Yes with the car on. 0x7A8, its reply address, answered a broadcast question on bus 1 |
| Is there a known command? | Not for this car. OVMS has one for older Kia and Hyundai EVs (0x770, service 0x2F, item BC10). Its Ioniq 5 code, the EV6's platform, has the same call **commented out** |
| Can the comma see the doors after the car is off? | Not today. The panda turns off every bus but one when the ignition is off |
| Do the car's buses stay awake for a minute? | **Not known** |
| May the comma send with the car off? | Not today. openpilot selects a no-send mode. The panda's diagnostic mode (ELM327) could send this kind of message without a firmware change |

So the panda firmware may not need a change. openpilot's panda process would.

## What should stop it from locking
Any door open, a belt latched, ignition on, no driver's door open-then-close since the car went off, or any missing data.
The trunk, the key left inside and a person without a belt **cannot be seen yet**. Locking someone or the key in is the
main risk, so this should not be built to lock until at least the key question is answered. The EV6 may refuse to lock with
the key inside, as many cars do; that has to be tested, not assumed.

## Recording 1: buttons (no install, about 4 minutes)
Parked, car ON or READY, openpilot running as usual, key in hand, foot on the brake.
Wait 10 seconds between steps.
1. Everything closed. Press **lock** on the driver's door panel. Then **unlock**. Do both three times.
2. Open and close: driver's door, front passenger, rear left, rear right, trunk, hood.
3. Have someone sit in the passenger seat with no belt, then get out.
4. Close everything. Stand outside and press **lock** on the key, then **unlock**. Twice.
5. Touch the door handle to lock, then to unlock.
6. Turn the car off.
Note the start time. Bring the USB drive back.

## Recording 2: after the car is off (needs a script on the comma, and a yes)
`listen_after_off.py` stops openpilot, listens to all buses for five minutes with the panda in silent mode, then starts
openpilot again. It cannot send.
1. Car off, everything closed. Start the script. Wait 20 seconds.
2. Open the driver's door, get out, close it. Wait 90 seconds.
3. Lock with the key. Wait 60 seconds. Unlock. Wait until it ends.

If bus 1 goes quiet before the lock step, the comma would have to wake the car first, and this idea may not be practical.

## After that
One lock command, tried once, with the owner at the car, the key in hand and a door window down.
