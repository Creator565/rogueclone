import sys
from typing import Literal, cast, final

from typing_extensions import override

from board import Board
from cells import Cell, CellType
from effect import Effect, EffectInstance
from entity import Entity
from inventory import Inventory
from stats import Stats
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
    import stat_menu  # import here to avoid circular import

    stat_menu.refresh() # so that the stat menu actually display Health: 0/max
    game_window.centerMessage(("You died", f"Score: {0}", f"High score: {0}"))

    sys.exit(0)

  @override
  def addEffect(self, effect: Effect) -> EffectInstance | None:
    import stat_menu  # import here to avoid circular import
    e = super().addEffect(effect)
    stat_menu.refresh()
    return e

  @override
  def removeEffect(self, effect_or_index: EffectInstance | int) -> None:
    import stat_menu  # import here to avoid circular import
    super().removeEffect(effect_or_index)
    stat_menu.refresh()

  @override
  def on_turn_end(self):
    import stat_menu  # import here to avoid circular import
    super().on_turn_end()
    stat_menu.refresh()

player = Player()
