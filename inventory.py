from collections.abc import Generator
from typing import Literal, cast, overload

import msg
from entity import Entity
from inventory_slots import InventorySlot
from item_components import ComponentId
from items import Item


class Inventory:
  def __init__(self):
    self._general: dict[Item, int] = {}
    self.weapon: Item | None = None
    self.armor: Item | None = None

  def addItem(self, slot: InventorySlot, item: Item):
    self._general[item] = self._general.get(item, 0) + 1
    if slot != InventorySlot.GENERAL:
      self.equipItem(slot, item)

  def removeItem(self, slot: InventorySlot, item: Item):
    if slot != InventorySlot.GENERAL and self.getItem(slot) is not None:
      self.unequipItem(slot)

    if not self._general.get(item): return
    self._general[item] -= 1
    if self._general[item] == 0:
      _=self._general.pop(item)

  def equipItem(self, slot: InventorySlot, item: Item):
    """This function moves an item from the general inventory to a specilized slot"""
    from player import player  # here to avoid circular imports

    if self._general.get(item, None) is None:
      msg.queueMessage(f"{item.display_name} is not in inventory")
      msg.displayMessages()
      return

    match slot:
      case InventorySlot.WEAPON:
        if self.weapon is None:
          if (equippable := item.getComponent(ComponentId.EQUIPPABLE)) is not None:
            if equippable.inventory_slot != InventorySlot.WEAPON:
              msg.queueMessage(f"Cannot equip {item.display_name} in weapon slot")
              msg.displayMessages()
              return

            self.weapon = item
            item.equip(player)
        else:
          msg.queueMessage("Weapon slot occupied")
          msg.displayMessages()
          return
      case InventorySlot.ARMOR:
        if self.armor is None:
          if (equippable := item.getComponent(ComponentId.EQUIPPABLE)) is not None:
            if equippable.inventory_slot != InventorySlot.ARMOR:
              msg.queueMessage(f"Cannot equip {item.display_name} in armor slot")
              msg.displayMessages()
              return

            self.armor = item
            item.equip(player)
        else:
          msg.queueMessage("Armor slot occupied")
          msg.displayMessages()
          return
      case InventorySlot.GENERAL:
        return

    self.removeItem(InventorySlot.GENERAL, item)

  def unequipItem(self, slot: InventorySlot):
    """This function moves an item from a specilized slot to the general inventory"""
    from player import player  # here to avoid circular imports

    match slot:
      case InventorySlot.WEAPON:
        if self.weapon is None:
          msg.queueMessage("Weapon slot is already empty")
          msg.displayMessages()
          return
        else:
          self.weapon.unequip(player)
          self.addItem(InventorySlot.GENERAL, self.weapon)
          self.weapon = None
      case InventorySlot.ARMOR:
        if self.armor is None:
          msg.queueMessage("Armor slot is already empty")
          msg.displayMessages()
          return
        else:
          self.armor.unequip(player)
          self.addItem(InventorySlot.GENERAL, self.armor)
          self.armor = None
      case InventorySlot.GENERAL:
        return

  def consumeItem(self, index: int, target: Entity) -> bool:
    """Consumes item at index and returns True if it no longer exists else False"""
    item = self.getItem(InventorySlot.GENERAL, index)
    self.removeItem(InventorySlot.GENERAL, item)
    stack_finished = self.getItem(InventorySlot.GENERAL, index) != item
    use_copy = item.deep_copy()
    use_copy.consume(target)
    if use_copy.durability is not None and use_copy.durability > 0:
      self.addItem(InventorySlot.GENERAL, use_copy)
      return False
    return stack_finished

  @overload
  def getItem(self, slot: Literal[InventorySlot.GENERAL], index: int, /) -> Item: ...
  @overload
  def getItem(self, slot: InventorySlot, /) -> Item | None: ...

  def getItem(self, slot: InventorySlot, index: int | None = None, /) -> Item | None:
    """Get a reference to the item in a specilized slot or a specific item in the general inventory"""
    match slot:
      case InventorySlot.WEAPON:
        return self.weapon
      case InventorySlot.ARMOR:
        return self.armor
      case InventorySlot.GENERAL:
        index = cast(int, index)
        if index >= len(self._general): return None
        return list(self._general.keys())[index]

  @property
  def unique_items(self):
    return len(self._general)

  def __iter__(self) -> Generator[tuple[Item, int]]:
    yield from self._general.items()

