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
from player import player
from stats import D8, D20, DiceRollDef, Stat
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
  def __init__(self, enemy_id: EnemyId, cell_type: CellType, display_name: str, exp_drop: int, hp:  int, ac: int, damage: DiceRollDef, wake_range: int, drop_points: int) -> None:
    super().__init__(0, 0, cell_type, display_name)
    self.enemy_id: EnemyId = enemy_id
    self.exp_drop: int = exp_drop
    self.stats.max_health = hp
    self.stats.health = self.stats.max_health
    self.stats.ac = ac
    self.stats.damage_roll = damage
    self.wake_range: int = wake_range
    self.drop_points: int = drop_points

  # default ground movement
  def move(self):
    groundChasePlayer(self)

  # standard melee attack which respects ac and strenght
  def attack(self):
    if not self._board: return

    dx = self.x-player.x
    dy = self.y-player.y

    if abs(dx)<=1 and abs(dy)<=1:  # noqa: SIM102
      if (cell := self._board[self.y+dy][self.x]) and cell.base_cell.celldef.traversable:  # noqa: SIM102
        if (cell2 := self._board[self.y][self.x+dx]) and cell2.base_cell.celldef.traversable:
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



@final
class Bat(Enemy):
  def __init__(self) -> None:
    super().__init__(EnemyId.BAT, CellType.BAT, "Bat", 1, D8.roll(), 3, DiceRollDef(), 100, 0)

  @override
  def move(self):
    if self._board is None: return

    # random movement no diagonals
    dy = random.randint(-1, 1)
    if dy==0: dx = random.randint(-1,1)
    else: dx = 0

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
class Emu(Enemy):
  def __init__(self) -> None:
    super().__init__(EnemyId.EMU, CellType.EMU, "Emu", 2, D8.roll(), 7, DiceRollDef(d4=1), 6, 0)
    self.existing_path: list[Vec2] = []

@final
class Hobgoblin(Enemy):
  def __init__(self):
    super().__init__(EnemyId.HOB_GOBLIN, CellType.HOB_GOBLIN, "Hobgoblin", 3, D8.roll(), 5, DiceRollDef(d8=1), 4, 0)

@final
class Kestrel(Enemy):
  def __init__(self):
    super().__init__(EnemyId.KESTREL, CellType.KESTREL, "Kestrel", 1, D8.roll(), 7, DiceRollDef(d4=1), 5, 0)

@final
class RattleSnake(Enemy):
  def __init__(self):
    super().__init__(EnemyId.RATTLESNAKE, CellType.RATTLESNAKE, "Rattlesnake", 9, DiceRollDef(d8=2).roll(), 3, DiceRollDef(d6=1), 7, 0)

@final
class Snake(Enemy):
  def __init__(self):
    super().__init__(EnemyId.SNAKE, CellType.SNAKE, "Snake", 2, D8.roll(), 5, DiceRollDef(d4=1), 6, 0)

class EnemyFactory:
  @staticmethod
  def createEnemy(enemy_id: EnemyId) -> Enemy:
    match enemy_id:
      case EnemyId.BAT: return Bat()
      case EnemyId.EMU: return Emu()
      case EnemyId.HOB_GOBLIN: return Hobgoblin()
      case EnemyId.KESTREL: return Kestrel()
      case EnemyId.RATTLESNAKE: return Snake()
      case EnemyId.SNAKE: return Snake()
      case _: raise NotImplementedError("Enemy type not yet implemented", enemy_id)

# list of tuple(cost, probability, id)
# expects to be sorted by cost
ENEMY_REGISTRY: tuple[tuple[int, float, EnemyId], ...] = (
  (3, 0.20, EnemyId.SNAKE),
  (3, 0.20, EnemyId.RATTLESNAKE),
  (3, 0.33, EnemyId.HOB_GOBLIN),
  (2, 0.33, EnemyId.EMU),
  (2, 0.33, EnemyId.KESTREL),
  (1, 0.5, EnemyId.BAT),
)

