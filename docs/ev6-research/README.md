# EV6 research, in one place

Everything learned about openpilot on a 2025 Kia EV6 (HDA II) with a comma four, Dec 8 to 30, 2026.
Drives are lettered. Clock times, addresses and recordings are left out on purpose.

**Nothing marked "never driven" is proven on the road.**

## What this branch changes
Each experiment has a switch, **off by default**. With all of them off the car steers as the version driven Dec 20-30.
The base is upstream's 1.0 release. See `MAINTAINING.md`.

| Change | Switch | State |
|---|---|---|
| EV6 support, takeover, USB drive recorder, phone models | None | Driven Dec 20-30 |
| Steering speed cap, 220 deg/s, with a ramp | EV6CommandCap | Replayed on recordings, never driven |
| Torque-sensor shake filter | EV6TorqueFilter | Replayed on recordings, never driven |
| Wheel sensor steering, in place of the boost from 25 mph | EV6StrongSteering | Replayed on recordings, never driven |
| Hands-off strength, 0.95 from 25 mph | EV6SpeedLimit | Replayed: overshoots slightly more than the wheel sensor steering alone. 0.95 driven above 56 mph only |
| Steadier stops | EV6SteadyStops | Replayed on recordings, never driven |
| Start at the last speed limit the camera read, remembered for half a mile | EV6LimitStart | Tests only, never driven. Replaces the removed speed limit cap |
| Switches that change while driving, not engaged | None | Tests only |
| Raw steering test | A choice, off at every start | Simulated car and replay only, never driven |
| Phone link | None | Installed Dec 30 |
| Star button (0x448 slot 44, confirmed by pressing it; slot 30 before was wrong) | None, bug fix | Replayed on the recording of two presses |
| Cruise on/off button disengages openpilot too | None, bug fix | Replayed on the drive that faulted |
| Star button sets the limit | EV6StarLimit | Tests only, never driven |
| Cruise echo fix | None, bug fix | Tests only |
| Jetlink 0.12.0 | None | Never run on the comma. Reads the model files of 1.0 and of the next release |
| Alerts when Jetlink's big model is ready, lost or driving | None, bug fix | Tests only |
| Updater no longer rebuilds when nothing is new | None | Tests only |

The cap and the filter both change how the wheel gives way. Drive one at a time.

## Proven (measured on this car)
- Steering strength is the main limit in tight turns: under 0.75 for 97% of the time at 45 deg and more below 25 mph.
- The rack follows in about 120 ms at full strength.
- The rack let go 3 times, each after the command moved 280-350 deg/s for about 0.12 s. It never did at 220 deg/s.
- On those recordings the new cap sends at most 220 deg/s. The old code went over 2.2 deg per message in 53 moments, 5.6 s in all.
- openpilot replaces all 16 regular ADAS-computer messages at the same rates.
- The camera never asked for steering in 12 million messages, so there is no factory steering to compare with.

## Likely, not proven
- Most low strength is a hand on the wheel (about 90%), judged from the torque and hands-on sensors.
- Command speed causes the let-go. It fits 3 of 3, with one fast run that did not trigger it.
- The rack checks for more than 2.33 deg per message, and faults above about 175 deg. Reported by other forks only.
- Sending faster than 100 Hz would gain about 2.5 ms.

## Not known
- How the rack does above 90 deg at full strength.
- How the car feels with any never-driven change.
- What the factory computer sends while steering.

## Superseded
| Earlier claim | Now |
|---|---|
| The 175 deg stop is the main limit in tight turns (`can/limits-and-messages.md`, section 1) | Strength came first in 38 of 83 turns; the angle or side-force cap in 1 |
| The strength fade is a small part at low speed (same file) | It is the largest part in real tight turns |
| Shake makes strength worse above 56 mph (`measured/2-drive-review.md`) | Wrong; the replay restarted each minute. See `changes/torque-filter.md` |
| StarPilot-era steering limits and fixes (`starpilot-era/`) | Kept for the CAN facts. The code there is no longer used |
| Jetlink 0.11.1 | Cannot read the model files of the release after 1.0 |

## Lock the doors after leaving
The lock state is decoded (0x411 bits 22, 28, 30). A working lock command is not known, and it needs two parked recordings
first. Nothing sends. See `door-lock/`.

## Files
| Folder | What |
|---|---|
| `measured/` | The 145-route steering study, the close-call review, model-to-car losses |
| `changes/` | Why each change exists, how it was checked, what it cannot show; a proof about the filter |
| `can/` | Message atlas, timing and changing bits, limits, cluster, camera and media messages |
| `starpilot-era/` | Dec 8-15 work: takeover, startup faults, command formats, navigation and phone chip notes |
| `tools/` | Comparison and simulation scripts. They need recordings, which are not here |

Paths inside the older reports point to folders on the owner's laptop.
