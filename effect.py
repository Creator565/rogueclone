from __future__ import annotations

from abc import ABC
from typing import Literal

from typing_extensions import override

# this does not cause an import cycle as the other import is under TYPE_CHECKING
from entity import Entity, Stat


class Effect(ABC):
  def __init__(self, lvl: int | None, duration: int | Literal["infinite", "instant"], visible: bool = False, name: str | None = None):
    self.duration: int | Literal["infinite", "instant"] = duration
    self.lvl: int | None = lvl
    self.visible: bool = visible
    self.name: str | None = name

  def on_effect_start(self, target: Entity) -> None: pass
  def on_turn_start(self, target: Entity) -> None: pass
  def on_turn_end(self, target: Entity) -> None: pass
  def on_effect_end(self, target: Entity) -> None: pass

  @override
  def __eq__(self, value: object, /) -> bool:
    if isinstance(value, self.__class__):
      return self.lvl==value.lvl and self.duration==value.duration
    return False
  @override
  def __ne__(self, value: object, /) -> bool:
    return not self==value

class StatChange(Effect):
  def __init__(self, stat: Stat, change: int):
    self.stat: Stat = stat
    self.change: int = change
    super().__init__(None, "infinite", False)

  @override
  def on_effect_start(self, target: Entity):
    target.applyStatChange(self.stat, self.change)
  @override
  def on_effect_end(self, target: Entity):
    target.applyStatChange(self.stat, -self.change)

  @override
  def __eq__(self, value: object, /) -> bool:
    if isinstance(value, StatChange):
      return self.stat==value.stat and self.change==value.change
    else:
      return False
  @override
  def __ne__(self, value: object, /) -> bool:
    return not self==value

class HealEffect(Effect):
  def __init__(self, lvl: int):
    super().__init__(lvl, "instant")

  @override
  def on_effect_start(self, target: Entity) -> None:
    if self.lvl:
      target.applyStatChange(Stat.HEALTH, self.lvl)

class DamageEffect(Effect):
  def __init__(self, lvl: int):
    super().__init__(lvl, "instant")

  @override
  def on_effect_start(self, target: Entity) -> None:
    if self.lvl:
      target.applyStatChange(Stat.HEALTH, -self.lvl)

