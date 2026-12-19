from typing import Literal, cast, final

from board import board
from cells import Cell, CellType
from entity import Entity


@final
class Player(Entity):
  def __init__(self, y: int, x: int):
    super().__init__(y, x, CellType.PLAYER)
    # place the player on the board
    cast(Cell,board[self.y][self.x]).entity_cell=self

  def move(self, dx: Literal[0,1,-1], dy: Literal[0,1,-1]) -> bool:
    """Moves the player up to 1 cell in any direction, return True if movement succeded"""

    ny=self.y+dy
    nx=self.x+dx
    if (ny < 0 or ny > board.height-1) or (nx < 0 or nx > board.width-1):
      return False

    if (c := board[ny][nx]) is not None:
      if not c.traversable: return False

      # move player entity on board
      cast(Cell,board[self.y][self.x]).entity_cell=None
      cast(Cell,board[ny][nx]).entity_cell=self

      self.y=ny
      self.x=nx

      return True
    return False

player=Player(15,15)

