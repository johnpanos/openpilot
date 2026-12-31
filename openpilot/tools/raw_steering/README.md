# Raw steering test (EV6 HDA II, openpilot long)

Sends planned angles and strengths straight into 0xCB and records what the car did. A planned value goes out exactly as planned,
or the run stops and lets go. Nothing clips, smooths, boosts or corrects it. Off until chosen, and off again at every start.

## Between a request and the wheel
| Step | What it does to a normal request | In a run |
|---|---|---|
| Driving model, 20 Hz | Picks the curve, new every 5th frame | Bypassed |
| controlsd `clip_curvature` | Limits side jerk to 5 m/s3 and side force to 3 m/s2 | Bypassed |
| Vehicle model and learned values | Turns a curve into an angle with learned steer ratio, stiffness, offset and roll | Bypassed. Used once, to choose test sizes |
| 175 deg stop | Clips the angle, withdraws past it | Bypassed. Plans stop at 170 |
| Reference correction, boost or wheel sensor steering | Adds up to 2 deg | Bypassed |
| Steering speed cap and ramp (switch), smoothing below 10 mph | Delays and rounds the request | Bypassed |
| Port's speed limits (`apply_steer_angle_limits_vm`, 5 deg a frame) | Clips | Bypassed. The plan is checked against the panda's limits first, and a value that doesn't fit is a stop |
| Strength rule, its 2.1 s build-up, shake filter, hands-off strength | Sets 0.1 to 0.95 from column torque and speed | Bypassed. One fixed strength per run |
| Rounding in the CAN frame | 0.1 deg, 0.004 | Stays. Plans are made in those steps, so nothing is lost |
| Permission: engaged, brake, gear, moving, faults | Lets go | Stays |
| Panda: side force 3.6 m/s2, side jerk 3.6 m/s3, at speed minus 1 m/s, strength up to 1.0 | Refuses the frame | Stays. See the table below |
| USB/SPI and the bus | A few ms, 100 frames a second | Stays, measured |
| Steering motor: dead time, lag, shortfall by strength, own speed limit | The answer we are after | Stays, measured |
| Motor drops the request after about 28 deg in 0.1 s | Lets go for 0.15 s or more | Stays. Plans never pass 20 deg in 0.1 s |
| Give between the motor's angle and the wheel sensor, 0.10 deg per Nm | Wheel turns less | Stays, measured with both sensors |

## What the panda allows (measured by trying frames on its real code)
| mph | 10 | 12 | 15 | 16.5 | 17.5 | 18 | 20 | 30 | 36 | 46 | 56 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| deg/s | 720 | 460 | 270 | 220 | 200 | 180 | 150 | 70 | 50 | 30 | 30 |
| deg | over 370 | over 370 | 269 | 217 | 190 | 179 | 142 | 63 | 45 | 30 | 22 |

So a step at 56 mph can only be a ramp. Road tests use 70% of the panda's rate.

## The tests
Every run is one strength from start to end. Runs alternate left and right, and each pass does every test once.

| Choice | Runs | What |
|---|---|---|
| lot 1: strength | 40 | 10 mph, 90 deg, strength 0.5, 0.7, 0.85, 1.0 |
| lot 2: angle | 30 | 10 mph, strength 1.0, 45, 135 and 170 deg |
| lot 3: turning speed | 20 | 10 mph, 90 deg, strength 1.0, at 60 and 200 deg/s |
| lot 4: 6 mph | 20 | 90 and 170 deg, strength 1.0 |
| lot 5: 15 mph | 20 | 45 and 90 deg at 200 deg/s, strength 1.0. Needs a bigger lot |
| small angles 30, 46 mph | 60 each | 0.2, 0.5 and 1 deg as quick steps, 0.5 and 1 deg at 1 deg/s, strength 0.85 and 0.95. Following the model is mostly corrections this small |
| road 20, 30, 36, 46, 56 mph | 42 each | Out, across, back: 0.5 m/s2 at strength 0.6, 0.75, 0.85, 0.95; 0.8 m/s2 and a 1 Hz sine at 0.85 and 0.95 |
| full strength 30, 46 mph | 15 each | The same at strength 1.0. Only after lot 1's report has been read |

Order: lot 1, then small angles and road at 30 and 46 mph, then lot 2 to 5. The other road speeds only if 30 and 46 don't explain each other.
The wheel sensor reads in steps of 0.1 deg, so a 0.2 deg test needs all its repeats, and its delay means little.

A lot turn holds 1.5 s. A road run takes 4 to 5 s, moves the car 0.45 m sideways and brings it back to its line.
Strength above 0.95 has never been driven. Lot 1 works up to 1.0.

## Doing it
1. Car on, stopped, openpilot not engaged: settings > experiments > raw steering test. Tap to the one you want.
2. Engage and set the speed on the screen. In a lot, steer yourself between runs.
3. Press the star button, then keep your hands just off the wheel, ready. In a lot each run needs a press. On a road they follow each
   other until you press again.
4. Brake, a push on the wheel or the star button lets go at once. It never starts again by itself after that.

A road needs painted lines, no traffic beside you, and a straight stretch. In an empty lot leave 40 m ahead and 15 m to each side.
If the steering motor lets go, all testing ends until the next start.

## The report
`generate_report.py OUTPUT.html SEGMENT_FOLDER...` For each run it works the plan out again and compares it, byte for byte, with what openpilot
asked for (sendcan) and what the panda says went out (bus 129). It also looks for blocked frames, gaps and a second sender. A run counts
only if all of that holds, no hand was felt by the column or the wheel's touch sensor, and the motor stayed on.
`sim.py SUITE OUTPUT.html` does the same with a simulated car.
