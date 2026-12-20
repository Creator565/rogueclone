from collections.abc import Generator

from items import Item, ItemId, ItemComponent

class Inventory:
  @property
  def unique_items(self):
    return len(self._dict)

  def __init__(self):
    self._dict: dict[str, int] = {}
    for i in range(100):
      self._dict[str(i)]=1

  def __iter__(self) -> Generator[tuple[str, int]]:
    yield from self._dict.items()

