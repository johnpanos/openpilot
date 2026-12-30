# Proposal 2: brake steadily for stops with no car ahead

Status: proposal only. Nothing is installed, pushed or changed on the comma.

**Recommendation:** promising, but test it after proposal 1, on its own drive. It targets the red-light close call. It does **not** fix the other three close calls with no car ahead.

## 1. The fault
At the red light (Dec 20, B-55) the driving model knew where to stop. At 33 mph it planned to stop in 56 m, exactly where you did stop. But the braking it asked for started soft and fell behind its own plan:

| Before you stepped in | 3.5 s | 3.0 s | 2.5 s | 2.0 s | 1.0 s | 0 s |
|---|---|---|---|---|---|---|
| Asked | -0.8 | -1.2 | -1.5 | -1.7 | -1.9 | -2.2 |
| Steady braking to its planned stop | -1.9 | -2.0 | -2.0 | -2.0 | -2.1 | -2.3 |

## 2. What changes
When the model is already braking and its plan ends in a stop, openpilot asks for the steady braking that reaches that point.
- It can only add braking, never reduce it.
- It never asks for more than **-2.5**, builds up gradually, and waits 0.15 s to ignore blips.
- It stays out below 7 mph, and when closing on a car ahead at more than 4.5 mph.
- The -3.5 limit, the panda and driver monitoring are untouched. Only your EV6 with openpilot braking uses it.

Diff: `2_stop_point.diff` (one new file, 11 added lines in the planner, 8 tests).

## 3. What the replay shows
The real new code, run over your Dec 20-23 logs. "Needed" is the steady braking to where the car really stopped.

| Engaged stop | From | Asked -> new | Needed |
|---|---|---|---|
| B-55 red light | 34 mph | -1.1 -> -2.0 | -1.9 |
| B-24 | 33 mph | -1.2 -> -1.4 | -1.5 |
| B-28 | 32 mph | -1.2 -> -1.6 | -1.5 |
| C-43 | 24 mph | -0.6 -> -1.1 | -1.1 |
| A-16 | 8 mph | -0.7 -> -0.9 | - |

- That is all of it: 5 stops, 11 seconds of added braking in 315 engaged minutes. It never acted above 56 mph (259 min).
- While you drove (18 min), it would have added braking in 16 stops, at most 0.5. Every one ended in a stop or a real slowdown.
- No false braking was found, but this is a small sample.
- I built the idea from drive B. Drives it was not built on (H, C, I, E) give 1 engaged stop and 10 of your own. The settings came from judgement and existing openpilot values, not a search.

**Simulated red light:** using your car's measured brake response, it stops 0.5 to 0.8 m past where you stopped, with a peak of -2.0 to -2.5 instead of your -3.8. Continuing as it was, openpilot was heading about 5 m past.

## 4. What it does not fix
| Close call | Why not |
|---|---|
| Exit ramps, B-53 and A-22 | The plan showed slowing, but no stop within its 10 seconds |
| Roundabout, C-19 | The model barely planned to slow until the last second |
| Queue around the bend, B-29 | Seen too late; harder braking can't fix that |

I tried a wider version that brakes early for any planned slowdown. It would have acted 34 times in 315 minutes, and 3 of those slowdowns did not happen. I left it out for that reason.

## 5. What replay can't show
- **How the model reacts to being braked earlier.** In the log its planned stop drifted about 5 m further on as the car fell behind. Braking sooner may reduce that, but I can't prove it.
- A light turning green mid-stop, or a wrong planned stop. Neither showed up in this small sample.
- How it feels to you or to the driver behind.

## If you try it
One drive with only this change. Lights and stop signs you know, in daylight, light traffic, foot ready. Stop using it if it brakes for something that isn't there.

## Tests
Both changes together on `openpilot-proposals`, all exit 0: main suite 1334 passed, 50 skipped (1326 before, plus 8 new); car tests 987 run, 315 skipped (983 before, plus 4 new); process replay passed. They were not run separately. Logs: `proposal/test-logs/`.
