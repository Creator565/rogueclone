from __future__ import annotations

from abc import ABC
from typing import TYPE_CHECKING, overload

from effect import EffectInstance
from gdefs import Vec2
from stats import Stat, Stats

if TYPE_CHECKING:
  from cells import CellType
  from effect import Effect



class Entity(ABC):
  def __init__(self, y: int, x: int, cell_type: CellType):
    self.stats: Stats = Stats()
    self.effects: list[EffectInstance] = []
    self.pos: Vec2 = Vec2(y,x)
    self.cell_type: CellType = cell_type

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

  def die(self): ...

