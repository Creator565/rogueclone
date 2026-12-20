from dataclasses import dataclass
from enum import Enum, auto
from typing import Literal

from entity import Entity


class CellType(Enum):
  EMPTY=auto()
  WALL=auto()
  STAIRS_UP=auto()
  STAIR_DOWN=auto()
  PLAYER=auto()
  LOOT=auto()
  PATH=auto()
  DOOR=auto()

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
  CellType.DOOR: CellDef("+", discoverable=False)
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

