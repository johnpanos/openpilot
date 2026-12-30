# Does the car do what the model asks?

Dec 20-23 drives. Analysis and proposals only; nothing installed or changed on the comma.

**Short answer: mostly yes.** Only two of the losses I found look worth fixing, and proposals 1 and 2 cover them. The most dangerous moments were ones where the car did follow the model, and the model was wrong or late.

## Steering: where the request goes
Boosted drives, hands off, in turns. 100% means nothing lost at that step.

| Speed | Minutes | openpilot adds | Steering motor delivers | Model to car, overall | Delay |
|---|---|---|---|---|---|
| 10-22 mph | 0.2 | 101% | 94% | 93% | 0.25 s |
| 22-36 mph | 2.0 | 104% | 92% | 96% | 0.25 s |
| 36-56 mph | 1.4 | 107% | 92% | 97% | 0.25 s |
| 56+ mph | 58 | 108% | 90% | 97% | 0.25 s |

- openpilot passes the model's turn on unchanged. The loss is in the **steering motor**, and your boost already makes up most of it.
- Below 56 mph the car fell more than 20% short for only about 5 seconds in total, in 16 short moments. Mostly a hand was on the wheel. At 10-22 mph over half was a brief delay in the command.
- Above 56 mph it was short 4% of the time, in blips averaging 0.2 s. Many look like sensor noise or road slope.
- Weak strength does cost turning. At 56+ mph the motor delivers 90% at full strength and 80% at 0.60-0.75 strength (23 s of data).

**Fix:** proposal 1. I don't suggest more boost for the last 3-4%: 18 of the 20 deep line crossings were on the inside of the curve.

## Braking: where the request goes

| Step | Result |
|---|---|
| Model's raw request to openpilot's smoothed one | 94-99%, 0.15-0.25 s later. openpilot tells the model about this delay |
| Through the planner and controller to the car | Passed on essentially unchanged |
| Car's response | 94-97%, 0.3-0.45 s later |

So the brakes do what they are told (8.1 minutes of braking).

## The stops: softened, or never asked?

| Event | Model's own request | Softened on the way? | What would help |
|---|---|---|---|
| Red light, B-55 | -1.1 at 3.5 s before, while its own plan needed a steady -1.9 | Only slightly (-1.1 became -0.7 for a moment) | **Proposal 2**: brake to its plan |
| Exit ramp, B-53 | -0.5 to -0.9. It planned to brake harder later | No | Not proposal 2. The wider version, once it stops braking for nothing |
| Exit ramp, A-22 | -0.9 | No | Same |
| Roundabout, C-19 | About 0 until half a second before you braked | No | Nothing here. The model didn't react |
| Queue round a bend, B-29 | About 0. The radar planner had only just begun to brake | No | Nothing here. Seen too late |

The inside-line crossings and the two wrong-path events (C-38, E-53) are separate. Following the model more closely would not fix them, and could make the crossings worse.

**For the last two rows and the wrong paths, you are the safeguard.** No tuning in these proposals changes that.

## Proved with Lean
File: `lean/TorqueFilter.lean`, checked with Lean 4.37.1.
1. **A steady hand always gets through.** Below 45 mph, with a push of 200 or more on every reading, strength falls to 0.60 or less within **0.34 s**. This holds even if the filter starts at -250 from a push the other way.
2. Strength never passes today's ceiling, whatever the sensor does.
3. The filter can't report more torque than the sensor did.

What it assumes:
- The sensor reads 200 or more on every reading, runs at 100 Hz and isn't faulty. Lighter pushes, or a push that dips below 200, are **not** covered. In your logs, 5 of 205 real pushes were light and steady enough to be 0.15 to 0.49 s slower than today. (The 0.7 s case was shake, explained in proposal 1.)
- Speed is above 4 mph.
- Exact arithmetic. The rule for how fast strength drops was checked against the real code in 46,221 cases, with no exceptions.

It says nothing about how the car turns. Slowest seen when running the real code: 0.25 s.
