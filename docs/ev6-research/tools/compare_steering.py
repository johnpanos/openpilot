"""Run the steering file you drove and the changed one side by side. Reads only; never talks to a car.

  python compare_steering.py --tree TREE --old OLD_FILE                    simulated turns, checked by the real panda code
  python compare_steering.py --tree TREE --old OLD_FILE --recorded X.npz   the same comparison on recorded drives

TREE is an opendbc checkout with the change applied; OLD_FILE is ev6_long_lateral.py before the change.
X.npz holds 100 Hz rows: t, sent, mode, gain, wheel, flt, carState.{vEgo,vEgoRaw,steeringTorque,steeringPressed,
brakePressed,steerFaultTemporary,standstill}, carControl.{latActive,enabled,steeringAngleDeg,curvature}, and rt (route).
"""
import argparse
import importlib.util
import math
import sys
from types import SimpleNamespace

import numpy as np

p = argparse.ArgumentParser()
p.add_argument('--tree', required=True)
p.add_argument('--old', required=True)
p.add_argument('--recorded')
args = p.parse_args()
sys.path.insert(0, args.tree)

from opendbc.car.hyundai import ev6_long_lateral as new_mod
from opendbc.car.hyundai.hyundaicanfd import CanBus
from opendbc.car.hyundai.tests.test_ev6_long_lateral import make_cc, make_cs
from opendbc.car.hyundai.tests.test_ev6_long_profile import wind_cp

spec = importlib.util.spec_from_file_location('old_lateral', args.old)
old_mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old_mod)
CP = wind_cp()
MODS = {'old': old_mod, 'new': new_mod}
STEP, FAST, WIN = 2.33, 280.0, 12  # deg/frame reported check; deg/s and frames of the recorded dropouts


def lateral(kind):
  return MODS[kind].WindLateral(CP, CanBus(CP))


def rates(sent, ok):
  """Step per frame and mean rate over 0.12 s, only inside unbroken active runs."""
  step = np.abs(np.diff(sent, prepend=sent[:1]))
  step[~(ok & np.r_[False, ok[:-1]])] = 0
  run = np.convolve(ok, np.ones(WIN + 1), 'full')[:len(ok)] > WIN
  fast = np.zeros(len(sent))
  fast[WIN:] = np.abs(sent[WIN:] - sent[:-WIN]) / (WIN * .01)
  fast[~run] = 0
  return step, fast


def model_curve(points):
  """Smooth raised-cosine moves through (time, angle) points."""
  def f(t):
    for (t0, a0), (t1, a1) in zip(points, points[1:]):
      if t < t1:
        return a0 + (a1 - a0) * (1 - math.cos(math.pi * np.clip((t - t0) / (t1 - t0), 0, 1))) / 2
    return points[-1][1]
  return f


def simulate():
  from opendbc.safety.tests.test_hyundai_ev6_hda2_long import TestHyundaiEv6Hda2Long as Panda
  turns = {'120 deg in 1.2 s, 12 mph': (12, [(.5, 0), (1.7, 120)]), '120 deg in 0.7 s, 12 mph': (12, [(.5, 0), (1.2, 120)]),
           '170 deg in 1.8 s, 11 mph': (11, [(.5, 0), (2.3, 170)]), '170 deg in 1.2 s, 11 mph': (11, [(.5, 0), (1.7, 170)]),
           '170 deg in 1.8 s, 7 mph': (7, [(.5, 0), (2.3, 170)]), '100 to -60 deg in 1.0 s, 12 mph': (12, [(.5, 0), (2, 100), (3, -60)]),
           '80 deg in 1.5 s, 20 mph': (20, [(.5, 0), (2, 80)])}
  print(f"{'turn':32s} {'servo':5s} {'':3s} {'step':>5s} {'>2.33':>5s} {'deg/s':>5s} {'sensor':>6s} {'strength':>8s} {'delay':>6s} {'refused':>7s}")
  for name, (mph, pts) in turns.items():
    v, f = mph * .44704, model_curve([(x + 2.5, y) for x, y in pts])  # 2.5 s for the strength to build first
    for wn, dead, noise in ((17.5, 4, 0.), (40., 8, 0.), (40., 8, 1.)):  # both add up to the 120 ms measured on this car
      for kind in MODS:
        lat, rng = lateral(kind), np.random.default_rng(1)
        car = Panda('test_exact_selector')
        car.setUpClass()
        car.setUp()
        car._start_ownership(v)
        lat.update(make_cc(lat=False), make_cs(v_ego=v), 0, frame=0)
        th = om = w = wv = tq = 0.
        sent, wheel, gains, refused, tpk, held, ref = [], [], [], 0, [], 0., []
        late = [0.] * dead
        for i in range(650):
          if i % 5 == 0:
            held = f(i * .01) + noise * rng.standard_normal() * (f(i * .01) != 0)
          cs = make_cs(v_ego=v, angle=th, torque=tq / .005)
          active = lat.update(make_cc(angle_deg=held), cs, i * 10_000_000, frame=i + 1)
          c = round(lat.apply_angle_last, 1)
          car._rx(car._angle_meas_msg(round(th, 1)))
          car._rx(car._speed_msg(v))
          refused += not car._tx(car._angle_cmd_msg(c, active, ADAS_ACIAnglTqRedcGainVal=lat.gain_last))
          late.append(c)
          got = late.pop(0)
          for _ in range(10):  # position servo, torsion bar, steering wheel: assumed values, not measured on the EV6
            om += (wn * wn * (got - th) - 1.4 * wn * om) * .001
            th += om * .001
            tq = 2.53 * (th - w) + .021 * (om - wv)
            wv += tq / .048 * 57.3 * .001
            w += wv * .001
          sent.append(c); wheel.append(th); gains.append(lat.gain_last); tpk.append(abs(tq) / .005); ref.append(f(i * .01))
        s = np.array(sent)
        step, fast = rates(s, np.ones(len(s), bool))
        half = pts[-1][1] / 2 if len(pts) == 2 else 20.
        a = int(pts[-2][0] * 100) + 250
        sg = np.sign(pts[-1][1] - pts[-2][1])
        when = lambda x: a + np.argmax(sg * (np.array(x[a:]) - half) > 0)
        print(f"{name:32s} {wn / 6.28:.0f}Hz{'~' if noise else ' '} {kind} {step.max():5.1f} {(step > STEP).sum():5d} {fast.max():5.0f} "
              f"{max(tpk):6.0f} {min(gains[250:]):8.2f} {(when(wheel) - when(ref)) * 10:4d}ms {refused:7d}")


def recorded(path):
  z = np.load(path)
  c = {k: z[k] for k in z.files}
  t, rt = c['t'], c.get('rt', np.full(len(c['t']), 'all'))
  num = lambda k: np.nan_to_num(c[k].astype(float))
  new_run = np.r_[True, (np.diff(t) > .03) | (np.diff(t) < 0) | (rt[1:] != rt[:-1])]
  starts = np.flatnonzero(new_run)
  out = {k: np.full(len(t), np.nan) for k in MODS}
  act = {k: np.zeros(len(t), bool) for k in MODS}
  cols = {k: num(k) for k in ('sent', 'gain', 'wheel', 'mode', 'flt', 'carState.vEgo', 'carState.vEgoRaw', 'carState.steeringTorque',
                              'carState.steeringPressed', 'carState.brakePressed', 'carState.steerFaultTemporary', 'carState.standstill',
                              'carControl.latActive', 'carControl.enabled', 'carControl.steeringAngleDeg', 'carControl.curvature')}
  from opendbc.car.structs import CarState
  for kind in MODS:
    for a, b in zip(starts, np.r_[starts[1:], len(t)]):
      lat = lateral(kind)
      lat.apply_angle_last, lat.gain_last, lat.smooth.x = cols['sent'][a], cols['gain'][a], cols['sent'][a]
      if kind == 'new':
        lat.ramp.reset(cols['sent'][a])
      for i in range(a, b):
        g = lambda k: cols['carState.' + k][i]
        o = SimpleNamespace(vEgo=g('vEgo'), vEgoRaw=g('vEgoRaw'), steeringTorque=g('steeringTorque'), gasPressed=False,
                            steeringPressed=g('steeringPressed') > 0, brakePressed=g('brakePressed') > 0, gearShifter=CarState.GearShifter.drive,
                            standstill=g('standstill') > 0, canValid=True, canTimeout=False, leftBlinker=False, rightBlinker=False,
                            steeringRateDeg=0., steerFaultTemporary=g('steerFaultTemporary') > 0, steerFaultPermanent=False)
        cs = SimpleNamespace(out=o, angle_steering_angle=cols['wheel'][i], angle_steering_fault=cols['flt'][i] in (1, 2, 3), angle_reference=None)
        cc = SimpleNamespace(enabled=cols['carControl.enabled'][i] > 0, latActive=cols['carControl.latActive'][i] > 0,
                             actuators=SimpleNamespace(steeringAngleDeg=cols['carControl.steeringAngleDeg'][i], curvature=cols['carControl.curvature'][i]))
        act[kind][i] = lat.update(cc, cs, int(t[i] * 1e9), i)
        out[kind][i] = round(lat.apply_angle_last, 1)
  real = cols['mode'] == 2
  print('First check that the old file reproduces what the car really sent. Do not trust a route with a low match.')
  for r in np.unique(rt):
    m = (rt == r) & real & act['old']
    if m.any():
      d = np.abs(out['old'] - cols['sent'])[m]
      print(f'  {r}: {m.sum() / 100:.0f} s, within 0.1 deg {np.mean(d < .15) * 100:.0f}%, within 0.5 deg {np.mean(d < .55) * 100:.0f}%, worst {d.max():.1f}')
  series = {'sent': (cols['sent'], real), 'old': (out['old'], act['old']), 'new': (out['new'], act['new'])}
  mph = cols['carState.vEgoRaw'] / .44704
  for lo, hi in ((0, 10), (10, 16), (16, 25), (25, 32)):
    for k, (s, ok) in series.items():
      step, fast = rates(s, ok & ~new_run)
      m = (mph >= lo) & (mph < hi) & ok
      if m.any():
        both = m & act['old'] & act['new']
        print(f'{lo:2d}-{hi} mph {k:4s} {m.sum() / 6000:5.1f} min, step max {step[m].max():.1f}, over 2.33: {(step[m] > STEP).sum()}, '
              f'0.12 s rate max {fast[m].max():.0f}, frames over 280: {(fast[m] > FAST).sum()}'
              + (f', new-old p99 {np.percentile(np.abs(out["new"] - out["old"])[both], 99):.1f} deg' if k == 'new' and both.any() else ''))
  drops = np.flatnonzero((np.diff((cols['flt'] == 2).astype(int), prepend=0) == 1) & (np.r_[False, real[:-1]]))
  for i in drops:
    w = slice(max(i - 30, 0), i)
    print(f'dropout {rt[i]} t={t[i]:.2f} {mph[i]:.0f} mph, fastest 0.12 s before it:',
          ', '.join(f'{k} {rates(s, ok & ~new_run)[1][w].max():.0f} deg/s' for k, (s, ok) in series.items()))


recorded(args.recorded) if args.recorded else simulate()
