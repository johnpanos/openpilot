# One branch, and how to keep it

All EV6 work lives in one branch. New ideas go in it behind a switch, not on a branch of their own.

## Experiments
Settings > experiments. All start off. They can be changed while openpilot is not engaged, with the car on or off, and are locked while it is engaged. The page shows what the drive really uses. A recording has an `ev6_experiments` line in logMessage (rlog) at the start, at every change and twice a minute: use that to tell what was on, not initData, which has the start only.

| Switch | Setting | Off means |
|---|---|---|
| Steering speed cap | EV6CommandCap | Up to 500 deg/s, as driven |
| Steering shake filter | EV6TorqueFilter | Raw torque sensor, as driven |
| Wheel sensor steering | EV6StrongSteering (name kept from a removed switch) | The driven boost |
| Hands-off strength | EV6SpeedLimit (name kept from a removed switch) | Strength up to 0.85, 0.95 on the freeway |
| Steadier stops | EV6SteadyStops | The model's own braking |
| Start at the speed limit | EV6LimitStart | The usual starting speed |
| Star button sets the limit | EV6StarLimit | The star button only bookmarks |
| Raw steering test | None: a choice in memory, off at every start | openpilot's own steering, bit for bit |

The raw test isn't a saved setting on purpose, so a restart can never bring it back. It sends planned steering straight to the car:
read `openpilot/tools/raw_steering/README.md` before using it. A run ignores the steering switches above.

Any mix may be on: the panda accepts all sixteen steering combinations. Drive a new one alone first.

**Adding one:** a line in `selfdrive/car/ev6_experiments.py`, a key in `params_keys.h`, code that does nothing when it is
off, and a test that proves that. When it has proven itself, make it the default and delete the switch.

**Experiments that can't run together:** put them in one `Choice` in `ev6_experiments.py`. The comma's page and the phone then show one
setting with an Off. `enabled()` is the only thing the driving code asks, and it says no to both if two are saved as on, whether that came
from the phone, a restart or an old install: that is the driven behavior. Changing over turns the old one off first. Use a `Choice` only
when the code or the car can't do both. "Not driven together" is no reason.

Every pair today:

| Pair | Together? |
|---|---|
| Speed cap + shake filter | Yes. Both change how the wheel gives way, so drive one first |
| Speed cap + wheel sensor steering | Yes. The correction waits while the cap holds the angle back |
| Speed cap + hands-off strength | Yes. One is the angle, the other the strength |
| Shake filter + wheel sensor steering | Yes. The correction has its own hand check on the raw sensor |
| Shake filter + hands-off strength | Yes. The added strength uses the raw sensor and its own hand check |
| Wheel sensor steering + hands-off strength | Yes, but both close the same gap. In replay the two together overshot a little more at 22-36 mph (0.79 against 0.73 deg) |
| Star button sets the limit + any | Yes. It acts only on a press. While a raw steering test is chosen, the button belongs to that |
| Start at the speed limit + any | Yes. It only acts at the moment of engaging |
| Steadier stops + any | Yes. It only brakes |
| Raw steering test + any | Yes. All sixteen steering combinations send the same frames in a run, and none is changed, so there is nothing to restore |
| Raw steering test + joystick or maneuver modes | **No.** They use the same messages or replace the steering process. The test won't start and says why |

**No switch:** bug fixes (star button, cruise echo, startup), the phone link (pairing, status, settings and copying drives; it doesn't drive), and anything needing a different panda limit.

**Can't be switched:** the upstream base, AGNOS, the panda firmware, the Jetlink version, the driving model that ships
with the base, and the shape of messages and settings. Those change for everyone who installs the branch, and the comma has to compile after them.

## Rebasing
Follow upstream's **releases**, not its development code. The base is 1.0, with opendbc at the commit it pins. When a release
comes out:
1. Fetch the release tag, openpilot and the opendbc commit it pins.
2. Rebase opendbc first: `git rebase --onto <pinned> <old base>`. Then openpilot, pointing at the new opendbc.
3. Check that Jetlink's version reads the release's model files.
4. Read upstream's changes to AGNOS, the panda and `selfdrive/controls`.
5. Run every check below. Then install parked, at home, on Wi-Fi, keeping the old version.

## How it reaches the car
The comma follows this branch on GitHub. It checks while parked, downloads a new commit, and switches at its next restart.
On a phone's hotspot it only downloads after three days without an update, or when asked on the comma. Updates have to be on (DisableUpdates 0).
It then compiles, so the first start after an update is slow. **A push is an install**: push only what has passed every
check below. The comma keeps the previous version until the new one has started.

## Checks that must pass
| Check | Command |
|---|---|
| Build, with panda firmware | `scons` |
| Main tests | `tools/test_runner.py -j1` |
| Car and panda tests | `python -m unittest discover -s opendbc -t .` in opendbc_repo |
| Replay | `selfdrive/test/process_replay/test_processes.py` |
| Switches off equals the driven steering | `test_ev6_long_lateral.py`, never edited for an experiment |
| Build and start on the new AGNOS | AGNOS container |

Main tests sometimes stop with "queue.empty()" in Params. That is an upstream bug; run them again.
