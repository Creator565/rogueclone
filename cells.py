from dataclasses import dataclass
from enum import Enum, auto
from typing import Literal

from entity import Entity


class CellType(Enum):
  EMPTY=auto()
  WALL=auto()
  PATH=auto()

  STAIRS_UP=auto()
  STAIR_DOWN=auto()
  DOOR=auto()

  LOOT=auto()
  PLAYER=auto()

  AQUATOR=auto()
  BAT=auto()
  CENTAUR=auto()
  DRAGON=auto()
  EMU=auto()
  VENUS_FLYTRAP=auto()
  GRIFFIN=auto()
  HOB_GOBLIN=auto()
  ICE_MONSTER=auto()
  JABBERWOCK=auto()
  KESTREL=auto()
  LEPRECHAUN=auto()
  MEDUSA=auto()
  NYMPH=auto()
  ORC=auto()
  PHANTOM=auto()
  QUAGGA=auto()
  RATTLESNAKE=auto()
  SNAKE=auto()
  TROLL=auto()
  BLACK_UNICORN=auto()
  VAMPIRE=auto()
  WRAITH=auto()
  XEROC=auto()
  YETI=auto()
  ZOMBIE=auto()

  @property
  def celldef(self): return CELLDEFS[self]

@dataclass(frozen=True)
class CellDef:
  char: str
  traversable: bool = True
  discoverable: bool = True

CELLDEFS: dict[CellType, CellDef]={
  CellType.EMPTY: CellDef("."),
  CellType.WALL: CellDef("#", False, False),
  CellType.STAIRS_UP: CellDef("/"),
  CellType.STAIR_DOWN: CellDef("\\"),
  CellType.PLAYER: CellDef("@"),
  CellType.LOOT: CellDef("*"),
  CellType.PATH: CellDef("=", discoverable=False),
  CellType.DOOR: CellDef("+", discoverable=False),
  CellType.AQUATOR: CellDef("A", traversable=False),
  CellType.BAT: CellDef("B", traversable=False),
  CellType.CENTAUR: CellDef("C", traversable=False),
  CellType.DRAGON: CellDef("D", traversable=False),
  CellType.EMU: CellDef("E", traversable=False),
  CellType.VENUS_FLYTRAP: CellDef("V", traversable=False),
  CellType.GRIFFIN: CellDef("G", traversable=False),
  CellType.HOB_GOBLIN: CellDef("H", traversable=False),
  CellType.ICE_MONSTER: CellDef("I", traversable=False),
  CellType.JABBERWOCK: CellDef("J", traversable=False),
  CellType.KESTREL: CellDef("K", traversable=False),
  CellType.LEPRECHAUN: CellDef("L", traversable=False),
  CellType.MEDUSA: CellDef("M", traversable=False),
  CellType.NYMPH: CellDef("N", traversable=False),
  CellType.ORC: CellDef("O", traversable=False),
  CellType.PHANTOM: CellDef("P", traversable=False),
  CellType.QUAGGA: CellDef("Q", traversable=False),
  CellType.RATTLESNAKE: CellDef("R", traversable=False),
  CellType.SNAKE: CellDef("S", traversable=False),
  CellType.TROLL: CellDef("T", traversable=False),
  CellType.BLACK_UNICORN: CellDef("B", traversable=False),
  CellType.VAMPIRE: CellDef("V", traversable=False),
  CellType.WRAITH: CellDef("W", traversable=False),
  CellType.XEROC: CellDef("X", traversable=False),
  CellType.YETI: CellDef("Y", traversable=False),
  CellType.ZOMBIE: CellDef("Z", traversable=False),
}

class Cell:
  def __init__(self, cell_type: CellType) -> None:
    self.base_cell: CellType = cell_type
    self.loot_cell: Literal[True] | None = None # store the pickup on this cell TODO: replace with List[Item] type
    self.entity_cell: Entity | None = None # store the entity on this cell
    self.discovered: bool = False

  @property
  def char(self):
    # return the char to be drawn with correct priority
    if self.entity_cell is not None:
      return self.entity_cell.cell_type.celldef.char
    elif self.loot_cell is not None:
      return CellType.LOOT.celldef.char
    else:
      return self.base_cell.celldef.char

  @property
  def traversable(self):
    # a cell is traversable only if everything in it is traversable
    traversable: bool = True

    if self.entity_cell is not None:
      traversable = traversable and self.entity_cell.cell_type.celldef.traversable
    if self.loot_cell is not None:
      traversable = traversable and CellType.LOOT.celldef.traversable

    traversable = traversable and self.base_cell.celldef.traversable
    return traversable

  @property
  def discoverable(self):
    # a cell is traversable only if everything in it is traversable
    discoverable: bool = True

    if self.entity_cell is not None:
      discoverable = discoverable and self.entity_cell.cell_type.celldef.discoverable
    if self.loot_cell is not None:
      discoverable = discoverable and CellType.LOOT.celldef.discoverable

    discoverable = discoverable and self.base_cell.celldef.discoverable
    return discoverable

