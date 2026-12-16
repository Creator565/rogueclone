import curses

import sizes
from inventory_def import Inventory

_outer_window: curses.window | None = None # mostly here for the border
_inner_area: tuple[tuple[int,int],tuple[int,int]] | None = None #rect that defines the area of the pad
_pad: curses.window | None = None # item display

inventory: Inventory = Inventory()
_selected: int = 0
_scroll: int = 0


def init():
  global _outer_window, _inner_area, _pad

  _outer_window=curses.newwin(sizes.inventory_height,sizes.inventory_width,0,sizes.game_width+1)
  _inner_area = ((1,sizes.game_width+2),(sizes.inventory_height-2,sizes.game_width+2+sizes.inventory_width-2))
  _pad=curses.newpad(sizes.inventory_height-2, sizes.inventory_width-2)
  _pad.keypad(True)

  _outer_window.border()

def refresh():
  if not _pad or not _inner_area or not _outer_window:
    raise RuntimeError("Tried running refresh before initializing inventory")

  _outer_window.noutrefresh()

  _pad.erase() #erase instead of clear to reduce flashing

  if _pad.getmaxyx()[0] < inventory.unique_items:
    _pad.resize(inventory.unique_items, sizes.inventory_width-2)

  for (row, (name, amount)) in enumerate(inventory):
    display_text = (f"({amount}) " if amount>1 else "")+name
    if row==_selected:
      _pad.addstr(row,0,display_text, curses.A_REVERSE)
    else:
      _pad.addstr(row,0,display_text)

  _pad.noutrefresh(
    _scroll,0,
    _inner_area[0][0], _inner_area[0][1],
    _inner_area[1][0], _inner_area[1][1]
  )

  curses.doupdate()

def run():
  if not _pad or not _inner_area or not _outer_window:
    raise RuntimeError("Tried running refresh before initializing inventory")

  while True:
    c = _pad.get_wch()
    if c==curses.KEY_UP:
      _move_up()
    elif c==curses.KEY_DOWN:
      _move_down()
    elif c=='\t' or c==curses.KEY_EXIT:
      return

    refresh()

def _move_down():
  global _selected, _scroll

  _selected=(_selected+1)%inventory.unique_items

  # scroll window if selecting an element outside of it
  if _selected-_scroll>sizes.inventory_height-3:
    _scroll+=1

  # handle scroll on wraparound
  if _selected==0:
    _scroll=0

def _move_up():
  global _selected, _scroll

  _selected=(_selected-1)%inventory.unique_items

  # scroll window if selecting an element outside of it
  if _selected-_scroll<0:
    _scroll-=1

  # handle scroll on wraparound
  if _selected==inventory.unique_items-1:
    _scroll=_selected-sizes.inventory_height+3

