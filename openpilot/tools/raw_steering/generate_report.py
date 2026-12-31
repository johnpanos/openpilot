#!/usr/bin/env python3
"""Report of a raw steering test drive.

  python openpilot/tools/raw_steering/generate_report.py OUTPUT.html SEGMENT_FOLDER... (or a route name)

Each segment folder holds an rlog.zst. Several drives can go in one report: good runs of the same test are put together.
"""
import argparse
import base64
import html
import io
import os
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path

import matplotlib
import numpy as np

from opendbc.car.hyundai.ev6_raw_steering import RawSteering
from opendbc.car.hyundai.tests.test_ev6_long_lateral import wind_lateral
from openpilot.tools.raw_steering.analysis import BLOCKED, ECHO, SENDCAN, WIRE, Recording, Run, find_runs, load_records

matplotlib.use('Agg')
import matplotlib.pyplot as plt

EMPTY = {SENDCAN: 24, ECHO: 24, BLOCKED: 24, WIRE: 24, 'motor': 24, 'wheel': 16, 'touch': 8}
CAR = {(1, 0xEA): 'motor', (1, 0x125): 'wheel', (1, 0x2AF): 'touch', (1, 0xCB): WIRE, (129, 0xCB): ECHO, (193, 0xCB): BLOCKED}


def known_tests():
  lateral = wind_lateral()
  return {t.name: t for s in RawSteering(lateral.VM, lateral.params).suites.values() for t in s.tests}


def read_segment(path: str):
  from openpilot.tools.lib.logreader import LogReader
  got = {k: ([], []) for k in EMPTY}
  records, speed = [], ([], [])
  for m in LogReader(path):
    kind = m.which()
    t = m.logMonoTime / 1e9
    if kind in ('can', 'sendcan'):
      for c in getattr(m, kind):
        name = CAR.get((c.src, c.address)) if kind == 'can' else (SENDCAN if (c.src, c.address) == (1, 0xCB) else None)
        if name is not None and len(c.dat) == EMPTY[name]:
          got[name][0].append(t)
          got[name][1].append(bytes(c.dat))
    elif kind == 'carState':
      speed[0].append(t)
      speed[1].append(m.carState.vEgoRaw)
    elif kind == 'customReservedRawData0':
      records.append((t, bytes(m.customReservedRawData0)))
  return records, {k: (np.array(a), b''.join(b)) for k, (a, b) in got.items()}, (np.array(speed[0]), np.array(speed[1]))


def join(parts) -> Recording:
  parts = sorted((p for p in parts if len(p[2][0])), key=lambda p: p[2][0][0])
  if not parts:
    raise SystemExit('no driving data in there')
  series = {k: (np.concatenate([p[1][k][0] for p in parts]), np.frombuffer(b''.join(p[1][k][1] for p in parts), np.uint8).reshape(-1, w))
            for k, w in EMPTY.items()}
  return Recording(load_records([r for p in parts for r in p[0]]), {k: series[k] for k in (SENDCAN, ECHO, BLOCKED, WIRE)}, series['motor'],
                   series['wheel'], series['touch'], (np.concatenate([p[2][0] for p in parts]), np.concatenate([p[2][1] for p in parts])))


def spread(values) -> str:
  v = np.asarray(values, float)
  if not len(v):
    return '-'
  return f'{v.mean():.2f} <small>&plusmn;{v.std(ddof=1):.2f} ({v.min():.2f} to {v.max():.2f})</small>' if len(v) > 1 else f'{v[0]:.2f}'


def table(head, rows) -> str:
  return '<div class=scroll><table><tr>' + ''.join(f'<th>{h}</th>' for h in head) + '</tr>' + \
    ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in rows) + '</table></div>'


def summary(runs: list[Run]) -> list[list[str]]:
  rows = []
  groups = defaultdict(list)
  for r in runs:
    if r.good and r.measured:
      groups[r.test.mph, r.test.kind, abs(r.test.angle), r.test.rate, r.test.strength].append(r)
  for (mph, kind, angle, rate, strength), rs in sorted(groups.items()):
    for side in (('left', 'right') if kind != 'sine' else ('both',)):
      hs = [h for r in rs for h in r.measured.get('holds', []) if h['side'] == side]
      settled = [h for h in hs if h['settled']]
      mine = [r for r in rs if kind != 'turn' or (r.test.angle > 0) == (side == 'left')]
      if not mine:
        continue
      rows.append([f'{mph:g}', {'turn': 'turn', 'swing': 'swing', 'sine': 'sine'}[kind], f'{angle / 10:.1f}', f'{rate * 10:.0f}', f'{strength / 250:.2f}',
                   side, len(mine), spread([h['short'] for h in settled]), spread([100 * h['wheel'] / h['asked'] for h in settled]),
                   spread([h['over'] for h in hs]), spread([1000 * r.measured['delay'] for r in mine]), spread([r.measured['fastest'] for r in mine])])
  return rows


def plot(runs: list[Run]) -> str:
  fig, ax = plt.subplots(2, 1, figsize=(9, 5), sharex=True, height_ratios=[3, 1])
  for n, r in enumerate(runs):
    t = r.t - r.t[0]
    ax[0].step(t, r.plan - r.base, 'k', lw=1, where='post', label='sent' if not n else None)
    ax[0].plot(t, r.wheel - r.wheel[:40].mean(), color='#1a73b8', lw=.9, alpha=.8, label='wheel sensor' if not n else None)
    ax[1].plot(t, r.torque, color='#888', lw=.7)
  ax[0].set_ylabel('deg from straight')
  ax[0].legend(frameon=False)
  ax[1].set_ylabel('column torque')
  ax[1].set_xlabel('s')
  for a in ax:
    a.spines[['top', 'right']].set_visible(False)
    a.grid(alpha=.25)
  fig.tight_layout()
  buf = io.BytesIO()
  fig.savefig(buf, format='png', dpi=80)
  plt.close(fig)
  return f"<img src='data:image/png;base64,{base64.b64encode(buf.getvalue()).decode()}'>"


STYLE = """<!DOCTYPE html><meta charset=utf-8><meta name=viewport content='width=device-width'><title>Raw steering test</title><style>
body{font:15px/1.5 system-ui;max-width:1080px;margin:2em auto;padding:0 1em;color:#222;background:#fff}table{border-collapse:collapse;white-space:nowrap}
td,th{padding:4px 10px;border-bottom:1px solid #ddd;text-align:left;font-variant-numeric:tabular-nums}small{color:#666}.scroll{overflow-x:auto}
.bad{color:#b3261e}.ok{color:#18794e}img{max-width:100%}</style>"""


def write_report(rec: Recording, output: str, title: str) -> list[Run]:
  runs = find_runs(rec, known_tests())
  proven = [r for r in runs if not r.problems]
  good = [r for r in runs if r.good]
  frames = sum(len(r.plan) for r in proven)
  parts = [STYLE, f'<h1>Raw steering test</h1><p>{html.escape(title)}</p>',
           f"<p class={'ok' if len(proven) == len(runs) and runs else 'bad'}><b>Command proven unchanged in {len(proven)} of {len(runs)} runs</b> ",
           f'({frames} frames: planned, asked for and sent on the wire are the same, bit for bit, with none missing, blocked or from another sender).</p>',
           f'<p>{len(good)} runs count. The others are listed below with the reason.</p>',
           '<p>Mean, &plusmn; standard deviation and range. Short: how far the wheel sensor settles from the angle sent. ',
           'Past: furthest beyond its settled angle, or beyond the angle sent when the hold is too short to settle. Delay: dead time plus lag, fitted.</p>',
           table(['mph', 'test', 'deg', 'sent deg/s', 'strength', 'side', 'runs', 'short, deg', 'reached, %', 'past, deg', 'delay, ms', 'fastest wheel, deg/s'],
                 summary(runs)), '<h2>Runs that do not count</h2>']
  bad = [r for r in runs if not r.good]
  rows = [[html.escape(r.test.name), f"<span class={'bad' if r.problems else 'ok'}>{html.escape('; '.join(r.problems) or 'proven')}</span>",
           html.escape('; '.join(r.marks) or '-')] for r in bad]
  parts.append(table(['test', 'command', 'why'], rows) if bad else '<p>None.</p>')
  parts.append('<h2>Every good run</h2>')
  by_test = defaultdict(list)
  for r in good:
    by_test[r.test.name].append(r)
  for name, rs in sorted(by_test.items()):
    parts.append(f'<h3>{html.escape(name)}, {len(rs)} runs</h3>{plot(rs)}')
  Path(output).write_text('\n'.join(parts))
  print(f'{len(runs)} runs, {len(proven)} proven, {len(good)} good: {output}')
  return runs


if __name__ == "__main__":
  parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
  parser.add_argument('output')
  parser.add_argument('segments', nargs='+')
  args = parser.parse_args()
  logs = [os.path.join(s, 'rlog.zst') if os.path.isdir(s) else s for s in args.segments]
  with Pool(min(len(logs), 8)) as pool:
    write_report(join(pool.map(read_segment, logs)), args.output, ', '.join(sorted({Path(s).name.rsplit('--', 1)[0] for s in args.segments})))
