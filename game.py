import curses
import os
import random
from typing import cast

import inventory_menu
import msg
from board import Board
from cells import Cell
from effect import DamageEffect, HealEffect
from gdefs import Vec2
from inventory_slots import InventorySlot
from item_components import ComponentId
from item_registry import ITEM_BLUEPRINT_REGISTRY, ItemFactory
from items import Entity, Item, ItemId
from player import player
import stat_menu
from state_switching import State
from stats import DiceRollDef, Stat
from status_effects import RegenStatusEffect
from win_manager import BOARD_HEIGHT, BOARD_WIDTH, game_window

LEVEL_COUNT = 10

levels: list[Board] = []
current_level: int = 0

def init():
  if not game_window.initialized:
    raise RuntimeError("Tried initializing game before win_manager")
  assert(game_window.inner_window is not None)

  text="Generating levels"

  padx = (game_window.inner_width-(len(text)+LEVEL_COUNT))//2
  pady = (game_window.inner_height-1)//2

  game_window.inner_window.addstr(pady, padx, text)
  game_window.refresh()

  stairs_pos: Vec2 = Vec2(random.randrange(5,BOARD_HEIGHT-5), random.randrange(5,BOARD_WIDTH-5))
  for level in range(LEVEL_COUNT):
    board = Board(stairs_pos, (level+2)**2)
    levels.append(board)
    stairs_pos = board.exit_pos

    game_window.inner_window.addch('.')
    game_window.refresh()

  start_pos = levels[current_level].entrace_pos
  player.setBoard(levels[current_level], start_pos.y, start_pos.x)

  starting_weapon = ItemFactory.createItem(ItemId.Weapon.MACE)
  starting_armor = ItemFactory.createItem(ItemId.Armor.RING)
  player.inventory.addItem(InventorySlot.WEAPON, starting_weapon)
  player.inventory.addItem(InventorySlot.ARMOR, starting_armor)
  player.on_turn_start()

def refresh():
  if game_window.inner_window is None:
    raise RuntimeError("Tried refreshing game before initialization")
  game_window.inner_window.erase()

  _ = levels[current_level].noutrefresh()

  game_window.refresh()

def startTurn():
  for enemy in levels[current_level].enemies:
    enemy.on_turn_end()

  msg.displayMessages()
  stat_menu.refresh()

  player.on_turn_start()

def endTurn():
  player.on_turn_end()

  for enemy in levels[current_level].enemies:
    if enemy.dead:
      levels[current_level].enemies.remove(enemy)
      player.gainXp(enemy.exp_drop)
      msg.queueMessage(f"You killed the {enemy.display_name}")

  msg.displayMessages()

  for enemy in levels[current_level].enemies:
    enemy.on_turn_start()

def advanceTurn():
  endTurn()
  startTurn()

def run() -> State:
  global current_level
  if game_window.inner_window is None:
    raise RuntimeError("Tried running game menu before initialization")

  while True:
    refresh()
    c = game_window.inner_window.get_wch()

    if c==curses.KEY_UP or c=="w":
      _=player.move(0,-1)
      advanceTurn()

    elif c==curses.KEY_DOWN or c=="s":
      _=player.move(0,1)
      advanceTurn()

    elif c==curses.KEY_LEFT or c=="a":
      _=player.move(-1,0)
      advanceTurn()

    elif c==curses.KEY_RIGHT or c=="d":
      _=player.move(1,0)
      advanceTurn()

    elif c=='.':
      if random.uniform(0,1) < 0.066*2: # heal ~ once every 7.5 waits
        player.applyStatChange(Stat.HEALTH, 1)
      advanceTurn()

    elif c in ("\n", "\r", curses.KEY_ENTER):
      if player.pos==levels[current_level].exit_pos:
        if current_level < LEVEL_COUNT-1:
          current_level+=1
          player.setBoard(levels[current_level])
          advanceTurn()
        else:
          game_window.centerMessage("Your greed sickens me")
          player.die()

      elif player.pos==levels[current_level].entrace_pos:
        if current_level > 0:
          current_level-=1
          player.setBoard(levels[current_level])
          advanceTurn()
        else:
          game_window.centerMessage("Your cowardice will not be tolerated")
          player.die()

    elif c=="q":
      if msg.askInput("Do you want to quit(y/N)?").lower().strip() in ("y", "yes"):
        refresh() # askInput erases inner window
        if msg.askInput("Are you sure(y/N)?").lower().strip() in ("y", "yes"):
          return State.EXIT

    elif c=="\t":
      return State.INVENTORY

    # debug keybinds
    if os.environ.get("WIZARD", None):
      if c=="K":
        player.die()
      elif c=="R":
        _=player.addEffect(RegenStatusEffect(5,5))
      elif c=="H":
        _=player.addEffect(HealEffect(10000))
      elif c=="D":
        _=player.addEffect(DamageEffect(DiceRollDef(d4=1)))
      elif c=="X":
        player.gainXp(100)
      elif c=="M":
        player.gainXp(8_000_000)
      elif c=="P":
        player.inventory.addItem(InventorySlot.GENERAL, ItemFactory.createItem(ItemId.Potion.GREATER_REGENERATION))
        inventory_menu.refresh()
      elif c=="F":
        player.inventory.addItem(InventorySlot.GENERAL, ItemFactory.createItem(ItemId.Scroll.FREEZE))
        inventory_menu.refresh()
      elif c=="T":
        player.inventory.addItem(InventorySlot.GENERAL, ItemFactory.createItem(ItemId.Scroll.TELEPORT))
        inventory_menu.refresh()
      elif c=="E":
        player.inventory.addItem(InventorySlot.GENERAL, ItemFactory.createItem(ItemId.Scroll.ENCHANT_WEAPON))
        inventory_menu.refresh()
      elif c=="O":
        player.inventory.addItem(InventorySlot.GENERAL, ItemFactory.createItem(ItemId.Scroll.SUMMON))
        inventory_menu.refresh()
      elif c=="I":
        player.inventory.addItem(InventorySlot.GENERAL, ItemFactory.createItem(ItemId.Wand.TELEPORT))
        inventory_menu.refresh()
      elif c=="S":
        player.inventory.addItem(InventorySlot.GENERAL, ItemFactory.createItem(ItemId.Scroll.DISCOVER_MAP))
        inventory_menu.refresh()
      elif c=="A":
        for reg_entry in ITEM_BLUEPRINT_REGISTRY:
          player.inventory.addItem(InventorySlot.GENERAL, ItemFactory.createItem(reg_entry))
        inventory_menu.refresh()

def throw(item: Item) -> bool:
  """Handles an item being throw, returns True if it was thrown and False if not"""
  refresh()
  userin = msg.askInput("Which direction(udlr)?", True)

  if userin in ("w", curses.KEY_UP):
    dx=0
    dy=-1
  elif userin in ("s", curses.KEY_DOWN):
    dx=0
    dy=1
  elif userin in ("a", curses.KEY_LEFT):
    dx=-1
    dy=0
  elif userin in ("d", curses.KEY_RIGHT):
    dx=1
    dy=0
  else: return False

  throwable = item.getComponent(ComponentId.THROWABLE)
  if throwable is None: return False

  chosen_cell: Cell | None = None
  for i in range(1,throwable.max_throw_range+1):
    cell = levels[current_level][player.y+dy*i][player.x+dx*i]
    if cell is None:
      if i == 1: return False
      chosen_cell = levels[current_level][player.y+dy*(i-1)][player.x+dx*(i-1)]
      break
    if not cell.base_cell.celldef.traversable:
      if i == 1: return False
      chosen_cell = levels[current_level][player.y+dy*(i-1)][player.x+dx*(i-1)]
      break
    if cell.entity_cell is not None:
      if i == 1: return False
      chosen_cell = cell
      break
  else:
    chosen_cell = levels[current_level][player.y+dy*throwable.max_throw_range][player.x+dx*throwable.max_throw_range]

  chosen_cell = cast(Cell, chosen_cell)

  item.throw(chosen_cell)

  refresh()
  return True

def cast_item(item: Item) -> bool:
  """Handles an item being cast, returns True if it was cast and False if not"""
  refresh()
  userin = msg.askInput("Which direction(udlr)?", True)

  if userin in ("w", curses.KEY_UP):
    dx=0
    dy=-1
  elif userin in ("s", curses.KEY_DOWN):
    dx=0
    dy=1
  elif userin in ("a", curses.KEY_LEFT):
    dx=-1
    dy=0
  elif userin in ("d", curses.KEY_RIGHT):
    dx=1
    dy=0
  else: return False

  castable = item.getComponent(ComponentId.CASTABLE)
  if castable is None: return False

  target: Entity | None = None
  i = 1
  while True:
    cell = levels[current_level][player.y+dy*i][player.x+dx*i]
    if cell is None:
      msg.queueMessage("No target in direction")
      return False
    if not cell.base_cell.celldef.traversable:
      msg.queueMessage("No target in direction")
      return False
    if cell.entity_cell is not None:
      target = cell.entity_cell
      break
    i+=1

  item.cast_item(target)

  refresh()
  return True

