from abc import ABC
from enum import Enum, auto

from typing_extensions import override

from effect import Effect
from entity import Entity, Stat


class StatusEffectId(Enum):
  REGENERATION = auto()

class StatusEffect(Effect, ABC):
  def __init__(self, status_id: StatusEffectId, lvl: int, duration: int):
    self.status_id: StatusEffectId = status_id
    super().__init__(lvl, duration, True)

  @override
  def __eq__(self, value: object, /) -> bool:
    if isinstance(value, StatusEffect):
      return self.status_id==value.status_id and super().__eq__(value)
    else:
      return False

class RegenStatusEffect(StatusEffect):
  def __init__(self, lvl: int, duration: int):
    super().__init__(StatusEffectId.REGENERATION, lvl, duration)

  @override
  def on_turn_start(self, target: Entity) -> None:
    if self.lvl:
      target.stats.applyChange(Stat.HEALTH, self.lvl//2)

