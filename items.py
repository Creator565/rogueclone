from __future__ import annotations

from copy import deepcopy
from enum import Enum, auto
from typing import TYPE_CHECKING, Literal, cast, overload

from typing_extensions import override

import msg
from effect import DamageEffect, Effect, StatChange
from entity import Entity
from inventory_slots import InventorySlot
from item_components import (
  CastableComponent,
  ComponentId,
  ConsumableComponent,
  DiscoverableComponent,
  EquippableComponent,
  ItemComponent,
  ThrowableComponent,
)
from stats import DiceRollDef, Stat

if TYPE_CHECKING:
  from cells import Cell

class ItemIdBase:
  """Marker class to get the multilayer enum working"""

class ItemId:
  class Weapon(ItemIdBase, Enum):
    MACE = auto()
    LONG_SWORD = auto()
    DAGGER = auto()
    TWO_HANDED_SWORD = auto()
    SPEAR = auto()
    ROCK = auto()
    DART = auto()
    SHURIKEN = auto()

  class Armor(ItemIdBase, Enum):
    LEATHER = auto()
    RING = auto()
    STUDDED_LEATHER = auto()
    SCALE = auto()
    CHAIN = auto()
    SPLINT = auto()
    BANDED = auto()
    PLATE = auto()

  class Potion(ItemIdBase, Enum):
    REGENERATION = auto()
    GREATER_REGENERATION = auto()
    HEALING = auto()
    GREATER_HEALING = auto()
    POISON = auto()
    GAIN_STRENGHT = auto()
    RAISE_LEVEL = auto()
    HARMING = auto()

  class Scroll(ItemIdBase, Enum):
    FREEZE = auto()
    SLEEP = auto()
    ENCHANT_ARMOR = auto()
    TELEPORT = auto()
    ENCHANT_WEAPON = auto()
    SUMMON = auto()
    REMOVE_CURSE = auto()
    DISCOVER_MAP = auto()

  class Wand(ItemIdBase, Enum):
    LIGHTNING = auto()
    FIRE = auto()
    COLD = auto()
    MAGIC_MISSILE = auto()
    NOTHING = auto()
    TELEPORT = auto()

class Item:
  def __init__(self, item_id: ItemIdBase, durability: int | None, display_name: str, components: list[ItemComponent]) -> None:
    self.item_id: ItemIdBase = item_id
    self.max_durability: int | None = durability
    self.durability: int | None = durability
    self._display_name: str = display_name
    self.components: list[ItemComponent] = components

  @property
  def display_name(self) -> str:
    if (discoverable := self.getComponent(ComponentId.DISCOVERABLE)) is not None:
      if not discoverable.discovered:
        return discoverable.fake_name
      else:
        return self._display_name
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
  @overload
  def getComponent(self, component_id: Literal[ComponentId.CASTABLE]) -> CastableComponent | None: ...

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

      msg.queueMessage(f"You consumed a {self.display_name}")

  def throw(self, target: Cell):
    if (throwable := self.getComponent(ComponentId.THROWABLE)) is not None:
      if target.entity_cell is not None:
        msg.queueMessage(f"Hit the {target.entity_cell.display_name} with {self.display_name}")
        throwable.hit(target.entity_cell)
      else:
        msg.queueMessage(f"Threw {self.display_name} and hit the ground")

      if self.durability is not None:
        self.durability-=1
        if self.durability==0:
          msg.queueMessage(f"{self.display_name} broke")
          return

      target.loot_cell.append(self) # add to ground only if it didn't break

  def cast_item(self, target: Entity):
    if (castable := self.getComponent(ComponentId.CASTABLE)) is not None:
      msg.queueMessage(f"Hit the {target.display_name} with {self.display_name}")
      castable.hit(target)

      if self.durability is not None:
        self.durability-=1
        if self.durability==0:
          msg.queueMessage(f"{self.display_name} broke")
          return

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

  def deep_copy(self):
    return deepcopy(self)

  @override
  def __eq__(self, value: object, /) -> bool:
    if isinstance(value, Item):
      return self.item_id == value.item_id and self.max_durability == value.max_durability and self.durability == value.durability and self._display_name == value._display_name and self.components==value.components
    else:
      return False

  @override
  def __ne__(self, value: object, /) -> bool:
    return not self==value

  @override
  def __hash__(self) -> int:
    return hash((
      hash(self.item_id),
      hash(self.max_durability),
      hash(self.durability),
      hash(self._display_name),
      hash(tuple(self.components))
    ))

class MeleeWeapon(Item):
  def __init__(self, item_id: ItemId.Weapon, display_name: str, damage_roll_bonus: DiceRollDef, bonus_damage: int, throw_damage: DiceRollDef, throw_range: int, durability: int | None = None) -> None:
    equip_component = EquippableComponent(
      InventorySlot.WEAPON,
      [
        StatChange(Stat.DAMAGE_ROLL, damage_roll_bonus),
        StatChange(Stat.DAMAGE_BONUS, bonus_damage)
      ]
    )

    throw_component = ThrowableComponent(DamageEffect(throw_damage), throw_range)

    super().__init__(item_id, durability, display_name, [equip_component, throw_component])

  @property
  def bonus_damage(self) -> int:
    component = cast(EquippableComponent, self.getComponent(ComponentId.EQUIPPABLE))
    for stat_change in component.stat_changes:
      if stat_change.stat == Stat.DAMAGE_BONUS:
        return cast(int, stat_change.change)
    return 0 # should never happen

  @bonus_damage.setter
  def bonus_damage(self, value: int):
    component = cast(EquippableComponent, self.getComponent(ComponentId.EQUIPPABLE))
    for stat_change in component.stat_changes:
      if stat_change.stat == Stat.DAMAGE_BONUS:
        stat_change.change = value

  @property
  @override
  def display_name(self) -> str:
    if (discoverable := self.getComponent(ComponentId.DISCOVERABLE)) is not None:
      if not discoverable.discovered:
        return discoverable.fake_name
      else:
        return self._display_name + f" +{self.bonus_damage}"
    else:
      return self._display_name+ f" +{self.bonus_damage}"

class ThrowingWeapon(Item):
  def __init__(self, item_id: ItemId.Weapon, display_name: str, throw_damage: DiceRollDef, throw_range: int, bonus_damage: int, durability: int | None = 1) -> None:
    throw_component = ThrowableComponent(DamageEffect(throw_damage, bonus_damage), throw_range)

    super().__init__(item_id, durability, display_name, [throw_component])

  @property
  def bonus_damage(self) -> int:
    component = cast(ThrowableComponent, self.getComponent(ComponentId.THROWABLE))
    return cast(DamageEffect, component.throw_effect).damage_flat

  @bonus_damage.setter
  def bonus_damage(self, value: int):
    component = cast(ThrowableComponent, self.getComponent(ComponentId.THROWABLE))
    cast(DamageEffect, component.throw_effect).damage_flat = value

  @property
  @override
  def display_name(self) -> str:
    if (discoverable := self.getComponent(ComponentId.DISCOVERABLE)) is not None:
      if not discoverable.discovered:
        return discoverable.fake_name
      else:
        return self._display_name + f" +{self.bonus_damage}"
    else:
      return self._display_name+ f" +{self.bonus_damage}"
class Armor(Item):
  def __init__(self, item_id: ItemId.Armor, display_name: str, ac_bonus: int, durability: int | None = None) -> None:
    equip_component = EquippableComponent(
      InventorySlot.ARMOR,
      [StatChange(Stat.AC, ac_bonus)]
    )

    super().__init__(item_id, durability, display_name, [equip_component])

class Potion(Item):
  def __init__(self, item_id: ItemId.Potion, display_name: str, effect: Effect) -> None:
    consume_component = ConsumableComponent(effect)
    throw_component = ThrowableComponent(effect, 3)
    super().__init__(item_id, 1, display_name, [consume_component, throw_component, DiscoverableComponent("{color} potion")])

class Scroll(Item):
  def __init__(self, item_id: ItemId.Scroll, display_name: str, effect: Effect, castable: bool = True) -> None:
    consume_component = ConsumableComponent(effect)
    if castable:
      cast_component = CastableComponent(effect)

    if castable:
      super().__init__(item_id, 1, display_name, [consume_component, cast_component, DiscoverableComponent("scroll of {scroll_name}")])  # pyright: ignore[reportPossiblyUnboundVariable]
    else:
      super().__init__(item_id, 1, display_name, [consume_component, DiscoverableComponent("scroll of {scroll_name}")])

class Wand(Item):
  def __init__(self, item_id: ItemId.Wand, display_name: str, effect: Effect, uses: int, castable: bool = True) -> None:
    consume_component = ConsumableComponent(effect)
    if castable:
      cast_component = CastableComponent(effect)

    if castable:
      super().__init__(item_id, uses, display_name, [consume_component, cast_component, DiscoverableComponent("wand of {scroll_name}")])  # pyright: ignore[reportPossiblyUnboundVariable]
    else:
      super().__init__(item_id, uses, display_name, [consume_component, DiscoverableComponent("wand of {scroll_name}")])

