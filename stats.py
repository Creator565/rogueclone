from __future__ import annotations

import random
from dataclasses import dataclass
from enum import Enum, auto
from typing import Literal, overload

from typing_extensions import override


def clamp(val: int, low_bound: int, high_bound: int) -> int:
  return max(low_bound, min(high_bound, val))

class Stat(Enum):
  HEALTH = auto()
  MAX_HEALTH = auto()
  AC = auto()
  STRENGHT = auto()
  LEVEL = auto()
  DAMAGE_BONUS = auto()
  DAMAGE_ROLL = auto()

@dataclass
class DiceRollDef:
  d4: int = 0
  d6: int = 0
  d8: int = 0
  d10: int = 0
  d12: int = 0
  d16: int = 0
  d20: int = 0

  def roll(self):
    total = 0
    for _ in range(self.d4):
      total+=random.randint(1,4)
    for _ in range(self.d6):
      total+=random.randint(1,6)
    for _ in range(self.d8):
      total+=random.randint(1,8)
    for _ in range(self.d10):
      total+=random.randint(1,10)
    for _ in range(self.d12):
      total+=random.randint(1,12)
    for _ in range(self.d16):
      total+=random.randint(1,16)
    for _ in range(self.d20):
      total+=random.randint(1,20)

    return total

  def __add__(self, other: DiceRollDef):
    return DiceRollDef(
      d4 = self.d4 + other.d4,
      d6 = self.d6 + other.d6,
      d8 = self.d8 + other.d8,
      d10 = self.d10 + other.d10,
      d12 = self.d12 + other.d12,
      d16 = self.d16 + other.d16,
      d20 = self.d20 + other.d20,
    )

  def __sub__(self, other: DiceRollDef):
    return DiceRollDef(
      d4 = self.d4 - other.d4,
      d6 = self.d6 - other.d6,
      d8 = self.d8 - other.d8,
      d10 = self.d10 - other.d10,
      d12 = self.d12 - other.d12,
      d16 = self.d16 - other.d16,
      d20 = self.d20 - other.d20,
    )

  def __neg__(self):
    return DiceRollDef(-self.d4,-self.d6,-self.d8,-self.d10,-self.d12,-self.d16,-self.d20)

  @override
  def __hash__(self) -> int:
    return hash((
      self.d4,
      self.d6,
      self.d8,
      self.d10,
      self.d12,
      self.d16,
      self.d20
    ))

@dataclass
class Stats:
  damage_roll: DiceRollDef
  level: int=1
  health: int=0
  max_health: int=0
  ac: int=0
  strenght: int=0
  damage_bonus: int = 0

  @overload
  def applyChange(self, stat: Literal[Stat.DAMAGE_BONUS], change: DiceRollDef) -> None: ...
  @overload
  def applyChange(self, stat: Stat, change: int) -> None: ...

  def applyChange(self, stat: Stat, change: int | DiceRollDef):
    if isinstance(change, int):
      match stat:  # pyright: ignore[reportMatchNotExhaustive]
        case Stat.HEALTH:
          self.health+=change
          self.health = clamp(self.health, 0, self.max_health)
        case Stat.MAX_HEALTH:
          self.max_health+=change
          self.health+=change
        case Stat.AC:
          self.ac+=change
        case Stat.STRENGHT:
          self.strenght+=change
        case Stat.LEVEL:
          self.level+=change
        case Stat.DAMAGE_BONUS:
          self.damage_bonus+=change
    else:
      self.damage_roll+=change


  @overload
  def getStat(self, stat: Literal[Stat.DAMAGE_BONUS]) -> DiceRollDef: ...  # pyright: ignore[reportOverlappingOverload]
  @overload
  def getStat(self, stat: Stat) -> int: ...

  def getStat(self, stat: Stat) -> int | DiceRollDef:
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
      case Stat.DAMAGE_BONUS:
        return self.damage_bonus
      case Stat.DAMAGE_ROLL:
        return self.damage_roll

  @overload
  def setStat(self, stat: Literal[Stat.DAMAGE_BONUS], newval: DiceRollDef) -> None: ...
  @overload
  def setStat(self, stat: Stat, newval: int) -> None: ...

  def setStat(self, stat: Stat, newval: int | DiceRollDef):
    if isinstance(newval, int):
      match stat:  # pyright: ignore[reportMatchNotExhaustive]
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
        case Stat.DAMAGE_BONUS:
          self.damage_bonus=newval
    else:
      self.damage_roll=newval

D8 = DiceRollDef(d8=1)
D20 = DiceRollDef(d20=1)
