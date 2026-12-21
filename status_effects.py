from abc import ABC
from enum import Enum, auto
from typing import cast

from typing_extensions import override

from effect import Effect
from entity import Entity
from stats import Stat


class StatusEffectId(Enum):
  REGENERATION = auto()
  POISON = auto()
  FREEZE = auto()
  SLEEP = auto()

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

  @override
  def __hash__(self) -> int:
    return hash((
      hash(self.status_id),
      super().__hash__()
    ))

class RegenStatusEffect(StatusEffect):
  def __init__(self, lvl: int, duration: int):
    super().__init__(StatusEffectId.REGENERATION, lvl, duration, "Regeneration")

  @override
  def on_turn_start(self, target: Entity) -> None:
    target.applyStatChange(Stat.HEALTH, self.lvl)

class PoisonStatusEffect(StatusEffect):
  def __init__(self, lvl: int, duration: int):
    super().__init__(StatusEffectId.POISON, lvl, duration, "Poisoned")

  @override
  def on_turn_start(self, target: Entity) -> None:
    target.applyStatChange(Stat.HEALTH, -self.lvl)

class FreezeStatusEffect(StatusEffect):
  def __init__(self, duration: int):
    super().__init__(StatusEffectId.FREEZE, 1, duration, "Frozen")

class SleepStatusEffect(StatusEffect):
  def __init__(self, duration: int):
    super().__init__(StatusEffectId.SLEEP, 1, duration, "Sleeping")
