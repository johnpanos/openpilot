"""A phone for the tests: its own certificate, the comma's pinned, TLS both ways."""
import base64
import hashlib
import http.client
import json
import ssl
from pathlib import Path

from openpilot.system.companion.pairing import Identity


def parse_qr(text: str) -> dict[str, str]:
  return dict(part.split('=', 1) for part in text.split(';')[1:])


class Phone:
  def __init__(self, folder: Path, port: int):
    self.identity = Identity(folder)  # the same kind of key and certificate a phone makes
    self.port = port
    self.pinned: bytes | None = None

  def connect(self, with_certificate: bool = True) -> http.client.HTTPSConnection:
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    ctx.check_hostname, ctx.verify_mode = False, ssl.CERT_NONE
    if with_certificate:
      ctx.load_cert_chain(self.identity.path)
    c = http.client.HTTPSConnection('127.0.0.1', self.port, context=ctx, timeout=10)
    c.connect()
    if self.pinned is not None:
      assert hashlib.sha256(c.sock.getpeercert(binary_form=True)).digest() == self.pinned
    return c

  def call(self, method: str, path: str, body=None, headers=None, with_certificate: bool = True) -> tuple[int, dict]:
    c = self.connect(with_certificate)
    try:
      c.request(method, path, None if body is None else json.dumps(body), headers or {})
      r = c.getresponse()
      return r.status, json.loads(r.read())
    finally:
      c.close()

  def pair(self, qr: str, code: str | None = None) -> tuple[int, dict]:
    fields = parse_qr(qr)
    self.pinned = base64.urlsafe_b64decode(fields['f'] + '=')
    pem = ssl.DER_cert_to_PEM_cert(self.identity.der)
    return self.call('POST', '/v1/pair', {'code': code or fields['c'], 'name': 'Test phone', 'certificate': pem}, with_certificate=False)
