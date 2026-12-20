import sys
from typing import Literal, cast, final

from typing_extensions import override

from board import Board
from cells import Cell, CellType
from entity import Entity, Stats
from inventory import Inventory
from win_manager import game_window


@final
class Player(Entity):
  def __init__(self):
    super().__init__(0, 0, CellType.PLAYER)

    self.stats = Stats(1, 15, 15, 2, 5)
    self._board: Board | None = None
    self.inventory = Inventory()

  def setBoard(self, board: Board, new_y: int | None = None, new_x: int | None = None):
    if self._board:
      # remove self from the previous board
      cast(Cell, self._board[self.y][self.x]).entity_cell=None

    self._board = board

    if new_y: self.y = new_y
    if new_x: self.x = new_x

    cast(Cell, self._board[self.y][self.x]).entity_cell=self

  def move(self, dx: Literal[0,1,-1], dy: Literal[0,1,-1]) -> bool:
    """Moves the player up to 1 cell in any direction, return True if movement succeded"""
    if self._board is None:
      raise RuntimeError("Tried moving player before assigning board")

    ny=self.y+dy
    nx=self.x+dx
    if (ny < 0 or ny > self._board.height-1) or (nx < 0 or nx > self._board.width-1):
      return False

    if (c := self._board[ny][nx]) is not None:
      if not c.traversable: return False

      # move player entity on board
      cast(Cell,self._board[self.y][self.x]).entity_cell=None
      cast(Cell,self._board[ny][nx]).entity_cell=self

      self.y=ny
      self.x=nx

      return True
    return False

  @override
  def die(self):
    assert(game_window.inner_window is not None)

    game_window.centerMessage(("You died", f"Score: {0}", f"High score: {0}"))

    sys.exit(0)

player = Player()
