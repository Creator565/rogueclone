from __future__ import annotations

import random
from abc import ABC
from enum import Enum, auto
from math import inf
from typing import cast, final

from typing_extensions import override

import msg
from a_star import a_star, manhattan
from cells import Cell, CellType
from entity import Entity
from gdefs import Vec2
from item_registry import LOOT_REGISTRY, ItemFactory
from items import MeleeWeapon, ThrowingWeapon
from player import player
from stats import D8, D20, DiceRollDef, Stat
from status_effects import StatusEffect, StatusEffectId
from win_manager import BOARD_HEIGHT, BOARD_WIDTH


def groundChasePlayer(self: Enemy):
  if self._board is None: return  # pyright: ignore[reportPrivateUsage]

  def _ground_movement_cost(p: Vec2):
    # the type checker doesn't see the null check above
    if not (0 <= p.y < BOARD_HEIGHT and 0 <= p.x < BOARD_WIDTH): return inf # prevent out of board
    if (cell := self._board[p.y][p.x]) is not None and cell.traversable:  # pyright: ignore[reportPrivateUsage, reportOptionalSubscript, reportUnknownVariableType, reportUnknownMemberType]
      return 1
    else:
      return inf

  path = a_star(self.pos, player.pos, _ground_movement_cost)
  if path and player.pos != path[1]:
    cast(Cell, self._board[self.y][self.x]).entity_cell = None  # pyright: ignore[reportPrivateUsage]
    self.pos = path[1]
    cast(Cell, self._board[self.y][self.x]).entity_cell = self  # pyright: ignore[reportPrivateUsage]

class EnemyId(Enum):
  AQUATOR=auto()
  BAT=auto()
  CENTAUR=auto()
  DRAGON=auto()
  EMU=auto()
  VENUS_FLYTRAP=auto()
  GRIFFIN=auto()
  HOB_GOBLIN=auto()
  ICE_MONSTER=auto()
  JABBERWOCK=auto()
  KESTREL=auto()
  LEPRECHAUN=auto()
  MEDUSA=auto()
  NYMPH=auto()
  ORC=auto()
  PHANTOM=auto()
  QUAGGA=auto()
  RATTLESNAKE=auto()
  SNAKE=auto()
  TROLL=auto()
  BLACK_UNICORN=auto()
  VAMPIRE=auto()
  WRAITH=auto()
  XEROC=auto()
  YETI=auto()
  ZOMBIE=auto()

# enemy class with sensible defaults
class Enemy(Entity, ABC):
  def __init__(self, enemy_id: EnemyId, cell_type: CellType, display_name: str, exp_drop: int, hp:  int, ac: int, strenght: int, damage: DiceRollDef, wake_range: int, drop_points: int) -> None:
    super().__init__(0, 0, cell_type, display_name)
    self.enemy_id: EnemyId = enemy_id
    self.exp_drop: int = exp_drop
    self.stats.max_health = hp
    self.stats.health = self.stats.max_health
    self.stats.ac = ac
    self.stats.strenght = strenght
    self.stats.damage_roll = damage
    self.wake_range: int = wake_range
    self.drop_points: int = drop_points

  # default ground movement
  def move(self):
    # skip moving if frozen or sleeping
    for effect in self.effects:
      if isinstance(effect.effect, StatusEffect) and effect.effect.status_id in (StatusEffectId.FREEZE, StatusEffectId.SLEEP):
        return False

    groundChasePlayer(self)

  # standard melee attack which respects ac and strenght
  def attack(self):
    if not self._board: return

    dx = self.x-player.x
    dy = self.y-player.y
    if not (0 <= self.x+dx < BOARD_WIDTH and 0 <= self.y+dy < BOARD_HEIGHT): return # this should be impossible

    if abs(dx)<=1 and abs(dy)<=1:  # noqa: SIM102
      if dy==0 or dx==0 or ((cell := self._board[self.y+dy][self.x]) and cell.base_cell.celldef.traversable):  # noqa: SIM102
        if dy==0 or dx==0 or ((cell2 := self._board[self.y][self.x+dx]) and cell2.base_cell.celldef.traversable):
          attack = D20.roll()
          if attack == 20:
            damage = self.stats.damage_roll.roll()+self.stats.damage_roll.roll()
            damage += self.stats.damage_bonus
            msg.queueMessage(f"The {self.display_name} critically hit you for {damage} hp")
          elif attack+self.stats.strenght >= player.stats.ac:
            damage = self.stats.damage_roll.roll()
            damage += self.stats.damage_bonus
            msg.queueMessage(f"The {self.display_name} hit you for {damage} hp")
          else:
            damage = 0
            msg.queueMessage(f"The {self.display_name} missed you")

          player.applyStatChange(Stat.HEALTH, -damage)

  @override
  def on_turn_start(self):
    super().on_turn_start()

    # attack before moving so the player can actually run away
    self.attack()

  @override
  def on_turn_end(self):
    if not self._board: return
    super().on_turn_end()
    # move after attacking so the player can actually run away
    if manhattan(self.pos, player.pos) <= self.wake_range:
      self.move()

  @override
  def die(self):
    self.dead: bool = True
    if self._board is not None:
      cast(Cell, self._board[self.y][self.x]).entity_cell = None
      while self.drop_points > 0:
        for loot_poss in LOOT_REGISTRY:
          if self.drop_points < LOOT_REGISTRY[-1][0]: return # return in no more loot can be generated
          if loot_poss[0] > self.drop_points: continue

          if random.uniform(0,1) > loot_poss[1]: continue

          # create and add enemy to list
          loot = ItemFactory.createItem(loot_poss[2])
          self.drop_points-=loot_poss[0]

          if isinstance(loot, (MeleeWeapon, ThrowingWeapon)):
            upgrades = random.randint(self.drop_points//12, self.drop_points//4) # later levels get exponentially upgraded loot
            loot.bonus_damage+=upgrades
            self.drop_points-=upgrades


          cast(Cell, self._board[self.y][self.x]).loot_cell.append(loot)


@final
class Bat(Enemy):
  def __init__(self) -> None:
    super().__init__(EnemyId.BAT, CellType.BAT, "Bat", 1, D8.roll(), 3, 1, DiceRollDef(), 100, 0)

  @override
  def move(self):
    if self._board is None: return

    # random movement no diagonals with 25% chance of every direction
    dy,dx = random.choice(((-1,0),(1,0),(0,-1),(0,1)))

    if player.x == self.x+dx and player.y == self.y+dy:
      player.applyStatChange(Stat.HEALTH, -random.randint(1,2))
    else:
      if not (0 < self.x+dx < BOARD_WIDTH and 0 < self.y+dy < BOARD_HEIGHT): return
      if self._board[self.y+dy][self.x+dx] is None: return
      if not cast(Cell, self._board[self.y+dy][self.x+dx]).traversable: return

      cast(Cell, self._board[self.y][self.x]).entity_cell = None
      self.x+=dx
      self.y+=dy
      cast(Cell, self._board[self.y][self.x]).entity_cell = self


  @override
  def attack(self): ...

@final
class Centaur(Enemy):
  def __init__(self) -> None:
    super().__init__(EnemyId.CENTAUR, CellType.CENTAUR, "Centaur", 17, DiceRollDef(d8=6).roll(), 4, 4, DiceRollDef(d4=3), 8, 10)

@final
class Emu(Enemy):
  def __init__(self) -> None:
    super().__init__(EnemyId.EMU, CellType.EMU, "Emu", 2, D8.roll(), 7, 2, DiceRollDef(d4=3), 6, 0)

@final
class Griffin(Enemy):
  def __init__(self) -> None:
    super().__init__(EnemyId.GRIFFIN, CellType.GRIFFIN, "Griffin", 2000, DiceRollDef(d8=13).roll(), 2, 8, DiceRollDef(d4=7), 12, 55)

@final
class Hobgoblin(Enemy):
  def __init__(self):
    super().__init__(EnemyId.HOB_GOBLIN, CellType.HOB_GOBLIN, "Hobgoblin", 3, DiceRollDef(d8=2).roll(), 5, 9, DiceRollDef(d8=1), 4, 0)

@final
class Jabberwock(Enemy):
  def __init__(self):
    super().__init__(EnemyId.JABBERWOCK, CellType.JABBERWOCK, "Jabberwock", 3000, DiceRollDef(d8=15).roll(), 6, 6, DiceRollDef(d4=2, d12=2), 15, 70)

@final
class Kestrel(Enemy):
  def __init__(self):
    super().__init__(EnemyId.KESTREL, CellType.KESTREL, "Kestrel", 1, D8.roll(), 7, 3, DiceRollDef(d4=1,d6=1), 5, 0)

@final
class Phantom(Enemy):
  def __init__(self):
    super().__init__(EnemyId.PHANTOM, CellType.PHANTOM, "Phantom", 120, DiceRollDef(d8=8).roll(), 3, 4, DiceRollDef(d4=4), 16, 0)

@final
class Quagga(Enemy):
  def __init__(self):
    super().__init__(EnemyId.QUAGGA, CellType.QUAGGA, "Quagga", 15, DiceRollDef(d8=3).roll(), 3, 4, DiceRollDef(d4=2), 6, 0)

@final
class RattleSnake(Enemy):
  def __init__(self):
    super().__init__(EnemyId.RATTLESNAKE, CellType.RATTLESNAKE, "Rattlesnake", 9, DiceRollDef(d8=2).roll(), 3, 3, DiceRollDef(d6=1), 7, 0)

@final
class Snake(Enemy):
  def __init__(self):
    super().__init__(EnemyId.SNAKE, CellType.SNAKE, "Snake", 2, D8.roll(), 5, 2, DiceRollDef(d8=1,d4=1), 6, 0)

@final
class Troll(Enemy):
  def __init__(self):
    super().__init__(EnemyId.TROLL, CellType.TROLL, "Troll", 120, DiceRollDef(d8=7).roll(), 3, 2, DiceRollDef(d12=2), 3, 35)

@final
class BlackUnicorn(Enemy):
  def __init__(self):
    super().__init__(EnemyId.BLACK_UNICORN, CellType.BLACK_UNICORN, "Black unicorn", 190, DiceRollDef(d8=7).roll(), -2, 9, DiceRollDef(d8=4), 9, 0)

@final
class Yeti(Enemy):
  def __init__(self):
    super().__init__(EnemyId.YETI, CellType.YETI, "Yeti", 50, DiceRollDef(d8=5).roll(), 6, 5, DiceRollDef(d6=2), 6, 15)

@final
class Zombie(Enemy):
  def __init__(self):
    super().__init__(EnemyId.ZOMBIE, CellType.ZOMBIE, "Zombie", 6, DiceRollDef(d8=4).roll(), 8, 4, DiceRollDef(d8=1), 3, 0)

class EnemyFactory:
  @staticmethod
  def createEnemy(enemy_id: EnemyId) -> Enemy:
    match enemy_id:
      case EnemyId.BAT: return Bat()
      case EnemyId.CENTAUR: return Centaur()
      case EnemyId.EMU: return Emu()
      case EnemyId.GRIFFIN: return Griffin()
      case EnemyId.HOB_GOBLIN: return Hobgoblin()
      case EnemyId.JABBERWOCK: return Jabberwock()
      case EnemyId.KESTREL: return Kestrel()
      case EnemyId.PHANTOM: return Phantom()
      case EnemyId.QUAGGA: return Quagga()
      case EnemyId.RATTLESNAKE: return Snake()
      case EnemyId.SNAKE: return Snake()
      case EnemyId.TROLL: return Troll()
      case EnemyId.BLACK_UNICORN: return BlackUnicorn()
      case EnemyId.YETI: return Yeti()
      case EnemyId.ZOMBIE: return Zombie()
      case _: raise NotImplementedError("Enemy type not yet implemented", enemy_id)

# list of tuple(cost, probability, id)
# expects to be sorted by cost
ENEMY_REGISTRY: tuple[tuple[int, float, EnemyId], ...] = (
  (55, 0.10, EnemyId.JABBERWOCK),
  (50, 0.10, EnemyId.GRIFFIN),
  (35, 0.05, EnemyId.BLACK_UNICORN),
  (35, 0.15, EnemyId.TROLL),
  (28, 0.18, EnemyId.YETI),
  (24, 0.07, EnemyId.PHANTOM),
  (15, 0.20, EnemyId.CENTAUR),
  (10, 0.25, EnemyId.QUAGGA),
  (7, 0.33, EnemyId.ZOMBIE),
  (4, 0.10, EnemyId.RATTLESNAKE),
  (3, 0.20, EnemyId.SNAKE),
  (3, 0.33, EnemyId.HOB_GOBLIN),
  (2, 0.33, EnemyId.EMU),
  (2, 0.33, EnemyId.KESTREL),
  (1, 0.5, EnemyId.BAT),
)

