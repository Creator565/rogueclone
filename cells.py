from dataclasses import dataclass
from enum import Enum, auto

from entity import Entity


class CellType(Enum):
  EMPTY=auto()
  WALL=auto()
  STAIRS_UP=auto()
  STAIR_DOWN=auto()
  PLAYER=auto()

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
  CellType.PLAYER: CellDef("@")
}

class Cell:
  def __init__(self, cell_type: CellType) -> None:
    self.base_cell: CellType = cell_type
    self.loot_cell: tuple[CellType,None] | None = None # store the pickup on this cell TODO: replace with List[Item] type
    self.entity_cell: Entity | None = None # store the entity on this cell
    self.discovered: bool = False

  @property
  def char(self): return CELLDEFS[self.base_cell].char
  @property
  def traversable(self): return CELLDEFS[self.base_cell].traversable
  @property
  def discoverable(self): return CELLDEFS[self.base_cell].discoverable

