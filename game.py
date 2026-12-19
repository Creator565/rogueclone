import curses

import msg
from board import Board
from player import player
from state_switching import State
from win_manager import game_window

levels: list[Board] = []
current_level = 0

def init():
  for level in range(5):
    levels.append(Board())

  player.setBoard(levels[current_level], 15, 15)

def refresh():
  if game_window.inner_window is None:
    raise RuntimeError("Tried refreshing game before initialization")
  game_window.inner_window.erase()

  _ = levels[current_level].noutrefresh()

  game_window.refresh()

def run() -> State:
  if game_window.inner_window is None:
    raise RuntimeError("Tried running game menu before initialization")

  while True:
    refresh()
    c = game_window.inner_window.get_wch()
    if c==curses.KEY_UP or c=="w":
      _=player.move(0,-1)
    elif c==curses.KEY_DOWN or c=="s":
      _=player.move(0,1)
    elif c==curses.KEY_LEFT or c=="a":
      _=player.move(-1,0)
    elif c==curses.KEY_RIGHT or c=="d":
      _=player.move(1,0)
    elif c=="q":
      if msg.askInput("Do you want to quit(y/N)?").lower().strip() in ("y", "yes"):
        refresh() # askInput erases inner window
        if msg.askInput("Are you sure(y/N)?").lower().strip() in ("y", "yes"):
          return State.EXIT
    elif c=="\t":
      return State.INVENTORY
