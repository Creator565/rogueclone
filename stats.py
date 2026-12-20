import random
from dataclasses import dataclass
from enum import Enum, auto


def clamp(val: int, low_bound: int, high_bound: int) -> int:
  return max(low_bound, min(high_bound, val))

class Stat(Enum):
  HEALTH = auto()
  MAX_HEALTH = auto()
  AC = auto()
  STRENGHT = auto()
  LEVEL = auto()
  DAMAGE_BONUS = auto()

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

@dataclass
class Stats:
  damage_roll: DiceRollDef
  level: int=0
  health: int=0
  max_health: int=0
  ac: int=0
  strenght: int=0
  damage_bonus: int = 0

  def applyChange(self, stat: Stat, change: int):
    match stat:
      case Stat.HEALTH:
        self.health+=change
        self.health = clamp(self.health, 0, self.max_health)
      case Stat.MAX_HEALTH:
        self.max_health+=change
      case Stat.AC:
        self.ac+=change
      case Stat.STRENGHT:
        self.strenght+=change
      case Stat.LEVEL:
        self.level+=change
      case Stat.DAMAGE_BONUS:
        self.damage_bonus+=change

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
      case Stat.DAMAGE_BONUS:
        return self.damage_bonus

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
      case Stat.DAMAGE_BONUS:
        self.damage_bonus=newval

D8 = DiceRollDef(d8=1)
D20 = DiceRollDef(d20=1)
