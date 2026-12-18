import curses
import time
from curses import window, wrapper

import board
import game_screen
import inventory
import msg
import sizes
import player


def draw_border(stdscr: window, height: int, width: int, begin_y: int, begin_x: int):
  stdscr.addch(begin_y, begin_x, '*')
  stdscr.addch(begin_y, begin_x+width-1, '*')
  stdscr.addch(begin_y+height-1, begin_x, '*')
  try:
    stdscr.addch(begin_y+height-1, begin_x+width-1, '*')
  except curses.error:
    # printing to the very last cell causes an error because the cursor moves
    # but the char does print so we just ignore it
    pass

  for x in range(begin_x+1, begin_x+width-1):
    stdscr.addch(begin_y, x, '-')
  for x in range(begin_x+1, begin_x+width-1):
    stdscr.addch(begin_y+height-1, x, '-')

  for y in range(begin_y+1, begin_y+height-1):
    stdscr.addch(y, begin_x, '|')
  for y in range(begin_y+1, begin_y+height-1):
    stdscr.addch(y, begin_x+width-1, '|')

def newwin_with_border(stdscr: window, height: int, width: int, begin_y: int, begin_x: int):
  draw_border(stdscr, height, width, begin_y, begin_x)
  return curses.newwin(height-2, width-2, begin_y+1, begin_x+1)

def refresh_game_screen():
  game_screen.erase()

  board.noutrefresh()
  player.noutrefresh()

  game_screen.refresh()

def main(stdscr: window):
  stdscr.clear()

  try:
    # invisible cursor
    _=curses.curs_set(0)
  except curses.error:
    # it raises an error on unsupported terminals
    # we'll just take the L in that case
    pass

  sizes.update()
  msg.init()
  inventory.init()
  board.init()

  stats=newwin_with_border(stdscr, sizes.stat_height, sizes.stat_width, sizes.inventory_height, sizes.game_width+1)

  stdscr.refresh()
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
      if msg.askInput("Are you sure(y/N)?").lower().strip()=="y":
        break

wrapper(main)

