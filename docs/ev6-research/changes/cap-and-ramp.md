# Steering cap and ramp: what changed and how to check it

Written Dec 30, 2026. Nothing here has been installed or pushed. Installing it on the car needs the owner's own yes.

## The change
One file, `ev6_long_lateral.py`, on top of the version driven Dec 20 to 23 (sha256 starts 6eae308b, opendbc 1825841b). The new file starts f806d8b2.
- **Cap:** the angle moves at most 2.2 degrees per message (220 deg/s). It was 5 degrees (500 deg/s).
- **Ramp:** each new model angle is spread over the five messages until the next one. Full below 25 mph, gone by 34 mph.
- **Unchanged:** panda safety code, the 175 degree stop, strength and its fade, boost, and smoothing below 10 mph.
- **Left out on purpose:** the Dec 28 torque filter and f53b7f7b. The patch does not apply to the branch head, which has f53b7f7b.

## Tests here
| Test | Result |
|---|---|
| EV6 car tests, 10 files | 204 pass. 201 passed before the change |
| EV6 panda safety tests, 2 files | Pass, 142 run, 8 skipped |
| All other car tests | The same 13 failures and 4 errors with and without the change, all from other brands and a missing library here |
| Random driving, 60,000 messages, real panda code | None refused. Largest step 2.2 deg (5.0 before). All 30 runs above 34 mph identical to before |
| Simulated turns | Table below |

The car tests ran with a small stand-in for the pycapnp library, which isn't installed here. So they need one normal run on the laptop. I changed three old tests that expected the 5 degree step or an unramped angle, and added three.

**Simulated turns** (wheel values are assumptions; delay set to the 120 ms measured on this car; two guesses at how the motor follows):

| Turn | Largest step, before / after | Sensor peak in counts, before / after | Extra delay |
|---|---|---|---|
| 120 deg in 1.2 s, 12 mph | 3.1 / 1.6 | 84 to 192 / 71 to 85 | 10 ms |
| 170 deg in 1.8 s, 11 mph | 3.6 / 1.5 | 64 to 196 / 45 to 55 | 10 ms |
| 170 deg in 1.2 s, 11 mph | 3.6 / 2.2 | 121 to 260 / 95 to 113 | 0 to 10 ms |
| **120 deg in 0.7 s, 12 mph** | 3.1 / 2.2 | 223 to 343 / **334 to 718** | 20 ms |
| **100 to -60 deg in 1 s, 12 mph** | 3.1 / 2.2 | 153 to 288 / **215 to 459** | 10 to 20 ms |

The last two are sudden moves past 220 deg/s. The capped command falls behind and then stops harder at the end, so the wheel may jolt more there. A version that eased into the stop didn't help in the simulation, so I left it out.

## Not tested
- The recorded drives. They are on the laptop.
- The full test suite with the real library, openpilot's own process replay, and the car.

## Check on the recordings (laptop, read only)
Work in a new copy. Don't touch `openpilot-1.0`, the deploy folder or the comma drive.

1. Make a separate opendbc checkout at 1825841b, confirm the steering file starts 6eae308b, and apply `cap-and-ramp.patch`.
2. Export the low-speed rows of the openpilot 1.0 drives, from `steering-limits-2026-12-30/scripts`:
   ```
   python3 -c "from low import *; m=ERA=='op1.0'; np.savez('/tmp/op1_low.npz', rt=rt[m], **{k:L[k][m] for k in L})"
   ```
3. Run both versions, in the environment that has pycapnp:
   ```
   python3 compare_steering.py --tree CHECKOUT --old ev6_long_lateral.before.py --recorded /tmp/op1_low.npz
   ```
4. Run the normal car and safety tests on the checkout.

**What a good result looks like**
- The old file matches what was sent within 0.1 deg on most of each route. If it doesn't, that route proves nothing.
- The new file has 0 messages over 2.33 degrees.
- Before each of the three dropouts (C-19, E-60 twice), the new file stays at or under 220 deg/s.
- Count how often the old command passed 220 deg/s. That says how often the harder stop could happen.

**What it can't show:** the recorded wheel moved to the old commands. So this proves what would be sent, not how the car would feel or that the dropouts end.
