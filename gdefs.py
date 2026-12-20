from typing_extensions import override


class Vec2:
  def __init__(self, y: int, x: int):
    self.y: int = y
    self.x: int = x

  @override
  def __eq__(self, value: object, /) -> bool:
    if isinstance(value, Vec2):
      return self.x==value.x and self.y==value.y
    else:
      return False

  @override
  def __hash__(self) -> int:
    return hash((hash(self.x), hash(self.y)))

class Rect:
  def __init__(self, p1: Vec2, p2: Vec2):
    miny=min(p1.y, p2.y)
    minx=min(p1.x,p2.x)
    maxy=max(p1.y, p2.y)
    maxx=max(p1.x,p2.x)

    self.p1: Vec2 = Vec2(miny,minx)
    self.p2: Vec2 = Vec2(maxy, maxx)
