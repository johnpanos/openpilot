"""Reads the raw steering test out of a recording: proves what was sent, then measures what the car did.

Frames are compared as bytes. Nothing openpilot says about itself is trusted: the plan is worked out again from the test's
name, start and base, and has to be, frame for frame, what openpilot asked for and what the panda says went out on the wire.
"""
import json
from dataclasses import dataclass, field

import numpy as np

from opendbc.car.hyundai.ev6_raw_steering import RawTest, waveform

SENDCAN, ECHO, BLOCKED, WIRE = 'asked', 'sent', 'blocked', 'someone else'
SETTLED_S = 0.25        # the end of a hold that counts as settled
MIN_HOLD_S = 0.5        # shorter holds aren't settled enough to read an error from


@dataclass
class Recording:
  """Times in seconds. steer: {source: (times, 0xCB payloads)}, each payload 24 bytes."""
  records: list[tuple[float, dict]]
  steer: dict[str, tuple[np.ndarray, np.ndarray]]
  motor: tuple[np.ndarray, np.ndarray]    # 0xEA
  wheel: tuple[np.ndarray, np.ndarray]    # 0x125
  touch: tuple[np.ndarray, np.ndarray]    # 0x2AF
  speed: tuple[np.ndarray, np.ndarray]    # m/s


@dataclass
class Run:
  test: RawTest
  t: np.ndarray            # when each frame went out
  plan: np.ndarray         # deg
  base: float
  complete: bool
  result: str              # what the test itself said
  problems: list[str]      # why the command isn't proven, empty when it is
  marks: list[str]         # why the car's answer may not count
  wheel: np.ndarray = field(default_factory=lambda: np.empty(0))   # deg, at t
  motor: np.ndarray = field(default_factory=lambda: np.empty(0))
  torque: np.ndarray = field(default_factory=lambda: np.empty(0))
  speed: np.ndarray = field(default_factory=lambda: np.empty(0))
  measured: dict = field(default_factory=dict)

  @property
  def good(self) -> bool:
    return self.complete and not self.problems and not self.marks


def bits(p: np.ndarray, start: int, n: int) -> np.ndarray:
  x = np.zeros(len(p), np.int64)
  for i in range(start // 8, (start + n - 1) // 8 + 1):
    x |= p[:, i].astype(np.int64) << (8 * (i - start // 8))
  return (x >> (start % 8)) & ((1 << n) - 1)


def signed(x: np.ndarray, n: int) -> np.ndarray:
  return np.where(x >= 1 << (n - 1), x - (1 << n), x)


def command(p: np.ndarray) -> np.ndarray:
  """(state, angle, strength) in CAN steps for each 0xCB payload."""
  return np.stack([bits(p, 28, 4), signed(bits(p, 32, 14), 14), bits(p, 48, 8)], 1)


def between(series, a: float, b: float):
  t, p = series
  i, j = np.searchsorted(t, [a, b])
  return t[i:j], p[i:j]


def _prove(rec: Recording, test: RawTest, rows: list[tuple[float, dict]], complete: bool) -> tuple[np.ndarray, list[str]]:
  problems = []
  first = rows[0][1]
  plan = np.array(waveform(test, first['start'], first['base']))
  n = len(rows)
  if [r['i'] for _, r in rows] != list(range(n)):
    problems.append('steps missing from the record')
  if n > len(plan) or (complete and n != len(plan)):
    problems.append(f'{n} steps recorded, {len(plan)} planned')
  want = np.stack([np.full(n, 2), np.resize(plan, n), np.full(n, test.strength)], 1)
  if any((r['angle'], r['strength']) != (w[1], w[2]) for (_, r), w in zip(rows, want, strict=True)):
    problems.append('the record differs from the plan')
  a, b = rows[0][0], rows[-1][0]
  times, asked, sent = np.empty(0), None, None
  # the request is logged just before its record, the panda's echo after it. An active frame either side belongs to normal steering
  for source, before, after in ((SENDCAN, 0.006, 0.0), (ECHO, 0.006, 0.06)):
    t, p = between(rec.steer[source], a - before, b + after)
    at = _find(command(p), want)
    if at is None:
      problems.append(f'what was {source} differs from the plan')
      continue
    if source == ECHO:
      times, sent = t[at:at + n], p[at:at + n]
      if n > 1 and np.diff(times).max() > 0.035:
        problems.append(f'a gap of {1000 * np.diff(times).max():.0f} ms')
    else:
      asked = p[at:at + n]
  if asked is not None and sent is not None and not np.array_equal(asked, sent):
    problems.append('the bytes sent differ from the bytes asked for')
  for source in (BLOCKED, WIRE):
    t, _ = between(rec.steer[source], a - 0.006, b + 0.06)
    if len(t):
      problems.append(f'{len(t)} steering frames: {source}')
  return times, problems


def _find(have: np.ndarray, want: np.ndarray) -> int | None:
  """Where the whole plan stands in the frames, with nothing in between."""
  for at in range(len(have) - len(want) + 1):
    if np.array_equal(have[at:at + len(want)], want):
      return at
  return None


def _at(series, t: np.ndarray, value) -> np.ndarray:
  k, p = series
  if not len(k):
    return np.full(len(t), np.nan)
  return np.asarray(value(p[np.clip(np.searchsorted(k, t, side='right') - 1, 0, None)]), float)


def find_runs(rec: Recording, tests: dict[str, RawTest]) -> list[Run]:
  groups: dict[tuple[int, str], list[tuple[float, dict]]] = {}
  drive = 0
  last = 0
  for t, r in rec.records:
    if r['run'] < last:
      drive += 1  # the count starts again with every start of openpilot
    last = r['run']
    groups.setdefault((drive * 100000 + r['run'], r['test']), []).append((t, r))
  runs = []
  for (_, name), rows in groups.items():
    stops = [r['why'] for _, r in rows if r['state'] == 'stop']
    rows = [x for x in rows if x[1]['state'] == 'run']
    if not rows:
      continue
    test = tests.get(name)
    if test is None:
      raise ValueError(f'test {name!r} is not in this version of the code: use the version that recorded the drive')
    result = rows[-1][1].get('end') or (stops[0] if stops else 'cut off')
    complete = 'end' in rows[-1][1]
    times, problems = _prove(rec, test, rows, complete)
    t = times if len(times) else np.array([x[0] for x in rows])
    run = Run(test, t, np.array([r['angle'] for _, r in rows]) / 10.0, rows[0][1]['base'] / 10.0, complete, result, problems, [])
    run.wheel = _at(rec.wheel, t, lambda p: signed(bits(p, 24, 16), 16) * 0.1)
    run.motor = _at(rec.motor, t, lambda p: signed(bits(p, 128, 16), 16) * 0.1)
    run.torque = _at(rec.motor, t, lambda p: bits(p, 80, 13) - 4095.0)
    run.speed = _at(rec.speed, t, lambda v: v)
    _mark(rec, run)
    if complete:
      measure(run)
    runs.append(run)
  return runs


def _mark(rec: Recording, run: Run) -> None:
  a, b = run.t[0], run.t[-1]
  if not run.complete:
    run.marks.append(f'stopped: {run.result}')
  elif run.result == 'hand felt':
    run.marks.append('hand felt in the column')
  _, touch = between(rec.touch, a, b)
  if not len(touch):
    run.marks.append('no touch sensor data')
  elif (bits(touch, 16, 3) > 0).any():
    run.marks.append('touch sensor: hand on the wheel')
  _, motor = between(rec.motor, a, b + 0.05)
  if not len(motor) or (bits(motor, 148, 3) != 0).any():
    run.marks.append('steering motor let go')
  if np.isnan(run.wheel).any() or np.isnan(run.speed).any():
    run.marks.append('sensor data missing')


def holds(plan: np.ndarray, base: float) -> list[tuple[int, int, float]]:
  """(first frame, end, angle from base) of every stretch the plan holds still away from the base."""
  edges = np.flatnonzero(np.diff(plan)) + 1
  return [(a, b, plan[a] - base) for a, b in zip(np.r_[0, edges], np.r_[edges, len(plan)], strict=True) if b - a >= 20 and abs(plan[a] - base) > 0.05]


def fit_delay(t: np.ndarray, plan: np.ndarray, wheel: np.ndarray) -> tuple[float, float, float]:
  """Dead time and lag (s) that turn the plan into the wheel, with one free scale. Returns the fit's rms error too, in deg."""
  grid = np.arange(t[0], t[-1], 0.005)
  y = np.interp(grid, t, wheel)
  x = plan[np.clip(np.searchsorted(t, grid, side='right') - 1, 0, None)]  # a frame holds until the next one
  deads, lags = np.arange(0, 31), np.arange(0.01, 0.31, 0.01)
  share = 0.005 / (lags + 0.005)
  late = np.stack([np.r_[np.full(d, x[0]), x[:len(x) - d]] for d in deads], 1)
  state = np.repeat(late[0][:, None], len(lags), 1)
  ff, fy = np.zeros_like(state), np.zeros_like(state)
  for row, now in zip(late, y, strict=True):  # every dead time and lag at once
    state += share * (row[:, None] - state)
    ff += state * state
    fy += state * now
  error = np.sqrt(np.maximum((y @ y - fy ** 2 / np.maximum(ff, 1e-9)) / len(y), 0.0))
  i, j = np.unravel_index(np.argmin(error), error.shape)
  return float(deads[i] * 0.005), float(lags[j]), float(error[i, j])


def measure(run: Run) -> None:
  """Angles are changes from where the wheel was just before the test moved it, so a sensor offset or road crown drops out."""
  moves = np.flatnonzero(np.abs(run.plan - run.base) > 0.05)
  still = np.flatnonzero(np.abs(run.plan - run.base) <= 0.05)
  start = next((i for i in moves if i > 0 and abs(run.plan[i - 1] - run.base) <= 0.05 and i >= 40), None)
  if start is None or not len(still):
    run.marks.append('nothing to measure')
    return
  zero = slice(max(start - 20, 0), start)
  wheel, motor, plan = run.wheel - run.wheel[zero].mean(), run.motor - run.motor[zero].mean(), run.plan - run.base
  m = run.measured
  if run.test.kind != 'sine':
    m['holds'] = []
    for a, b, angle in holds(run.plan, run.base):
      end = slice(b - int(SETTLED_S * 100), b)
      side = np.sign(angle)
      settled = (b - a) >= MIN_HOLD_S * 100
      w = wheel[end].mean()
      # past the settled angle in the hold itself; for a hold too short to settle, past the angle asked
      over = max((side * wheel[a:b]).max() - (side * w if settled else abs(angle)), 0.0)
      m['holds'].append({'side': 'left' if side > 0 else 'right', 'asked': abs(angle), 'settled': bool(settled), 'wheel': side * w,
                         'motor': side * motor[end].mean(), 'short': abs(angle) - side * w, 'over': over})
  m['dead'], m['lag'], m['fit'] = fit_delay(run.t[start - 20:], plan[start - 20:], wheel[start - 20:])
  m['delay'] = m['dead'] + m['lag']
  rate = (run.wheel[10:] - run.wheel[:-10]) / np.maximum(run.t[10:] - run.t[:-10], 0.05)
  m['fastest'] = float(np.abs(rate).max())


def load_records(messages: list[tuple[float, bytes]]) -> list[tuple[float, dict]]:
  out = []
  for t, data in messages:
    r = json.loads(data)
    if r.get('v') != 1:
      raise ValueError('this recording was made by another version of the raw steering test')
    out.append((t, r))
  return out
