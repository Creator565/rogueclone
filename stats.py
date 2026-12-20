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
        self.health = clamp(self.health, 0, self.max_health)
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
