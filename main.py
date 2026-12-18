import curses
from curses import window, wrapper

import board
import inventory
import msg
import player
import win_manager


def refresh_game_screen():
  assert(win_manager.game_window.inner_window is not None and win_manager.game_window.outer_window is not None)
  win_manager.game_window.inner_window.erase()

  board.noutrefresh()
  player.noutrefresh()

  win_manager.game_window.refresh()

def main(stdscr: window):
  stdscr.clear()
  stdscr.refresh()

  try:
    # invisible cursor
    _=curses.curs_set(0)
  except curses.error:
    # it raises an error on unsupported terminals
    # we'll just take the L in that case
    pass

  win_manager.init()
  board.init()

  inventory.refresh()
  while True:
    refresh_game_screen()
    c = stdscr.get_wch()
    if c=='\t':
      inventory.run()
    elif c==curses.KEY_UP or c=="w":
      player.move(0,-1)
    elif c==curses.KEY_DOWN or c=="s":
      player.move(0,1)
    elif c==curses.KEY_LEFT or c=="a":
      player.move(-1,0)
    elif c==curses.KEY_RIGHT or c=="d":
      player.move(1,0)
    elif c=="q":
      userin = msg.askInput("Are you sure(y/N)?")
      if userin.lower().strip() == "y":
        break

wrapper(main)

