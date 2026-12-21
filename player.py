import random
import sys
from typing import Literal, cast, final

from typing_extensions import override

import msg
from cells import Cell, CellType
from effect import Effect, EffectInstance
from entity import Entity
from inventory import Inventory
from inventory_slots import InventorySlot
from stats import D20, DiceRollDef, Stat, Stats
from status_effects import FreezeStatusEffect, StatusEffect, StatusEffectId
from win_manager import game_window

LEVELUP_THRESHOLDS: list[int] = [
  0,
  10,
  20,
  40,
  80,
  160,
  320,
  640,
  1_300,
  2_600,
  5_200,
  13_000,
  26_000,
  50_000,
  100_000,
  200_000,
  400_000,
  800_000,
  2_000_000,
  4_000_000,
  8_000_000,
  100_000_000_000_000 # big
]

@final
class Player(Entity):
  def __init__(self):
    super().__init__(0, 0, CellType.PLAYER)

    self.stats = Stats(DiceRollDef(d4=1), 1, 15, 15, 3, 5, 0)
    self.xp: int = 0
    self.inventory = Inventory()

  def move(self, dx: Literal[0,1,-1], dy: Literal[0,1,-1]) -> bool:
    """Moves the player up to 1 cell in any direction, return True if movement succeded"""
    import inventory_menu  # here to avoid circular imports
    if self._board is None:
      raise RuntimeError("Tried moving player before assigning board")

    # skip moving if frozen or sleeping
    for effect in self.effects:
      if isinstance(effect.effect, StatusEffect) and effect.effect.status_id in (StatusEffectId.FREEZE, StatusEffectId.SLEEP):
        return False

    ny=self.y+dy
    nx=self.x+dx
    if (ny < 0 or ny > self._board.height-1) or (nx < 0 or nx > self._board.width-1):
      return False

    if (c := self._board[ny][nx]) is not None:
      if (enemy := c.entity_cell) is not None:
        attack = D20.roll()
        if attack == 20:
          damage = self.stats.damage_roll.roll()+self.stats.damage_roll.roll()
          damage += self.stats.damage_bonus
          msg.queueMessage(f"You critically hit the {enemy.display_name} for {damage} hp")
        elif attack+self.stats.strenght >= player.stats.ac:
          damage = self.stats.damage_roll.roll()
          damage += self.stats.damage_bonus
          msg.queueMessage(f"You hit the {enemy.display_name} for {damage} hp")
        else:
          damage = 0
          msg.queueMessage(f"You missed the {enemy.display_name}")

        enemy.applyStatChange(Stat.HEALTH, -damage)

      if not c.traversable: return False

      # move player entity on board
      cast(Cell,self._board[self.y][self.x]).entity_cell=None
      cast(Cell,self._board[ny][nx]).entity_cell=self

      self.y=ny
      self.x=nx

      self._board.floodDiscover(self.pos)

      if random.uniform(0,1) < 0.066: # heal ~ once every 15 moves only on not attack turns
        self.applyStatChange(Stat.HEALTH, 1)

      loot = c.loot_cell
      if loot != []:
        for loot_item in loot:
          self.inventory.addItem(InventorySlot.GENERAL, loot_item)
          msg.queueMessage(f"You picked up a {loot_item.display_name}")
        c.loot_cell = []
        inventory_menu.refresh()
        msg.displayMessages()

      return True
    return False

  def gainXp(self, amount: int):
    import stat_menu  # here to avoid circular imports
    self.xp += amount
    while self.xp >= LEVELUP_THRESHOLDS[self.stats.level]:
      self.xp -= LEVELUP_THRESHOLDS[self.stats.level]
      self.stats.level += 1
      self.stats.applyChange(Stat.MAX_HEALTH, 5)
      # the higher the level the slower your ac and strenght grow
      if self.stats.level <= 5 or (self.stats.level <= 10 and self.stats.level%2==0) or self.stats.level%3==0:
        self.stats.applyChange(Stat.AC, 1)
        self.stats.applyChange(Stat.STRENGHT, 1)
      self.stats.applyChange(Stat.DAMAGE_BONUS, 1)

      msg.queueMessage(f"Leveled up to lvl. {self.stats.level}")
      stat_menu.refresh()

    msg.displayMessages()

  @override
  def die(self):
    assert(game_window.inner_window is not None)
    import stat_menu  # import here to avoid circular import

    stat_menu.refresh() # so that the stat menu actually display Health: 0/max
    game_window.centerMessage(("You died", f"Score: {0}", f"High score: {0}"))

    sys.exit(0)

  @override
  def addEffect(self, effect: Effect) -> EffectInstance | None:
    import stat_menu  # import here to avoid circular import
    e = super().addEffect(effect)
    stat_menu.refresh()
    return e

  @override
  def removeEffect(self, effect_or_index: EffectInstance | int) -> None:
    import stat_menu  # import here to avoid circular import
    super().removeEffect(effect_or_index)
    stat_menu.refresh()

  @override
  def on_turn_end(self):
    import stat_menu  # import here to avoid circular import
    super().on_turn_end()
    stat_menu.refresh()

player = Player()
