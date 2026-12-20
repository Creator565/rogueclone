import curses

from player import player
from state_switching import State
from win_manager import inventory_window

_selected: int = 0
_scroll: int = 0

def refresh():
  if not inventory_window.initialized:
    raise RuntimeError("Tried running refresh before initializing inventory_window")
  assert(inventory_window.inner_window is not None and inventory_window.outer_window is not None)

  inventory_window.border()

  pad = inventory_window.inner_window
  pad.erase() # erase instead of clear to reduce flashing

  # inventory_window.inner_* contains the on screen size, not the real pad size
  if pad.getmaxyx()[0] < player.inventory.unique_items:
    pad.resize(player.inventory.unique_items, inventory_window.inner_width)

  for (row, (name, amount)) in enumerate(player.inventory):
    display_text = (f"({amount}) " if amount>1 else "")+name
    if row==_selected:
      pad.addstr(row,0,display_text, curses.A_REVERSE)
    else:
      pad.addstr(row,0,display_text)

  inner_rect=inventory_window.inner_rect
  pad.noutrefresh(
    _scroll,0,
    inner_rect.p1.y,inner_rect.p1.x,
    inner_rect.p2.y,inner_rect.p2.x
  )

  curses.doupdate()

def run() -> State:
  if not inventory_window.initialized:
    raise RuntimeError("Tried running inventory_menu before initializing inventory_window")
  assert(inventory_window.inner_window is not None and inventory_window.outer_window is not None)

  while True:
    refresh()
    c = inventory_window.inner_window.get_wch()
    if c==curses.KEY_UP:
      _move_up()
    elif c==curses.KEY_DOWN:
      _move_down()
    elif c=='\t':
      return State.STAT
    elif c==curses.KEY_EXIT:
      return State.GAME

def _move_down():
  global _selected, _scroll

  _selected=(_selected+1)%player.inventory.unique_items

  # scroll window if selecting an element outside of it
  if _selected-_scroll>inventory_window.inner_height-1:
    _scroll+=1

  # handle scroll on wraparound
  if _selected==0:
    _scroll=0

def _move_up():
  global _selected, _scroll

  _selected=(_selected-1)%player.inventory.unique_items

  # scroll window if selecting an element outside of it
  if _selected-_scroll<0:
    _scroll-=1

  # handle scroll on wraparound
  if _selected==player.inventory.unique_items-1:
    _scroll=_selected-inventory_window.inner_height+1

