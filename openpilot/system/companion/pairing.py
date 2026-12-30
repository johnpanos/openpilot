"""Keys, paired phones and the QR code.

The comma has one key and a self-signed certificate. A phone pairs by scanning a QR code with that certificate's
fingerprint and a one-time code, and sends its own certificate. From then on each side accepts only the certificate it
knows (TLS 1.3, both ways). The code works once, for two minutes after a tap on the comma, and only while parked.
"""
from __future__ import annotations

import base64
import datetime
import hashlib
import hmac
import json
import os
import re
import secrets
import ssl
import threading
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

from openpilot.system.companion.state import PORT

PAIRING_S = 120.0
MAX_WRONG_CODES = 5
MAX_PHONES = 8
QR_PREFIX = 'commaapp:1'


def b64(data: bytes) -> str:
  return base64.urlsafe_b64encode(data).rstrip(b'=').decode()


def write_private(path: Path, data: bytes) -> None:
  tmp = path.with_name(path.name + '.tmp')
  fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
  with os.fdopen(fd, 'wb') as f:
    f.write(data)
    f.flush()
    os.fsync(f.fileno())
  os.replace(tmp, path)


def fingerprint(der: bytes) -> str:
  return hashlib.sha256(der).hexdigest()


class Identity:
  """The comma's own key and certificate, made on first use."""

  def __init__(self, folder: Path):
    folder.mkdir(parents=True, exist_ok=True)
    os.chmod(folder, 0o700)
    self.path = folder / 'comma.pem'
    if not self._readable():
      self._create()
    self.der = self._der()

  def _der(self) -> bytes:
    pem = self.path.read_text()
    start = pem.index('-----BEGIN CERTIFICATE-----')
    return ssl.PEM_cert_to_DER_cert(pem[start:])

  def _readable(self) -> bool:
    try:
      ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER).load_cert_chain(self.path)
      self._der()
      return True
    except (OSError, ValueError):
      return False

  def _create(self) -> None:
    from cryptography import x509
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import ec
    key = ec.generate_private_key(ec.SECP256R1())
    name = x509.Name([x509.NameAttribute(x509.NameOID.COMMON_NAME, f'comma {secrets.token_hex(4)}')])
    # Fixed dates: the comma's clock can be wrong, and both sides compare the whole certificate anyway.
    cert = (x509.CertificateBuilder().subject_name(name).issuer_name(name).public_key(key.public_key())
            .serial_number(x509.random_serial_number())
            .not_valid_before(datetime.datetime(1971, 1, 1)).not_valid_after(datetime.datetime(2099, 1, 1))
            .sign(key, hashes.SHA256()))
    write_private(self.path, key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                                               serialization.NoEncryption()) + cert.public_bytes(serialization.Encoding.PEM))


class Phones:
  """The paired phones, one JSON file."""

  def __init__(self, folder: Path):
    self.path = folder / 'phones.json'
    self._lock = threading.Lock()
    try:
      phones = json.loads(self.path.read_text())
      self._phones = {str(p['id']): {'id': str(p['id']), 'name': str(p['name']), 'cert': str(p['cert']), 'paired': p.get('paired')}
                      for p in phones if fingerprint(ssl.PEM_cert_to_DER_cert(p['cert'])) == p['id']}
    except (OSError, ValueError, KeyError, TypeError):
      self._phones = {}

  def _save(self) -> None:
    write_private(self.path, json.dumps(list(self._phones.values())).encode())

  def add(self, name: str, cert_pem: str, now: float) -> str:
    der = ssl.PEM_cert_to_DER_cert(cert_pem)
    pem = ssl.DER_cert_to_PEM_cert(der)
    ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER).load_verify_locations(cadata=pem)  # raises if OpenSSL can't use it
    phone = fingerprint(der)
    with self._lock:
      if phone not in self._phones and len(self._phones) >= MAX_PHONES:
        raise ValueError('too many phones')
      self._phones[phone] = {'id': phone, 'name': name, 'cert': pem, 'paired': now}
      self._save()
    return phone

  def forget(self, phone: str) -> bool:
    with self._lock:
      found = self._phones.pop(phone, None) is not None
      if found:
        self._save()
      return found

  def known(self, phone: str | None) -> bool:
    return phone is not None and phone in self._phones

  def list(self) -> list[dict[str, Any]]:
    with self._lock:
      return [{'id': p['id'], 'name': p['name'], 'paired': p['paired']} for p in self._phones.values()]

  def certificates(self) -> str:
    with self._lock:
      return ''.join(p['cert'] for p in self._phones.values())


class Pairing:
  """At most one open one-time code."""

  def __init__(self, identity: Identity, clock: Callable[[], float] = time.monotonic, port: int = PORT):
    self.identity = identity
    self.clock = clock
    self.port = port
    self._lock = threading.Lock()
    self._code: str | None = None
    self._until = 0.0
    self._wrong = 0

  def open(self, addresses: list[str]) -> dict[str, Any]:
    """Start a new code. Returns what the comma's screen shows."""
    with self._lock:
      self._code, self._until, self._wrong = b64(secrets.token_bytes(12)), self.clock() + PAIRING_S, 0
      text = f'{QR_PREFIX};f={b64(hashlib.sha256(self.identity.der).digest())};c={self._code};p={self.port}'
      if addresses:
        text += f';a={",".join(addresses[:2])}'
      return {'qr': text, 'until': self._until}

  def close(self) -> None:
    with self._lock:
      self._code = None

  @property
  def active(self) -> bool:
    return self._code is not None and self.clock() < self._until

  def redeem(self, code: str) -> bool:
    """True once for the right code. Five wrong ones close it."""
    with self._lock:
      if self._code is None or self.clock() >= self._until:
        self._code = None
        return False
      if hmac.compare_digest(self._code.encode(), code.encode()):
        self._code = None
        return True
      self._wrong += 1
      if self._wrong >= MAX_WRONG_CODES:
        self._code = None
      return False


def clean_name(name: Any) -> str:
  return re.sub(r'[^\w .,()\'+-]', '', str(name))[:40].strip() or 'Phone'
