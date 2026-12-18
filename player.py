from typing import Literal

import board
from cells import CELLCHARDEFS, CellType
from entity import Entity
from win_manager import game_window

x=15
y=15
player_entity=Entity()

def noutrefresh():
  if not game_window.initialized:
    raise RuntimeError("Dried drawing player before initializing game window")
  assert(game_window.inner_window is not None)

  game_window.inner_window.addch(y,x, CELLCHARDEFS[CellType.PLAYER].char)

def move(dx: Literal[0,1,-1], dy: Literal[0,1,-1]):
  global x,y

  ny=y+dy
  nx=x+dx
  if (ny < 0 or ny > board.BOARD_HEIGHT-1) or (nx < 0 or nx > board.BOARD_WIDTH-1):
    return

  if (c := board.board_state[ny][nx]) is not None:
    c = CELLCHARDEFS[c]
    if not c.traversable: return

    x+=dx
    y+=dy

