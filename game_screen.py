import curses
from enum import Enum, auto
from typing import cast

import sizes

_outer_window: curses.window | None = None # mostly here for the border
_inner_window: curses.window | None = None

def init():
  global _outer_window, _inner_window, addch, erase, move

  _outer_window=curses.newwin(sizes.game_height, sizes.game_width, 0, 0)
  _inner_window=curses.newwin(sizes.game_height-2,sizes.game_width-2, 1, 1)
  _inner_window.keypad(True)

  _outer_window.border()

  addch = _inner_window.addch
  erase = _inner_window.erase
  move = _inner_window.move

def refresh():
  if not _inner_window or not _outer_window:
    raise RuntimeError("Tried running refresh before initializing game_screen")

  _outer_window.border()
  _outer_window.noutrefresh()
  _inner_window.noutrefresh()
  curses.doupdate()

