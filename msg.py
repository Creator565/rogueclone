import curses
from typing import Literal

from items import overload
from win_manager import game_window, msg_window

_queue: list[str] = []

def queueMessage(msg: str):
  if not msg_window.initialized:
      raise RuntimeError("Tried calling queueMessage before msg_window was initialized")

  _queue.append(msg)

def _repairBorder():
  if not msg_window.initialized:
      raise RuntimeError("Tried calling queueMessage before msg_window was initialized")
  assert(msg_window.inner_window is not None)

  msg_window.inner_window.hline(0,0, curses.ACS_HLINE, msg_window.inner_width)
  msg_window.inner_window.refresh()

def _displayMessage():
  if not msg_window.initialized:
    raise RuntimeError("Tried calling _displayMessage before msg_window was initialized")
  assert(msg_window.inner_window is not None)

  msg = _queue.pop(0)

  # calculate padding to center message
  wspace = msg_window.inner_width-len(msg)
  padding = wspace//2

  msg_window.inner_window.erase()
  msg_window.inner_window.addstr(0, padding, msg)
  msg_window.inner_window.refresh()

  # blocking sleep until the user goes to the next message
  # this intentionally stops anything else from eating the input
  # effectively pausing the game just like in rouge
  while msg_window.inner_window.get_wch() not in (' ', '\n', '\r', curses.KEY_ENTER): ...

def displayMessages(max: int | None = None):
  if not msg_window.initialized:
      raise RuntimeError("Tried calling displayMessages before msg_window was initialized")

  if len(_queue)==0: return

  displayed=0
  while len(_queue) > 0 and ((displayed<max) if max else True):
    _displayMessage()

  _repairBorder()

@overload
def askInput(msg: str, instant_mode: Literal[False] = False) -> str: ...
@overload
def askInput(msg: str, instant_mode: Literal[True]) -> (str | int): ...

def askInput(msg: str, instant_mode: bool = False):
  """Ask the user something and wait for them to respond, instant mode just returns the first getch instead of waiting for the send"""
  if not msg_window.initialized:
    raise RuntimeError("Tried calling _displayMessage before msg_window was initialized")
  assert(msg_window.inner_window is not None)

  msg_window.inner_window.erase()
  curses.echo()
  msg_window.inner_window.addstr(0, 0, msg)
  msg_window.inner_window.refresh()

  if instant_mode:
    userin=msg_window.inner_window.get_wch()
  else:
    userin=msg_window.inner_window.getstr(0, len(msg)+1).decode("utf-8")

  curses.noecho()
  _repairBorder()
  return userin

