from __future__ import annotations

import random
from abc import ABC
from copy import deepcopy
from enum import Enum, auto
from typing import cast

from typing_extensions import override

from effect import Effect, EffectInstance, StatChange
from entity import Entity
from inventory_slots import InventorySlot


class ComponentId(Enum):
  CONSUMABLE = auto()
  THROWABLE = auto()
  EQUIPPABLE = auto()
  DISCOVERABLE = auto()
  CASTABLE = auto()

class ItemComponent(ABC):
  def __init__(self, component_id: ComponentId) -> None:
    self.component_id: ComponentId = component_id

  def deep_copy(self):
    return deepcopy(self)

  @override
  def __eq__(self, value: object, /) -> bool:
    if isinstance(value, ItemComponent):
      return self.component_id == value.component_id
    else:
      return False

  @override
  def __ne__(self, value: object, /) -> bool:
    return not self==value

  @override
  def __hash__(self) -> int:
    return hash(self.component_id)

class ConsumableComponent(ItemComponent):
  def __init__(self, consume_effect: Effect):
    super().__init__(ComponentId.CONSUMABLE)
    self.consume_effect: Effect = consume_effect

  def consume(self, target: Entity):
    _=target.addEffect(self.consume_effect)

  @override
  def __eq__(self, value: object, /) -> bool:
    if isinstance(value, ConsumableComponent):
      return self.component_id == value.component_id and self.consume_effect == value.consume_effect
    else:
      return False

  @override
  def __hash__(self) -> int:
    return hash((
      hash(self.component_id),
      hash(self.consume_effect)
    ))

class ThrowableComponent(ItemComponent):
  def __init__(self, throw_effect: Effect, max_throw_range: int) -> None:
    super().__init__(ComponentId.THROWABLE)
    self.throw_effect: Effect = throw_effect
    self.max_throw_range: int = max_throw_range

  def hit(self, target: Entity):
    _=target.addEffect(self.throw_effect)

  @override
  def __eq__(self, value: object, /) -> bool:
    if isinstance(value, ThrowableComponent):
      return self.component_id == value.component_id and self.throw_effect == value.throw_effect and self.max_throw_range == value.max_throw_range
    else:
      return False

  @override
  def __hash__(self) -> int:
    return hash((
      hash(self.component_id),
      hash(self.throw_effect),
      hash(self.max_throw_range)
    ))

class CastableComponent(ItemComponent):
  def __init__(self, cast_effect: Effect) -> None:
    super().__init__(ComponentId.CASTABLE)
    self.cast_effect: Effect = cast_effect

  def hit(self, target: Entity):
    _=target.addEffect(self.cast_effect)

  @override
  def __eq__(self, value: object, /) -> bool:
    if isinstance(value, ThrowableComponent):
      return self.component_id == value.component_id and self.cast_effect == value.throw_effect
    else:
      return False

  @override
  def __hash__(self) -> int:
    return hash((
      hash(self.component_id),
      hash(self.cast_effect),
    ))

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

    self.applied_effects = []

  def reEquip(self, target: Entity):
    self.unequip(target)
    self.equip(target)

  @override
  def __eq__(self, value: object, /) -> bool:
    if isinstance(value, EquippableComponent):
      return self.component_id == value.component_id and self.inventory_slot == value.inventory_slot and self.stat_changes==value.stat_changes
    else:
      return False

  @override
  def __hash__(self) -> int:
    return hash((
      hash(self.component_id),
      hash(self.inventory_slot),
      hash(tuple(self.stat_changes))
    ))

_unused_colors = [
    "red", "orange", "yellow", "green", "blue", "purple", "pink", "brown",
    "black", "white", "gray", "silver", "gold", "cyan", "magenta", "teal",
    "navy", "maroon", "turquoise", "violet", "indigo", "lavender", "beige",
    "tan", "olive", "lime", "coral", "salmon", "peach", "crimson", "scarlet",
    "aqua", "mint", "burgundy", "rose", "amber", "ivory", "khaki", "plum",
    "lilac", "mustard", "bronze", "copper", "cream", "fuchsia", "azure",
]
_unused_scroll_names = [
    "blu zimrok", "potrhov sna klis", "eep yuwed", "mungfa erkbek", "xo zantorg ulk", "snikwun ala",
    "vly oxyshu", "gop nejtem werg", "klibot ashfid", "zok prokmur", "ther seflech", "arze umtox vom",
    "dalf ingsri", "yot evsgar", "bjor nelgwah", "hyd poviv", "rhov aksmik", "tursnih zeb",
    "zeb tarrok", "ulk prosnik", "mik vlyarg", "wahsef blo", "org yotmung", "klis anereb", "pok fidgop tem", "snaeesh ur",
    "nih rhovwun", "ag zimbek", "tox lechmur", "erk uviv sri", "yuoxy dalf", "bot nejpot", "shu garkho", "zon abwed",
    "evs tursklis", "mur ingzok oro", "gid wergpay", "aks bluhyd", "sef nelgtox", "fri dum saks", "quo vaxin",
    "lum pelgrit", "esk onarva", "jov ithquen", "nak rumsol vi", "osk bremta", "plu zagwen", "ix morduth",
]
class DiscoverableComponent(ItemComponent):
  def __init__(self, name: str, color: str | None = None, scroll_name: str | None = None):
    super().__init__(ComponentId.DISCOVERABLE)
    self.name: str = name

    self.color: str = _unused_colors.pop(random.randrange(len(_unused_colors))) if color is None else color
    self.scroll_name: str = _unused_scroll_names.pop(random.randrange(len(_unused_scroll_names))) if scroll_name is None else scroll_name

    self.discovered: bool = False

  @property
  def fake_name(self):
    fake_name = self.name
    fake_name = fake_name.replace("{color}", self.color)
    fake_name = fake_name.replace("{scroll_name}", self.scroll_name)
    return fake_name

  @override
  def deep_copy(self) -> DiscoverableComponent:
    return DiscoverableComponent(
      self.name,
      self.color
    )

  # all items of the same type(copied from the same blueprint) share the same discoverable status
  # so doing this makes it VERY easy to implement name discovery
  # YIPEE
  def __deepcopy__(self, memo): return self  # pyright: ignore[reportUnknownParameterType, reportMissingParameterType]

  @override
  def __eq__(self, value: object, /) -> bool:
    if isinstance(value, DiscoverableComponent):
      return self.component_id == value.component_id and self.name == value.name and self.color == value.color
    else:
      return False

  @override
  def __hash__(self) -> int:
    return hash((
      hash(self.component_id),
      hash(self.name),
      hash(self.color)
    ))

