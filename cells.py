from dataclasses import dataclass
from enum import Enum, auto


class CellType(Enum):
  EMPTY=auto()
  WALL=auto()
  STAIRS_UP=auto()
  STAIR_DOWN=auto()
  PLAYER=auto()
@dataclass(frozen=True)
class CharDef:
  char: str
  traversable: bool = True


CELLCHARDEFS: dict[CellType, CharDef]={
  CellType.EMPTY: CharDef("."),
  CellType.WALL: CharDef("#", False),
  CellType.STAIRS_UP: CharDef("/"),
  CellType.STAIR_DOWN: CharDef("\\"),
  CellType.PLAYER: CharDef("@")
}
