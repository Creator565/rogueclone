from __future__ import annotations

from abc import ABC
from dataclasses import dataclass
from enum import Enum, auto
from typing import TYPE_CHECKING, overload

from gdefs import Vec2

if TYPE_CHECKING:
  from cells import CellType
  from effect import Effect


class Stat(Enum):
  HEALTH = auto()
  MAX_HEALTH = auto()
  AC = auto()
  STRENGHT = auto()
  LEVEL = auto()

@dataclass
class Stats:
  level: int=0
  health: int=0
  max_health: int=0
  ac: int=0
  strenght: int=0

  def applyChange(self, stat: Stat, change: int):
    match stat:
      case Stat.HEALTH:
        self.health+=change
      case Stat.MAX_HEALTH:
        self.max_health+=change
      case Stat.AC:
        self.ac+=change
      case Stat.STRENGHT:
        self.strenght+=change
      case Stat.LEVEL:
        self.level+=change

  def getStat(self, stat: Stat) -> int:
    match stat:
      case Stat.HEALTH:
        return self.health
      case Stat.MAX_HEALTH:
        return self.max_health
      case Stat.AC:
        return self.ac
      case Stat.STRENGHT:
        return self.strenght
      case Stat.LEVEL:
        return self.level

  def setStat(self, stat: Stat, newval: int):
    match stat:
      case Stat.HEALTH:
        self.health=newval
      case Stat.MAX_HEALTH:
        self.max_health=newval
      case Stat.AC:
        self.ac=newval
      case Stat.STRENGHT:
        self.strenght=newval
      case Stat.LEVEL:
        self.level=newval

class Entity(ABC):
  def __init__(self, y: int, x: int, cell_type: CellType):
    self.stats: Stats = Stats()
    self.effects: list[Effect] = []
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

  def addEffect(self, effect: Effect):
    effect.on_effect_start(self)
    if effect.duration != "instant":
      self.effects.append(effect)

  @overload
  def removeEffect(self, effect: Effect, /) -> None: ...
  @overload
  def removeEffect(self, index: int, /) -> None: ...

  def removeEffect(self, effect_or_index: Effect | int) -> None:
    if isinstance(effect_or_index, int):
        e = self.effects.pop(effect_or_index)
    else:
        e = self.effects.pop(self.effects.index(effect_or_index))

    e.on_effect_end(self)

  def on_turn_start(self):
    for effect in self.effects:
      effect.on_turn_start(self)
  def on_turn_end(self):
    for effect in self.effects:
      effect.on_turn_end(self)

  def die(self): ...

