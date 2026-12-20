from __future__ import annotations

from enum import Enum, auto
from typing import TYPE_CHECKING, Literal, overload

from effect import StatChange
from entity import Entity
from inventory_slots import InventorySlot
from item_components import (
  ComponentId,
  ConsumableComponent,
  DiscoverableComponent,
  EquippableComponent,
  ItemComponent,
  ThrowableComponent,
)
from stats import DiceRollDef, Stat
from status_effects import StatusEffect

if TYPE_CHECKING:
  from cells import Cell


class ItemId:
  class Weapon(Enum):
    MACE = auto()

  class Armor(Enum):
    CHAIN = auto()

class Item:
  def __init__(self, item_id: ItemId, durability: int | None, display_name: str, components: list[ItemComponent]) -> None:
    self.item_id: ItemId = item_id
    self.max_durability: int | None = durability
    self.durability: int | None = durability
    self._display_name: str = display_name
    self.components: list[ItemComponent] = components

  @property
  def display_name(self):
    if (discoverable := self.getComponent(ComponentId.DISCOVERABLE)) is not None:
      if not discoverable.discovered:
        return discoverable.fake_name
      else:
        return self._display_name


  @overload
  def getComponent(self, component_id: Literal[ComponentId.CONSUMABLE]) -> ConsumableComponent | None: ...
  @overload
  def getComponent(self, component_id: Literal[ComponentId.THROWABLE]) -> ThrowableComponent | None: ...
  @overload
  def getComponent(self, component_id: Literal[ComponentId.EQUIPPABLE]) -> EquippableComponent | None: ...
  @overload
  def getComponent(self, component_id: Literal[ComponentId.DISCOVERABLE]) -> DiscoverableComponent | None: ...

  def getComponent(self, component_id: ComponentId):
    for component in self.components:
      if component.component_id == component_id:
        return component

    return None

  def consume(self, target: Entity):
    if (consumable := self.getComponent(ComponentId.CONSUMABLE)) is not None:
      consumable.consume(target)
      if self.durability is not None:
        self.durability-=1

      if (discoverable := self.getComponent(ComponentId.DISCOVERABLE)) is not None:
        discoverable.discovered = True

  def throw(self, target: Entity | Cell):
    if (throwable := self.getComponent(ComponentId.THROWABLE)) is not None:
      if isinstance(target, Entity):
        throwable.hit(target)
      else:
        target.loot_cell.append(self)

      if self.durability is not None:
        self.durability-=1

  def equip(self, target: Entity):
    # equippable items have no durability on equip
    if (equippable := self.getComponent(ComponentId.EQUIPPABLE)) is not None:
      equippable.equip(target)

      if (discoverable := self.getComponent(ComponentId.DISCOVERABLE)) is not None:
        discoverable.discovered = True

  def unequip(self, target: Entity):
    # equippable items have no durability on equip
    if (equippable := self.getComponent(ComponentId.EQUIPPABLE)) is not None:
      equippable.unequip(target)

  def reEquip(self, target: Entity):
    # equippable items have no durability on equip
    if (equippable := self.getComponent(ComponentId.EQUIPPABLE)) is not None:
      equippable.reEquip(target)

class MeleeWeapon(Item):
  def __init__(self, item_id: ItemId, display_name: str, damage_roll_bonus: DiceRollDef, bonus_damage: int, durability: int | None = None) -> None:
    equip_component = EquippableComponent(
      InventorySlot.WEAPON,
      [
        StatChange(Stat.DAMAGE_ROLL, damage_roll_bonus),
        StatChange(Stat.DAMAGE_BONUS, bonus_damage)
      ]
    )

    super().__init__(item_id, durability, display_name, [equip_component])

class Potion(Item):
  def __init__(self, item_id: ItemId, display_name: str, effect: StatusEffect) -> None:
    consume_component = ConsumableComponent(effect)
    super().__init__(item_id, 1, display_name, [consume_component, DiscoverableComponent(display_name)])

