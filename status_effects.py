from abc import ABC
from enum import Enum, auto
from typing import cast

from typing_extensions import override

from effect import Effect
from entity import Entity
from stats import Stat


class StatusEffectId(Enum):
  REGENERATION = auto()

class StatusEffect(Effect, ABC):
  def __init__(self, status_id: StatusEffectId, lvl: int, duration: int, name: str):
    self.status_id: StatusEffectId = status_id
    super().__init__(lvl, duration, True, name)

  @override
  def __eq__(self, value: object, /) -> bool:
    if isinstance(value, StatusEffect):
      return self.status_id==value.status_id and super().__eq__(value)
    else:
      return False

class RegenStatusEffect(StatusEffect):
  def __init__(self, lvl: int, duration: int):
    super().__init__(StatusEffectId.REGENERATION, lvl, duration, "Regeneration")

  @override
  def deep_copy(self) -> Effect:
    return RegenStatusEffect(self.lvl, cast(int, self.duration))

  @override
  def on_turn_start(self, target: Entity) -> None:
    target.applyStatChange(Stat.HEALTH, self.lvl//2)

