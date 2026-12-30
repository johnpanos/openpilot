"""The comma's side of the phone link: JSON and recordings over HTTPS, both sides checked by certificate.

Without a paired certificate the only thing that answers is POST /v1/pair, and only with an open one-time code. There is
no request that engages, steers, sets a speed or writes a setting by raw name. Recordings are only read while nothing
holds them (see state.hold_reason): the moment a drive starts, open transfers are cut and new ones refused.
"""
from __future__ import annotations

import json
import os
import re
import socket
import ssl
import threading
import time
from collections.abc import Callable
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any
from urllib.parse import unquote

from openpilot.system.companion.drives import Drives, Stopped
from openpilot.system.companion.pairing import Identity, Pairing, Phones, clean_name
from openpilot.system.companion.settings_list import Refused, Settings
from openpilot.system.companion.state import PORT, PROTOCOL, CommaState, StateHolder, hold_reason

CHUNK = 256 * 1024
MAX_BODY = 64 * 1024
MAX_CONNECTIONS = 16
IDLE_TIMEOUT_S = 20.0
STRANGER_TIMEOUT_S = 5.0
HEARTBEAT_S = 5.0

HOLD_TEXT = {'driving': 'The comma is driving', 'recording': 'The comma is finishing a recording',
             'low_battery': 'Waiting to save the car battery', 'hot': 'Waiting for the comma to cool down',
             'low_memory': 'Waiting for the comma to free memory'}


class Transfers:
  """Open recording transfers, so they can all be cut at once, and how fast they go."""

  def __init__(self, clock: Callable[[], float] = time.monotonic):
    self.clock = clock
    self._lock = threading.Lock()
    self._open: set[socket.socket] = set()
    self.total = 0
    self.last: float | None = None

  def add(self, sock: socket.socket) -> None:
    with self._lock:
      self._open.add(sock)

  def remove(self, sock: socket.socket) -> None:
    with self._lock:
      self._open.discard(sock)

  def sent(self, n: int) -> None:
    with self._lock:
      self.total += n
      self.last = self.clock()

  @property
  def copying(self) -> bool:
    return self.last is not None and self.clock() - self.last < 3.0

  def cut(self) -> None:
    with self._lock:
      for sock in self._open:
        try:
          # Not SSLSocket.shutdown: that drops the TLS layer first, and the sending thread would go on in plain text.
          socket.socket.shutdown(sock, socket.SHUT_RDWR)
        except OSError:
          pass
      self._open.clear()


class Service:
  """Everything a request can reach."""

  def __init__(self, identity: Identity, phones: Phones, drives: Drives, settings: Settings, holder: StateHolder,
               storage: Callable[[], tuple[int, int]], name: str = 'comma', port: int = PORT):
    self.identity, self.phones, self.drives, self.settings = identity, phones, drives, settings
    self.holder, self.storage, self.name = holder, storage, name
    self.pairing = Pairing(identity, port=port)
    self.transfers = Transfers()
    self.streams: dict[int, str] = {}  # open event streams -> phone
    self._recording = (float('-inf'), False)
    self._context_lock = threading.Lock()
    self.context = self._make_context()

  def _make_context(self) -> ssl.SSLContext:
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.minimum_version = ssl.TLSVersion.TLSv1_3
    ctx.num_tickets = 0  # no resumption: every connection shows its certificate
    ctx.load_cert_chain(self.identity.path)
    ctx.verify_mode = ssl.CERT_OPTIONAL  # none at all is a phone that wants to pair; an unknown one fails the handshake
    known = self.phones.certificates()
    if known:
      ctx.load_verify_locations(cadata=known)
    return ctx

  def phones_changed(self) -> None:
    with self._context_lock:
      self.context = self._make_context()

  def forget(self, phone: str) -> None:
    if self.phones.forget(phone):
      self.phones_changed()

  def hold(self) -> str | None:
    """Why recordings can't be read now. Looks for an open recording at most twice a second."""
    reason = hold_reason(self.holder.get())
    if reason is not None:
      return reason
    at, recording = self._recording
    now = time.monotonic()
    if now - at > 0.5:
      recording = self.drives.recording()
      self._recording = (now, recording)
    return 'recording' if recording else None

  def check_hold(self) -> None:
    reason = self.hold()
    if reason is not None:
      raise Stopped(reason)

  def status(self) -> dict[str, Any]:
    s: CommaState = self.holder.get()
    free, total = self.storage()
    return {'protocol': PROTOCOL, 'name': self.name, 'state': s.driving, 'hold': self.hold(),
            'free_bytes': free // 10**8 * 10**8, 'total_bytes': total,
            'temp_c': None if s.temp_c is None else round(s.temp_c), 'thermal': s.thermal, 'network': s.network,
            'metered': s.metered, 'model': s.model, 'ssd': s.ssd, 'alerts': list(s.alerts),
            'version': s.versions.get('version', '')}


class Handler(BaseHTTPRequestHandler):
  protocol_version = 'HTTP/1.1'
  server_version = 'companion'
  sys_version = ''
  disable_nagle_algorithm = True
  server: Server
  phone: str | None = None

  def setup(self) -> None:
    self.request.settimeout(STRANGER_TIMEOUT_S)
    self.request.do_handshake()
    der = self.request.getpeercert(binary_form=True)
    if der:
      from openpilot.system.companion.pairing import fingerprint
      self.phone = fingerprint(der)
      self.request.settimeout(IDLE_TIMEOUT_S)
    super().setup()

  def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
    pass

  # --- answers

  def _json(self, status: int, body: dict[str, Any]) -> None:
    data = json.dumps(body, separators=(',', ':')).encode()
    self.send_response(status)
    self.send_header('Content-Type', 'application/json')
    self.send_header('Content-Length', str(len(data)))
    self.end_headers()
    self.wfile.write(data)

  def _error(self, status: int, code: str, message: str) -> None:
    self._json(status, {'error': code, 'message': message})

  def _held(self, reason: str) -> None:
    self._error(503, reason, HOLD_TEXT.get(reason, 'The comma is busy'))

  def _body(self) -> dict[str, Any] | None:
    try:
      length = int(self.headers.get('Content-Length', ''))
    except ValueError:
      length = -1
    if not 0 <= length <= MAX_BODY:
      self.close_connection = True
      self._error(400, 'bad_request', 'Missing or too large')
      return None
    try:
      body = json.loads(self.rfile.read(length))
    except ValueError:
      body = None
    if not isinstance(body, dict):
      self._error(400, 'bad_request', 'Not a JSON object')
      return None
    return body

  # --- routing

  def _route(self, method: str) -> None:
    service = self.server.service
    path = self.path.partition('?')[0]
    if (method, path) == ('POST', '/v1/pair'):
      self._pair()
      return
    if not service.phones.known(self.phone):  # also a phone forgotten while its connection was open
      self.close_connection = True
      self._error(401, 'not_paired', 'Pair this phone on the comma')
      return
    for m, pattern, handler in ROUTES:
      match = re.fullmatch(pattern, path)
      if match and m == method:
        try:
          handler(self, *[unquote(g) for g in match.groups()])
        except Stopped as e:
          self._held(str(e))
        except Refused as e:
          self._error(e.status, e.code, e.message)
        return
    self.close_connection = True
    self._error(404, 'not_found', 'No such request')

  def do_GET(self) -> None:
    self._route('GET')

  def do_PUT(self) -> None:
    self._route('PUT')

  def do_POST(self) -> None:
    self._route('POST')

  # --- requests

  def _pair(self) -> None:
    service = self.server.service
    body = self._body()
    if body is None:
      return
    if service.holder.get().started:
      self._error(403, 'driving', 'Pair with the car off')
      return
    if not service.pairing.redeem(str(body.get('code', ''))):
      self._error(403, 'bad_code', 'That code is wrong or expired. Show a new one on the comma')
      return
    try:
      phone = service.phones.add(clean_name(body.get('name', '')), str(body.get('certificate', '')), time.time())  # noqa: TID251
    except (ValueError, ssl.SSLError):
      self._error(400, 'bad_certificate', 'The comma cannot use this phone')
      return
    service.phones_changed()
    self._json(200, {'id': phone, 'name': service.name, 'protocol': PROTOCOL})

  def _unpair(self) -> None:
    assert self.phone is not None
    if self._body() is None:
      return
    self.server.service.forget(self.phone)
    self.close_connection = True
    self._json(200, {})

  def _status(self) -> None:
    self._json(200, self.server.service.status())

  def _settings(self) -> None:
    self._json(200, self.server.service.settings.rows(self.server.service.holder.get()))

  def _put_setting(self, key: str) -> None:
    body = self._body()
    if body is None:
      return
    service = self.server.service
    self._json(200, {'row': service.settings.write(key, body.get('value'), body.get('seen'), service.holder.get)})

  def _drives(self) -> None:
    self._json(200, {'drives': self.server.service.drives.list()})

  def _files(self, segment: str) -> None:
    service = self.server.service
    service.check_hold()
    files = service.drives.files(segment, service.check_hold)
    if files is None:
      self._error(404, 'gone', 'The comma no longer has this recording')
      return
    self._json(200, {'files': files})

  def _file(self, segment: str, name: str) -> None:
    service = self.server.service
    service.check_hold()
    match = re.fullmatch(r'bytes=(\d{1,18})-', self.headers.get('Range', 'bytes=0-'))
    f = service.drives.open(segment, name)
    if f is None:
      self._error(404, 'gone', 'The comma no longer has this recording')
      return
    with f:
      size = f.seek(0, 2)
      offset = int(match[1]) if match else -1
      if not 0 <= offset <= size:
        self._error(416, 'bad_range', 'No such position in the file')
        return
      f.seek(offset)
      service.transfers.add(self.connection)
      try:
        self.send_response(206 if offset else 200)
        self.send_header('Content-Type', 'application/octet-stream')
        self.send_header('Content-Length', str(size - offset))
        if offset:
          self.send_header('Content-Range', f'bytes {offset}-{size - 1}/{size}')
        self.end_headers()
        left = size - offset
        while left > 0:
          if service.hold() is not None:
            break
          data = f.read(min(CHUNK, left))
          if not data:
            break
          self.wfile.write(data)
          left -= len(data)
          service.transfers.sent(len(data))
        if left > 0:
          self.close_connection = True  # cut short: the phone sees fewer bytes than promised and asks why
      finally:
        service.transfers.remove(self.connection)

  def _copied(self, segment: str) -> None:
    body = self._body()
    if body is None:
      return
    sums = body.get('files')
    if not isinstance(sums, dict):
      self._error(400, 'bad_request', 'Missing checksums')
      return
    service = self.server.service
    service.check_hold()
    result = service.drives.confirm(segment, sums, service.check_hold)
    if result is None:
      self._error(404, 'gone', 'The comma no longer has this recording')
    elif not result:
      self._error(409, 'mismatch', 'The copy differs from the recording')
    else:
      self._json(200, {})

  def _events(self) -> None:
    """One JSON object a line: the status when it changes, and a word when settings or drives should be read again."""
    service = self.server.service
    self.close_connection = True
    self.send_response(200)
    self.send_header('Content-Type', 'application/x-ndjson')
    self.send_header('Connection', 'close')
    self.end_headers()
    assert self.phone is not None
    service.streams[id(self)] = self.phone
    try:
      sent: dict[str, Any] = {}
      last = float('-inf')
      while not self.server.stopping.is_set() and service.phones.known(self.phone):
        now = {'status': service.status(), 'settings': service.settings.rows(service.holder.get()),
               'drives': service.drives.signature()}
        for kind, value in now.items():
          if kind not in sent or sent[kind] != value:
            line = {'type': kind, **({'status': value} if kind == 'status' else {})}
            self.wfile.write(json.dumps(line).encode() + b'\n')
            last = time.monotonic()
        sent = now
        if time.monotonic() - last > HEARTBEAT_S:
          self.wfile.write(b'{"type":"alive"}\n')
          last = time.monotonic()
        self.server.stopping.wait(0.5)
    finally:
      service.streams.pop(id(self), None)


_NAME = r'([^/]{1,200})'
ROUTES: tuple[tuple[str, str, Callable[..., None]], ...] = (
  ('GET', '/v1/status', Handler._status),
  ('GET', '/v1/events', Handler._events),
  ('GET', '/v1/settings', Handler._settings),
  ('PUT', f'/v1/settings/{_NAME}', Handler._put_setting),
  ('GET', '/v1/drives', Handler._drives),
  ('GET', f'/v1/segments/{_NAME}/files', Handler._files),
  ('GET', f'/v1/segments/{_NAME}/files/{_NAME}', Handler._file),
  ('POST', f'/v1/segments/{_NAME}/copied', Handler._copied),
  ('POST', '/v1/unpair', Handler._unpair),
)


class Server(ThreadingHTTPServer):
  daemon_threads = True
  allow_reuse_address = True
  request_queue_size = 16

  def __init__(self, service: Service, host: str = '0.0.0.0', port: int = PORT):
    self.service = service
    self.stopping = threading.Event()
    self._slots = threading.BoundedSemaphore(MAX_CONNECTIONS)
    super().__init__((host, port), Handler)

  def get_request(self):
    sock, address = super().get_request()
    # The handshake runs in the connection's own thread, so a slow or hostile client can't block the others.
    return self.service.context.wrap_socket(sock, server_side=True, do_handshake_on_connect=False), address

  def process_request(self, request, client_address) -> None:
    if not self._slots.acquire(blocking=False):
      self.shutdown_request(request)
      return
    try:
      super().process_request(request, client_address)
    except BaseException:
      self._slots.release()
      raise

  def process_request_thread(self, request, client_address) -> None:
    try:
      super().process_request_thread(request, client_address)
    finally:
      self._slots.release()

  def handle_error(self, request, client_address) -> None:
    if os.environ.get("COMPANION_DEBUG"):  # normally a dropped connection or a failed handshake: nothing worth a report
      super().handle_error(request, client_address)

  def start(self) -> None:
    threading.Thread(target=self.serve_forever, kwargs={'poll_interval': 0.2}, daemon=True).start()

  def stop(self) -> None:
    self.stopping.set()
    self.service.transfers.cut()
    self.shutdown()
    self.server_close()
