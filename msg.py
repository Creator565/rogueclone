import curses

import game_screen
import sizes

_window: curses.window | None = None
_queue: list[str] = []


def init():
  global _window
  _window=curses.newwin(sizes.msg_height, sizes.msg_width, 0, sizes.MSG_PADDING)

def queueMessage(msg: str):
  if not _window:
      raise RuntimeError("Tried calling queueMessage before msg was initialized")

  _queue.append(msg)

def _repairBorder():
  game_screen.refresh()

def _displayMessage():
  if not _window:
    raise RuntimeError("Tried calling _displayMessage before msg was initialized")

  msg = _queue.pop(0)

  # calculate padding to center message
  wspace = sizes.msg_width-len(msg)
  padding = wspace//2

  _window.erase()
  _window.addstr(0, padding, msg)
  _window.refresh()

  # blocking sleep until the user goes to the next message
  # this intentionally stops anything else from eating the input
  # effectively pausing the game just like in rouge
  while _window.get_wch() not in ('\n', '\r', curses.KEY_ENTER): ...

def displayMessages(max: int | None = None):
  if not _window:
      raise RuntimeError("Tried calling displayMessages before msg was initialized")

  displayed=0
  while len(_queue) > 0 and ((displayed<max) if max else True):
    _displayMessage()

  _repairBorder()

def askInput(msg: str):
  if not _window:
    raise RuntimeError("Tried calling _displayMessage before msg was initialized")

  _window.erase()
  curses.echo()
  _window.addstr(0, 0, msg)
  _window.refresh()

  userin=_window.getstr(0, len(msg)+1).decode("utf-8")

  curses.noecho()
  _repairBorder()
  return userin

