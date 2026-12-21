import curses
from curses import window, wrapper

import game
from init_color import initColor
import inventory_menu
import stat_menu
import win_manager
from state_switching import State


def main(stdscr: window):
  stdscr.clear()

  initColor()
  stdscr.bkgd(" ", curses.color_pair(1))

  stdscr.refresh()

  try:
    # invisible cursor
    _=curses.curs_set(0)
  except curses.error:
    # it raises an error on unsupported terminals
    # we'll just take the L in that case
    pass

  win_manager.init()
  game.init()

  inventory_menu.refresh()
  stat_menu.refresh()
  game.refresh()

  current_state: State = State.GAME
  while True:
    match current_state:
      case State.GAME: current_state = game.run()
      case State.INVENTORY: current_state = inventory_menu.run()
      case State.STAT: current_state = stat_menu.run()
      case State.EXIT: return

wrapper(main)

