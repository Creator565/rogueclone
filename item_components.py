import random
from enum import Enum, auto
from typing import cast

from effect import Effect, EffectInstance, StatChange
from entity import Entity
from inventory_slots import InventorySlot


class ComponentId(Enum):
  CONSUMABLE = auto()
  THROWABLE = auto()
  EQUIPPABLE = auto()
  DISCOVERABLE = auto()

class ItemComponent:
  def __init__(self, component_id: ComponentId) -> None:
    self.component_id: ComponentId = component_id

class ConsumableComponent(ItemComponent):
  def __init__(self, consume_effect: Effect):
    super().__init__(ComponentId.CONSUMABLE)
    self.consume_effect: Effect = consume_effect

  def consume(self, target: Entity):
    _=target.addEffect(self.consume_effect)

class ThrowableComponent(ItemComponent):
  def __init__(self, throw_effect: Effect, max_throw_range: int) -> None:
    super().__init__(ComponentId.THROWABLE)
    self.throw_effect: Effect = throw_effect
    self.max_throw_range: int = max_throw_range

  def hit(self, target: Entity):
    _=target.addEffect(self.throw_effect)

class EquippableComponent(ItemComponent):
  def __init__(self, inventory_slot: InventorySlot, stat_changes: list[StatChange]) -> None:
    super().__init__(ComponentId.EQUIPPABLE)
    self.applied_effects: list[EffectInstance] = []
    self.inventory_slot: InventorySlot = inventory_slot
    self.stat_changes: list[StatChange] = stat_changes

  def equip(self, target: Entity):
    for effect in self.stat_changes:
      # StatChange effects are not instant so the result is never None
      self.applied_effects.append(cast(EffectInstance, target.addEffect(effect)))

  def unequip(self, target: Entity):
    for effect in self.applied_effects:
      target.removeEffect(effect)

  def reEquip(self, target: Entity):
    self.unequip(target)
    self.equip(target)

_unused_colors = [
    "red", "orange", "yellow", "green", "blue", "purple", "pink", "brown",
    "black", "white", "gray", "silver", "gold", "cyan", "magenta", "teal",
    "navy", "maroon", "turquoise", "violet", "indigo", "lavender", "beige",
    "tan", "olive", "lime", "coral", "salmon", "peach", "crimson", "scarlet",
    "aqua", "mint", "burgundy", "rose", "amber", "ivory", "khaki", "plum",
    "lilac", "mustard", "bronze", "copper", "cream", "fuchsia", "azure",
]
class DiscoverableComponent(ItemComponent):
  def __init__(self, name: str):
    super().__init__(ComponentId.DISCOVERABLE)
    self.name: str = name
    self.color: str = random.choice(_unused_colors)
    _unused_colors.remove(self.color)
    self.discovered: bool = False

  @property
  def fake_name(self):
    return self.name.replace("{color}", self.color)


