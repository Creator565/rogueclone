from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, cast, overload

from effect import EffectInstance
from gdefs import Vec2
from stats import DiceRollDef, Stat, Stats

if TYPE_CHECKING:
  from board import Board
  from cells import Cell, CellType
  from effect import Effect



class Entity(ABC):
  def __init__(self, y: int, x: int, cell_type: CellType, display_name: str = ""):
    self.display_name: str = display_name
    self.stats: Stats = Stats(DiceRollDef(d20=1))
    self.effects: list[EffectInstance] = []
    self.pos: Vec2 = Vec2(y,x)
    self.cell_type: CellType = cell_type
    self.dead: bool = False
    self._board: Board | None = None

  @property
  def x(self): return self.pos.x
  @x.setter
  def x(self, value: int): self.pos.x = value
  @property
  def y(self): return self.pos.y
  @y.setter
  def y(self, value: int): self.pos.y = value


  def applyStatChange(self, stat: Stat, change: int):
    self.stats.applyChange(stat, change)
    if self.stats.health==0: self.die()
  def getStat(self, stat: Stat) -> int:
    return self.stats.getStat(stat)
  def setStat(self, stat: Stat, newval: int):
    self.stats.setStat(stat, newval)
    if self.stats.health==0: self.die()

  def addEffect(self, effect: Effect) -> EffectInstance | None:
    """Add the effect to the entity's effect list, returns a reference to the effect if it's not instant"""
    effect.on_effect_start(self)
    if effect.duration != "instant":
      instance = EffectInstance(effect)
      self.effects.append(instance)
      return instance

  @overload
  def removeEffect(self, effect: EffectInstance, /) -> None: ...
  @overload
  def removeEffect(self, index: int, /) -> None: ...

  def removeEffect(self, effect_or_index: EffectInstance | int) -> None:
    if isinstance(effect_or_index, int):
        e = self.effects.pop(effect_or_index)
    else:
        e = self.effects.pop(self.effects.index(effect_or_index))

    e.on_effect_end(self)

  def on_turn_start(self):
    for effect in self.effects:
      effect.on_turn_start(self)
  def on_turn_end(self):
    rem_list: list[EffectInstance] = []
    for effect in self.effects:
      effect.on_turn_end(self)
      if effect.turns_left == 0:
        rem_list.append(effect)

    for effect in rem_list:
      self.removeEffect(effect)

  def setBoard(self, board: Board, new_y: int | None = None, new_x: int | None = None):
    if self._board:
      # remove self from the previous board
      # guaranteed to exists since this entity was there before but can't cast because of circular imports
      self._board[self.y][self.x].entity_cell=None  # pyright: ignore[reportOptionalMemberAccess]

    self._board = board

    if new_y: self.y = new_y
    if new_x: self.x = new_x

    # assume it exists since the user passed in the coordinates themselves
    self._board[self.y][self.x].entity_cell=self  # pyright: ignore[reportOptionalMemberAccess]

  @abstractmethod
  def die(self): ...

