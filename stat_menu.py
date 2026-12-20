import curses
from math import ceil

from player import player
from state_switching import State
from win_manager import stat_window

_scroll: int = 0

def refresh():
  if not stat_window.initialized:
    raise RuntimeError("Tried running refresh before initializing stat_window")
  assert(stat_window.inner_window is not None and stat_window.outer_window is not None)

  stat_window.border()

  pad = stat_window.inner_window
  pad.erase() # erase instead of clear to reduce flashing

  pad.addstr(0,0,f"Level: {player.stats.level}")
  pad.addstr(1,0,f"Health: {player.stats.health}/{player.stats.max_health}")
  pad.addstr(2,0,f"Ac: {player.stats.ac}")
  pad.addstr(3,0,f"Strenght: {player.stats.strenght}")
  pad.addstr(4,0,"Effects: ")

  y = 5
  x = 1
  for effect in player.effects:
    if effect.visible and effect.name is not None:
        pad.addstr(y,x,f"{effect.name}{'('+str(effect.turns_left)+')' if effect.turns_left!='infinite' else ''}")

        # let there be 2 effects per row
        if x == 1:
          # expected name len + duration len + spacing
          x += 20 + 4 + 2
        else:
          y += 1
          x = 1

  inner_rect=stat_window.inner_rect
  pad.noutrefresh(
    _scroll,0,
    inner_rect.p1.y,inner_rect.p1.x,
    inner_rect.p2.y,inner_rect.p2.x
  )

  curses.doupdate()

def run() -> State:
  global _scroll
  if not stat_window.initialized:
    raise RuntimeError("Tried running stat_menu before initializing stat_window")
  assert(stat_window.inner_window is not None and stat_window.outer_window is not None)

  while True:
    refresh()
    c = stat_window.inner_window.get_wch()
    if c==curses.KEY_UP:
      _scroll = max(_scroll-1, 0)
    elif c==curses.KEY_DOWN:
      _scroll = min(_scroll+1, 5+ceil(len(player.effects)/2)-stat_window.inner_height)
    elif c=='\t' or c==curses.KEY_EXIT:
        return State.GAME

