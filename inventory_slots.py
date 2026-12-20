# here just to avoid the circular import
from enum import Enum, auto


class InventorySlot(Enum):
  GENERAL = auto()
  WEAPON = auto()
  ARMOR = auto()
