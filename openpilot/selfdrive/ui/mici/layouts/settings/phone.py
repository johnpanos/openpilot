"""Settings > phone: pair a phone with a QR code, see which phones are paired and what they copy, and forget one."""
import raylib_nb as rl
import time

from openpilot.common.qrcode import make_texture
from openpilot.selfdrive.ui.extstorage_view import speed
from openpilot.selfdrive.ui.mici.widgets.button import BigButton, GreyBigButton
from openpilot.selfdrive.ui.mici.widgets.dialog import BigConfirmationDialog, BigDialog
from openpilot.selfdrive.ui.ui_state import device, ui_state
from openpilot.system.companion.screen import read_status, request
from openpilot.system.ui.lib.application import gui_app
from openpilot.system.ui.widgets import Widget
from openpilot.system.ui.widgets.scroller import NavScroller

STATUS_PERIOD_S = 0.5
HOLD_TEXT = {'driving': 'copies wait for the drive to end', 'recording': 'finishing a recording', 'low_battery': 'paused to save the car battery',
             'hot': 'paused to cool down', 'low_memory': 'paused, memory is low'}


def link_text(status: dict | None) -> str:
  if status is None:
    return 'unavailable'
  if status['copying']:
    return f'copying, {speed(status["rate_bps"])}' if status['rate_bps'] else 'copying'
  if not status['phones']:
    return 'no phone paired'
  if status['hold'] is not None:
    return HOLD_TEXT.get(status['hold'], 'waiting')
  return 'connected' if any(p['connected'] for p in status['phones']) else 'not connected'


class PairingCode(Widget):
  """The QR code, dark on white with its quiet border: phones read that best."""
  SIZE = 210

  def __init__(self):
    super().__init__()
    self._text: str | None = None
    self._texture: rl.Texture | None = None
    self.set_rect(rl.Rectangle(0, 0, self.SIZE, self.SIZE))

  def set_text(self, text: str | None):
    if text == self._text:
      return
    self._unload()
    self._text = text
    if text is not None:
      self._texture = make_texture(text)

  def _unload(self):
    if self._texture is not None and self._texture.id != 0:
      rl.unload_texture(self._texture)
    self._texture = None

  def _render(self, rect: rl.Rectangle):
    if self._texture is None:
      return
    rl.draw_texture_ex(self._texture, rl.Vector2(round(rect.x), round(rect.y)), 0.0, self.SIZE / self._texture.height, rl.WHITE)

  def __del__(self):
    self._unload()


class PairPhonePage(NavScroller):
  """Shows one QR code until it is used, expires or the page closes."""

  def __init__(self):
    super().__init__()
    self._phones: set[str] | None = None
    self._info = GreyBigButton('scan with the\ncomma app', 'starting...')
    self._code = PairingCode()
    self._shown = False
    self._next_t = 0.0
    self._asked_t = 0.0
    self._scroller.add_widgets([self._code, self._info])

  def show_event(self):
    super().show_event()
    status = read_status()
    self._phones = {p['id'] for p in status['phones']} if status else set()
    self._asked_t = time.monotonic()
    device.set_override_interactive_timeout(130)
    request('pair')

  def hide_event(self):
    super().hide_event()
    device.set_override_interactive_timeout(None)
    request('cancel')

  def _update_state(self):
    super()._update_state()
    now = time.monotonic()
    if now < self._next_t:
      return
    self._next_t = now + STATUS_PERIOD_S
    status = read_status()
    pairing = status['pairing'] if status else None
    if status and self._phones is not None and any(p['id'] not in self._phones for p in status['phones']):
      self._info.set_value('paired')
    elif pairing:
      self._shown = True
      self._info.set_value(f'{max(0, round(pairing["until"] - now))} seconds left')
    elif now - self._asked_t > 3:
      self._info.set_value('the code expired, open this page again' if self._shown else 'unavailable')
    self._code.set_text(pairing['qr'] if pairing else None)
    self._code.set_visible(bool(pairing))


class PhoneLayoutMici(NavScroller):
  def __init__(self):
    super().__init__()
    self._next_t = 0.0
    self._phone_btns: dict[str, BigButton] = {}
    self._status_btn = GreyBigButton('phone', '')
    self._pair_btn = BigButton('pair a phone', 'with a QR code')
    self._pair_btn.set_click_callback(self._pair)
    self._scroller.add_widgets([self._status_btn, self._pair_btn])

  def _pair(self):
    if ui_state.is_offroad():
      gui_app.push_widget(PairPhonePage())
    else:
      gui_app.push_widget(BigDialog('', 'Pair a phone with the car off'))

  def _forget(self, phone: str):
    gui_app.push_widget(BigConfirmationDialog('slide to\nforget phone', gui_app.texture('icons_mici/settings/device/phone.png', 64, 64),
                                              lambda: request(f'forget-{phone}'), red=True))

  def _update_state(self):
    super()._update_state()
    now = time.monotonic()
    if now < self._next_t:
      return
    self._next_t = now + STATUS_PERIOD_S
    status = read_status()
    self._status_btn.set_value(link_text(status))
    phones = {p['id']: p for p in status['phones']} if status else {}
    for i, p in phones.items():
      if i not in self._phone_btns:
        self._phone_btns[i] = BigButton(p['name'], '')
        self._phone_btns[i].set_click_callback(lambda i=i: self._forget(i))
        self._scroller.add_widget(self._phone_btns[i])
      self._phone_btns[i].set_value('connected, tap to forget' if p['connected'] else 'tap to forget')
    for i, button in self._phone_btns.items():
      button.set_visible(i in phones)
