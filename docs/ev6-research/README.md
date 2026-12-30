# EV6 research, in one place

Everything learned about openpilot on a 2025 Kia EV6 (HDA II) with a comma four, Dec 8 to 30, 2026.
Drives are lettered. Clock times, addresses and recordings are left out on purpose.

**Nothing marked "never driven" is proven on the road.**

## What this branch changes
Each row is its own commit and can be reverted alone.

| Change | Where | State |
|---|---|---|
| EV6 support, takeover, USB drive recorder, phone models | base branch | Driven Dec 20-30 on openpilot 1.0. Never driven on this newer upstream |
| Camera speed limit, cruise fix | base branch | Tests only, never driven |
| Keep the steering tune that was driven | opendbc `2cddf6fa` | Driven. Takes out the stronger, never driven tune |
| Cap at 220 deg/s, ramp between model steps | opendbc `82bc112f` | Replayed on recordings, never driven |
| Torque-sensor shake filter | opendbc `b9e46ff9` | Replayed on recordings, never driven |
| Star button without the crash | openpilot | Tests only |
| Steady braking to a planned stop | openpilot | Replayed on recordings, never driven |
| Jetlink 0.12.0 | openpilot | Needed for phone models on this upstream. Never run on the comma |

The cap and the filter were each checked alone. **They have never been judged together on the road**, and both change how
the wheel gives way. Drive one at a time.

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
| Jetlink 0.11.1 | Cannot read the new upstream's model files |

## Separate: lock the doors after leaving
Local branch `ev6-door-lock`, not part of this one. The lock state is decoded (0x411 bits 22, 28, 30). A working lock command
is not known, and it needs two parked recordings first. It changes nothing on the car.

## Files
| Folder | What |
|---|---|
| `measured/` | The 145-route steering study, the close-call review, model-to-car losses |
| `changes/` | Why each change exists, how it was checked, what it cannot show; a proof about the filter |
| `can/` | Message atlas, timing and changing bits, limits, cluster, camera and media messages |
| `starpilot-era/` | Dec 8-15 work: takeover, startup faults, command formats, navigation and phone chip notes |
| `tools/` | Comparison and simulation scripts. They need recordings, which are not here |

Paths inside the older reports point to folders on the owner's laptop.
