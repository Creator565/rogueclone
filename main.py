import curses
import time
from curses import window, wrapper

import msg  # pyright: ignore[reportImplicitRelativeImport]
import sizes  # pyright: ignore[reportImplicitRelativeImport]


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

def main(stdscr: window):
  stdscr.clear()

  sizes.update()
  msg.init()

  game=newwin_with_border(stdscr, sizes.game_height, sizes.game_width, 0, 0)
  inventory=newwin_with_border(stdscr, sizes.inventory_height, sizes.inventory_width, 0, sizes.game_width+1)
  stats=newwin_with_border(stdscr, sizes.stat_height, sizes.stat_width, sizes.inventory_height, sizes.game_width+1)

  stdscr.refresh()

  msg.queueMessage("hi")
  time.sleep(0.5)
  msg.queueMessage("hello")
  time.sleep(0.5)
  msg.queueMessage("there")
  time.sleep(0.5)
  msg.displayMessages()

  time.sleep(10)

wrapper(main)
