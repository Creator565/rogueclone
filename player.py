from typing import Literal

import board
from entity import Entity
import game_screen
from board import CellType, CELLCHARDEFS
import sizes

x=15
y=15
player_entity=Entity()

def noutrefresh():
  game_screen.addch(y,x, CELLCHARDEFS[CellType.PLAYER].char)

def move(dx: Literal[0,1,-1], dy: Literal[0,1,-1]):
  global x,y

  if board.board_state is None:
    return # perhaps improve error handling

  ny=y+dy
  nx=x+dx
  if (ny < 0 or ny > sizes.game_height-2) or (nx < 0 or nx > sizes.game_width-2):
    return

  if (c := board.board_state[ny][nx]) is not None:
    c = CELLCHARDEFS[c]
    if not c.traversable: return

    x+=dx
    y+=dy

