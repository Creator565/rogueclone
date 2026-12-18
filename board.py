import curses

import game_screen
from cells import CELLCHARDEFS, CellType
from win_manager import game_window

BOARD_HEIGHT = 64
BOARD_WIDTH = 64

board_state: list[list[CellType | None]] = [[None] * BOARD_WIDTH for _ in range(BOARD_HEIGHT)] # comprehension to avoid references

def init():
  for x in range(10,20):
    for y in range(10,20):
      if (x==10 or x==19) or (y==10 or y==19):
        board_state[y][x]=CellType.WALL
      else:
        board_state[y][x]=CellType.EMPTY

def noutrefresh():
  if not game_window.initialized:
    raise RuntimeError("Tried running refresh before initializing board")
  assert(game_window.inner_window is not None and game_window.outer_window is not None)

  for y in range(BOARD_HEIGHT):
    for x in range(BOARD_WIDTH):
      if (c := board_state[y][x]) is not None:
        c=CELLCHARDEFS[c]

        try:
          game_window.inner_window.addch(y,x,c.char)
        except curses.error:
          pass  # writing to last cell fails, kinda bandaid fix but whatev

def refresh():
  noutrefresh()
  game_screen.refresh()

