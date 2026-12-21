from __future__ import annotations

import random
from abc import ABC
from copy import deepcopy
from typing import TYPE_CHECKING, Literal, cast, final, overload

from typing_extensions import override

from inventory_slots import InventorySlot
import msg
from stats import DiceRollDef, Stat
from win_manager import BOARD_HEIGHT, BOARD_WIDTH

if TYPE_CHECKING:
  from entity import Entity


class Effect(ABC):
  def __init__(self, lvl: int, duration: int | Literal["infinite", "instant"], visible: bool = False, name: str | None = None):
    self.duration: int | Literal["infinite", "instant"] = duration
    self.lvl: int = lvl
    self.visible: bool = visible
    self.name: str | None = name

  def on_effect_start(self, target: Entity) -> None: ...
  def on_turn_start(self, target: Entity) -> None: ...
  def on_turn_end(self, target: Entity) -> None: ...
  def on_effect_end(self, target: Entity) -> None: ...

  def deep_copy(self) -> Effect:
    return deepcopy(self)

  @override
  def __eq__(self, value: object, /) -> bool:
    if isinstance(value, self.__class__):
      return self.lvl==value.lvl and self.duration==value.duration and self.visible==value.visible and self.name==value.name
    return False
  @override
  def __ne__(self, value: object, /) -> bool:
    return not self==value

  @override
  def __hash__(self) -> int:
    return hash((
      hash(self.duration),
      hash(self.lvl),
      hash(self.visible),
      hash(self.name)
    ))

@final
class EffectInstance:
  def __init__(self, effect: Effect) -> None:
    self.effect = effect
    self.turns_passed = 0

    self.on_effect_start = self.effect.on_effect_start
    self.on_effect_end = self.effect.on_effect_end
    self.on_turn_start = self.effect.on_turn_start

  @property
  def turns_left(self) -> int | Literal["infinite"]:
    if self.effect.duration == "infinite": return "infinite"

    # instant effects never become effect istances
    return cast(int, self.effect.duration) - self.turns_passed

  @property
  def lvl(self): return self.effect.lvl
  @property
  def visible(self): return self.effect.visible
  @property
  def name(self): return self.effect.name

  def on_turn_end(self, target: Entity):
    self.effect.on_turn_end(target)
    self.turns_passed += 1

  @override
  def __eq__(self, value: object, /) -> bool:
    if isinstance(value, EffectInstance):
      return self.effect==value.effect and self.turns_passed == value.turns_passed
    else:
      return False

  @override
  def __ne__(self, value: object, /) -> bool:
    return not self==value


class StatChange(Effect):
  @overload
  def __init__(self, stat: Literal[Stat.DAMAGE_ROLL], change: DiceRollDef) -> None: ...
  @overload
  def __init__(self, stat: Stat, change: int) -> None: ...

  def __init__(self, stat: Stat, change: int | DiceRollDef):
    self.stat: Stat = stat
    if isinstance(change, DiceRollDef) and not stat == Stat.DAMAGE_ROLL: raise RuntimeError("Tried creating StatChange with DiceRollDef for invalid stat")
    self.change: int | DiceRollDef = change
    super().__init__(0, "infinite", False)

  @override
  def on_effect_start(self, target: Entity):
    target.applyStatChange(self.stat, self.change)  # pyright: ignore[reportArgumentType]
  @override
  def on_effect_end(self, target: Entity):
    target.applyStatChange(self.stat, -self.change)  # pyright: ignore[reportOperatorIssue, reportUnknownArgumentType, reportArgumentType]

  @override
  def __eq__(self, value: object, /) -> bool:
    if isinstance(value, StatChange):
      return self.stat==value.stat and self.change==value.change
    else:
      return False
  @override
  def __ne__(self, value: object, /) -> bool:
    return not self==value

  @override
  def __hash__(self) -> int:
    return hash((
      hash(self.stat),
      hash(self.change),
      super().__hash__()
    ))

class HealEffect(Effect):
  def __init__(self, lvl: int):
    super().__init__(lvl, "instant")

  @override
  def on_effect_start(self, target: Entity) -> None:
    target.applyStatChange(Stat.HEALTH, self.lvl)

class DamageEffect(Effect):
  def __init__(self, damage_roll: DiceRollDef, damage_flat: int = 0):
    super().__init__(1, "instant")
    self.damage_roll: DiceRollDef = damage_roll
    self.damage_flat: int = damage_flat

  @override
  def on_effect_start(self, target: Entity) -> None:
    if self.lvl:
      target.applyStatChange(Stat.HEALTH, -self.damage_roll.roll()-self.damage_flat)

class HealPotionEffect(Effect):
  def __init__(self, lvl: int):
    super().__init__(lvl, "instant")

  @override
  def on_effect_start(self, target: Entity) -> None:
    if target.stats.health==target.stats.max_health:
      target.applyStatChange(Stat.MAX_HEALTH, self.lvl)
    else:
      target.applyStatChange(Stat.HEALTH, target.stats.level*self.lvl+5)

class TeleportEffect(Effect):
  def __init__(self):
    super().__init__(1, "instant")

  @override
  def on_effect_start(self, target: Entity) -> None:
    from player import Player  # avoid circular imports
    if target._board is not None:
      while True:
        x = random.randrange(BOARD_WIDTH)
        y = random.randrange(BOARD_HEIGHT)

        if (cell := target._board[y][x]) is not None and cell.traversable and cell.entity_cell is None:
          target._board[target.y][target.x].entity_cell = None  # pyright: ignore[reportOptionalMemberAccess]

          target.y = y
          target.x = x
          cell.entity_cell = target

          if isinstance(target, Player):
            target._board.floodDiscover(target.pos)

          import game
          game.refresh()
          return

class EnchantWeaponEffect(Effect):
  def __init__(self, lvl: int):
    super().__init__(lvl, "instant")

  @override
  def on_effect_start(self, target: Entity) -> None:
    from player import Player, player  # avoid circular imports

    if isinstance(target, Player) and (weapon := player.inventory.getItem(InventorySlot.WEAPON)) is not None:
      from items import MeleeWeapon
      if isinstance(weapon, MeleeWeapon):
        weapon.bonus_damage+=1

class SummonMonsterEffect(Effect):
  def __init__(self, lvl: int):
    super().__init__(lvl, "instant")

  @override
  def on_effect_start(self, target: Entity) -> None:
    if target._board is not None:
      while True:
        x = random.randint(target.x-5, target.x+5)
        y = random.randint(target.y-5, target.y+5)

        if not (0 <= x < BOARD_WIDTH and 0 <= y < BOARD_HEIGHT): continue

        if (cell := target._board[y][x]) is not None and cell.traversable and cell.entity_cell is None:
          from enemies import ENEMY_REGISTRY, EnemyFactory
          for enemy_poss in ENEMY_REGISTRY:
            if enemy_poss[0] > self.lvl: continue

            if random.uniform(0,1) > enemy_poss[1]: continue

            # create and add enemy to list
            enemy = EnemyFactory.createEnemy(enemy_poss[2])

            enemy.setBoard(target._board, y, x)
            cell.entity_cell = enemy
            target._board.enemies.append(enemy)

            import game
            game.refresh()

            return

class NothingEffect(Effect):
  def __init__(self):
    super().__init__(1, "instant")

  @override
  def on_effect_start(self, target: Entity) -> None:
    msg.queueMessage(f"{target.display_name} did nothing")
    msg.displayMessages()

class DiscoverMapEffect(Effect):
  def __init__(self):
    super().__init__(1, "instant")

  @override
  def on_effect_start(self, target: Entity) -> None:
    import game
    for x in range(BOARD_WIDTH):
      for y in range(BOARD_HEIGHT):
        if (cell := game.levels[game.current_level][y,x]) is not None:
          cell.discovered=True
    game.refresh()

