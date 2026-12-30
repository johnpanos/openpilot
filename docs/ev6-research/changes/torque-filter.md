# Proposal 1: stop sensor shake from weakening the steering

Status: proposal only. Nothing is installed, pushed or changed on the comma.

**Recommendation:** worth one test drive. It fixes a real fault below 36 mph, but it is a small fix. It will not stop the car cutting inside curves.

## 1. What changes
openpilot turns steering strength down when it feels your hand on the wheel. The sensor it uses also shakes 5 to 7 times a second while the motor turns the wheel, and each shake looks like a brief hand. Strength drops 3.5 times faster than it recovers, so it ratchets down.

The change smooths that reading over 0.05 s before strength is worked out.
- Raw reading, as today, when `steeringPressed` is true or the reading is 250 or more.
- Full smoothing up to 36 mph, fading to none at 45 mph. From 45 mph strength is exactly as today.
- The strength formula, its maximum, the steering angle sent and the panda code do not change.

Diff: `1_torque_filter.diff` (16 lines in `ev6_long_lateral.py`, plus 4 tests). It is built on the steering file your car runs, so **f53b7f7 is left out**.

## 2. What the replay shows
Settings were chosen on 58 StarPilot drives, then checked on your Dec 20-23 drives. I had already seen a 0.10 s version on the check drives, so they are not a fully blind test. With the filter off, the replay matches the strength really sent 100% of the time.

Share of turning time with strength below 0.84, hands not pressing:

| Speed | Chosen on: minutes (turns) | Today -> new | Checked on: minutes (turns) | Today -> new |
|---|---|---|---|---|
| 10-22 mph | 1.8 (70) | 62% -> 50% | **0.8 (27)** | 94% -> 67% |
| 22-36 mph | 11.8 (156) | 17% -> 11% | 3.5 (41) | 25% -> 13% |
| 36-56 mph | 12.2 (180) | 16% -> 15% | 3.1 (41) | 26% -> 25% |
| 56+ mph | 63.6 (584) | 8% -> 8% | 85.4 (526) | 6% -> 6% |

- Average strength at 10-22 mph on the check drives: 0.55 -> 0.62. That is still low. At 10-22 mph most of the weak time left is a real hand, readings of 250 or more, or the 2-second build-up after steering starts.
- 10-22 mph is still thin: 2.6 minutes in all.
- Your close calls: C-18 (night curve) median strength 0.66 -> 0.85. B-43 (concrete barriers) 0.56 -> 0.57, so that one was mostly a hand, not shake.

Why 0.05 s: longer smoothing gains little and gives way later. At 10-22 mph on the choosing drives, shake-only weak time is 50% today, 34% at 0.05 s, 33% at 0.07 s and 31% at 0.10 s (StarPilot's value).

## 3. Does it still give way to you?
Yes. Simulated pushes that build over 0.1 s, from full strength. Times are seconds after the push starts, today -> new.

| Push | Speed | Starts to drop | Reaches today's level |
|---|---|---|---|
| Light, 150 | 15 mph | 0.07 -> 0.12 | 0.26 -> 0.31 |
| Light, 150 | 25-33 mph | 0.09 -> 0.16 | 0.24 -> 0.36 |
| Light, 200 | 15 mph | 0.06 -> 0.10 | 0.25 -> 0.29 |
| Light, 200 | 25-33 mph | 0.07 -> 0.11 | 0.22 -> 0.26 |
| Hard, 500 | 15 mph | 0.03 -> 0.05 | 0.46 -> 0.48 |
| Hard, 500 | 33 mph | 0.03 -> 0.05 | 0.34 -> 0.36 |
| Grab, 500 for 0.3 s | 15 mph | 0.03 -> 0.05 | lowest 0.35 -> 0.38 |
| Grab, 500 for 0.3 s | 33 mph | 0.03 -> 0.05 | lowest 0.39 -> 0.42 |
| Any | 45 mph and up | no change | no change |

A steady push ends at the same level as today. A quick grab ends 0.02 to 0.03 short of today's lowest strength.

Real pushes from your logs below 36 mph, time to fall to 0.70:

| Drives | Pushes | Typical delay | 90% within | Worst |
|---|---|---|---|---|
| Chosen on | 165 | +0.04 s | +0.10 s | +0.66 s |
| Checked on | 40 | +0.04 s | +0.09 s | +0.71 s |

The worst figures are mostly a measuring effect, explained next. For comparison, StarPilot's 0.10 s makes a light 150 push at 25 mph 0.39 s later.

### The slowest push, explained
It was drive E, segment 53, Dec 23 , at 20 mph: the start of the right turn where openpilot steered left and you overpowered it.

| Time | Sensor | Smoothed | Strength today | With filter |
|---|---|---|---|---|
| 0.00 s | swinging -134 to +318, averaging near 0 | about 95 | **0.70, clock started** | 0.77 |
| 0.34 s | still swinging | 3 | 0.73 | 0.85 |
| 0.70 s | first big peak, 671 | 179 | 0.54 | **0.70, clock stopped** |
| 0.83 s | your hand is clearly on, 600-800 from here | 360 | 0.47 | 0.54 |
| 1.06 s | 634 | 672 | 0.17 | 0.17 |

I timed the fall to 0.70. Today's code had already fallen that far from **shake alone**, about 0.8 s before you really pushed. Timed from your hand, the filter was **0.02 to 0.04 s** later at every level.

All 20 of the 205 pushes that were more than 0.10 s slower:
- **15 were shake**, like this one. Today's strength was already down for no good reason.
- **5 were real, light, steady pushes** averaging 84 to 120, close to where strength starts to drop. These really are 0.15 to 0.49 s slower, but strength differed by at most 0.13. One is yours: A-3, 34 mph, +0.39 s.

**The real cost,** measured without any start or stop point: the extra strength you steer against while your hand is really on (average 200 or more), below 36 mph.

| Drives | Hand on | Average extra | 99% of the time under | Largest | Longest above +0.05 |
|---|---|---|---|---|---|
| Chosen on | 10.7 min, 978 holds | 0.003 | 0.07 | 0.33 | 0.36 s |
| Checked on | 1.8 min, 217 holds | 0.006 | 0.10 | 0.26 | 0.37 s |

The largest gaps come when you grab the wheel in the middle of shake. Today the steering is already weak by accident; with the filter you start from full strength, as you do today on a calm road.

A push of 200 or more is also **proved** to bring strength to 0.60 or less within 0.34 s; see `0_DOES_THE_CAR_LISTEN.md` for the proof and what it assumes.

## 4. What replay can't show
- **How the car turns.** The logs hold the reading made at the old strength. More strength may turn better, and may also shake more.
- How the wheel feels in your hands.
- Whether the inside-line crossings change. In most of those the car already turned nearly as asked; a stronger turn could cut in slightly more.

## Your two suggestions
- **Fade above 36 mph: yes, but for a different reason.** My "6% to 8% worse above 56 mph" was wrong. The old replay restarted at zero strength every minute. Corrected, an unfaded filter goes from 6.3% to 5.7%. The fade is still right: it gives up little and leaves freeway behaviour exactly as it is.
- **Leave f53b7f7 out: yes.** It raises steering everywhere, and 18 of 20 deep crossings were on the inside.

## If you try it
One drive with only this change. Low-speed curves you know, in daylight. Stop using it if the wheel buzzes or is harder to take over. Afterwards I would compare strength, turn delivered and shake size with drives B and C. It is Python only, so the panda needs no flash.

## Tests
Both changes together on `openpilot-proposals`, all exit 0: main suite 1334 passed, 50 skipped (1326 before, plus 8 new); car tests 987 run, 315 skipped (983 before, plus 4 new); process replay passed. They were not run separately. Logs: `proposal/test-logs/`.
