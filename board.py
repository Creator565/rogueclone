import curses
from enum import Enum, auto
from typing import cast

import game_screen
import sizes

board_state: list[list[CellType | None]] | None = None

def init():
  global board_state

  game_screen.init()
  board_state=cast(list[list[CellType | None]],
    [[None] * (sizes.game_width - 2) for _ in range(sizes.game_height - 2)] # comprehension to avoid references
  )

  for x in range(10,20):
    for y in range(10,20):
      if (x==10 or x==19) or (y==10 or y==19):
        board_state[y][x]=CellType.WALL
      else:
        board_state[y][x]=CellType.EMPTY

def noutrefresh():
  if not board_state:
    raise RuntimeError("Tried running refresh before initializing board")

  game_screen.erase() #erase instead of clear to reduce flashing

  for y in range(sizes.game_height-2):
    for x in range(sizes.game_width-2):
      if (c := board_state[y][x]) is not None:
        c=CELLCHARDEFS[c]
        if not c.discovered:
          continue

        try:
          game_screen.addch(y,x,c.char)
        except curses.error:
          pass  # writing to last cell fails, kinda bandaid fix but whatev

def refresh():
  noutrefresh()
  game_screen.refresh()

class CharDef:
  def __init__(self, char: str, discovered: bool = True):
    self.char: str = char
    self.discovered: bool = discovered

class CellType(Enum):
  EMPTY=auto()
  WALL=auto()
  STAIRS_UP=auto()
  STAIR_DOWN=auto()
  PLAYER=auto()

CELLCHARDEFS: dict[CellType, CharDef]={
  CellType.EMPTY: CharDef("."),
  CellType.WALL: CharDef("#"),
  CellType.STAIRS_UP: CharDef("/"),
  CellType.STAIR_DOWN: CharDef("\\"),
  CellType.PLAYER: CharDef("@")
}

