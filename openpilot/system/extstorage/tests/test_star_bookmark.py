"""The EV6 star button must never take a process down, whoever starts first, and must only ever note a bookmark.

msgq allows one publisher per service: when a second one opens, the first one's next send raises
MultiplePublishersError, and manager does not restart selfdrived or the UI. These tests take the publisher lists and
the press handlers from the source of both processes and run them on real msgq sockets, one process each.
"""
import ast
import multiprocessing
import sys
import types
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import msgq
import openpilot
from openpilot.system.extstorage import eventmarker

SELFDRIVE = Path(openpilot.__file__).parent / 'selfdrive'
SELFDRIVED = SELFDRIVE / 'selfdrived/selfdrived.py'
UIS = (SELFDRIVE / 'ui/mici/layouts/main.py', SELFDRIVE / 'ui/layouts/main.py')
CTX = multiprocessing.get_context('spawn')


def button(kind, pressed=True):
  return SimpleNamespace(type=kind, pressed=pressed)


def publishers(path: Path) -> list[str]:
  calls = [n for n in ast.walk(ast.parse(path.read_text())) if isinstance(n, ast.Call) and
           isinstance(n.func, ast.Attribute) and n.func.attr == 'PubMaster']
  assert len(calls) == 1, path
  return ast.literal_eval(calls[0].args[0])


def method(path: Path, name: str):
  """The real method from the source file, without importing the drivers and libraries the file needs."""
  found = [n for n in ast.walk(ast.parse(path.read_text())) if isinstance(n, ast.FunctionDef) and n.name == name]
  assert len(found) == 1, (path, name)
  ns = {'messaging': SimpleNamespace(new_message=lambda service, **kw: b'x'),
        # only the first version of the star button called this from step()
        'star_bookmark_pressed': lambda CS: any(b.pressed and b.type == 'altButton2' for b in CS.buttonEvents)}
  exec(compile(ast.Module([found[0]], []), str(path), 'exec'), ns)
  return ns[name]


class Pub:
  def __init__(self, services):
    self.sock = {s: msgq.pub_sock(s) for s in services}

  def send(self, service, msg):
    self.sock[service].send(msg)


def screen_bookmark(path, pub):
  method(path, '_on_bookmark_clicked')(SimpleNamespace(_pm=pub))


def star_press(path, pub):
  CS = SimpleNamespace(buttonEvents=[button('altButton2')])
  method(path, 'step')(SimpleNamespace(
    pm=pub, data_sample=lambda: CS, CP=SimpleNamespace(passive=False), initialized=False, update_events=lambda cs: None,
    update_alerts=lambda cs: None, publish_selfdriveState=lambda cs: pub.send('selfdriveState', b'x')))


def process(path, press, go, out):
  pub = Pub(publishers(path))
  out.put('up')
  go.get()
  try:
    press(path, pub)
    out.put('ok')
  except Exception as e:
    out.put(type(e).__name__)


def press_after_start(order, presser):
  """Starts the processes in order, then presses in one of them. Returns 'ok' or the exception that would kill it."""
  running = {}
  for path in order:
    go, out = CTX.Queue(), CTX.Queue()
    proc = CTX.Process(target=process, args=(path, star_press if path == SELFDRIVED else screen_bookmark, go, out))
    proc.start()
    running[path] = (proc, go, out)
    assert out.get(timeout=30) == 'up'
  try:
    running[presser][1].put(True)
    return running[presser][2].get(timeout=30)
  finally:
    for proc, _, _ in running.values():
      proc.terminate()
      proc.join()


class TestStarPublishers(unittest.TestCase):
  def test_screen_bookmark_survives_the_normal_start_order(self):
    for ui in UIS:
      with self.subTest(ui=ui.parts[-3]):
        self.assertEqual(press_after_start([ui, SELFDRIVED], ui), 'ok')

  def test_star_press_survives_a_late_screen_start(self):
    for ui in UIS:
      with self.subTest(ui=ui.parts[-3]):
        self.assertEqual(press_after_start([SELFDRIVED, ui], SELFDRIVED), 'ok')

  def test_selfdrived_and_the_screen_share_no_service(self):
    for ui in UIS:
      self.assertEqual(set(publishers(SELFDRIVED)) & set(publishers(ui)), set())


class Done(BaseException):
  pass


def recorded_events(ticks) -> list[str]:
  """Runs the real eventmarkerd loop, with one list of carState buttons per tick, and returns the noted event types."""
  noted, feed = [], iter(ticks)
  state = SimpleNamespace(enabled=False, personality='standard')
  car = SimpleNamespace(vEgo=0., aEgo=0., brakePressed=False, gasPressed=False, steeringPressed=False, buttonEvents=[])
  latest = {'carState': SimpleNamespace(logMonoTime=1, carState=car),
            'selfdriveState': SimpleNamespace(selfdriveState=state)}

  def drain(sock):
    if sock != 'carState':
      return []
    try:
      return [SimpleNamespace(carState=SimpleNamespace(buttonEvents=next(feed)))]
    except StopIteration:
      raise Done from None

  messaging = types.ModuleType('openpilot.cereal.messaging')
  messaging.sub_sock = lambda name, conflate=False: name
  messaging.recv_one_or_none = latest.get
  messaging.drain_sock = drain
  cereal = types.ModuleType('openpilot.cereal')
  cereal.messaging = messaging
  hw = types.ModuleType('openpilot.common.hardware.hw')
  hw.Paths = SimpleNamespace(log_root=lambda: '/nonexistent/realdata')
  params = types.ModuleType('openpilot.common.params')
  params.Params = lambda: SimpleNamespace(get=lambda key: None)
  modules = {'openpilot.cereal': cereal, 'openpilot.cereal.messaging': messaging,
             'openpilot.common.hardware.hw': hw, 'openpilot.common.params': params}
  with patch.dict(sys.modules, modules), patch.object(openpilot, 'cereal', cereal, create=True), \
       patch.object(eventmarker, 'RATE_HZ', 1000.), patch.object(eventmarker.signal, 'signal'), \
       patch.object(eventmarker.Journal, 'write', lambda self, events: noted.extend(e['type'] for e in events)):
    try:
      eventmarker.main()
    except Done:
      pass
  return noted


class TestStarIsNoted(unittest.TestCase):
  def test_each_press_notes_one_bookmark(self):
    press, release = [button('altButton2')], [button('altButton2', pressed=False)]
    self.assertEqual(recorded_events([[], press, release, [], press, release]), ['bookmark', 'bookmark'])

  def test_nothing_is_noted_when_the_star_is_on_another_signal(self):
    # the car port then reports no altButton2, whatever is pressed
    others = ('accelCruise', 'decelCruise', 'gapAdjustCruise', 'cancel', 'mainCruise', 'lkas', 'leftBlinker', 'unknown')
    self.assertEqual(recorded_events([[]] + [[button(k)] for k in others]), [])


if __name__ == '__main__':
  unittest.main()
