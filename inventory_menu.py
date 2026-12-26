import curses

import game
import msg
from inventory_slots import InventorySlot
from item_components import ComponentId
from items import Item
from player import player
from state_switching import State
from win_manager import inventory_window

_selected: int = 0
_scroll: int = 0

RESERVED_ROWS: list[tuple[InventorySlot, str]] = [
  (InventorySlot.WEAPON,"w"),
  (InventorySlot.ARMOR, "a")
]

def itemDisplayStr(amount: int, item: Item, marker: str = "") -> str:
  display_text = ""

  if marker: display_text += f"({marker}) "
  if amount > 1: display_text += f"({amount}) "
  display_text += item.display_name + " "
  if item.max_durability is not None and item.max_durability > 1: display_text += f"{item.durability}/{item.max_durability} "

  return display_text


def refresh():
  if not inventory_window.initialized:
    raise RuntimeError("Tried running refresh before initializing inventory_window")
  assert(inventory_window.inner_window is not None and inventory_window.outer_window is not None)

  inventory_window.border()

  pad = inventory_window.inner_window
  pad.erase() # erase instead of clear to reduce flashing

  # inventory_window.inner_* contains the on screen size, not the real pad size
  if pad.getmaxyx()[0] < player.inventory.unique_items:
    pad.resize(player.inventory.unique_items, inventory_window.inner_width)

  for (row, (slot, marker)) in enumerate(RESERVED_ROWS):
    attr = curses.A_REVERSE if _selected==row else 0
    if (item := player.inventory.getItem(slot)) is not None:
      pad.addnstr(row, 0, itemDisplayStr(1, item, marker), inventory_window.inner_width, attr)
    else:
      pad.addnstr(row, 0, f"({marker}) ", inventory_window.inner_width, attr)

  for (row, (item, amount)) in enumerate(player.inventory):
    if row+len(RESERVED_ROWS) >= inventory_window.inner_height: break # reached bottom bound
    display_text = itemDisplayStr(amount, item)

    attr = curses.A_REVERSE if _selected-len(RESERVED_ROWS)==row else 0
    pad.addnstr(row+len(RESERVED_ROWS),0,display_text, inventory_window.inner_width, attr)

  inner_rect=inventory_window.inner_rect
  pad.noutrefresh(
    _scroll,0,
    inner_rect.p1.y,inner_rect.p1.x,
    inner_rect.p2.y,inner_rect.p2.x
  )

  curses.doupdate()

def run() -> State:
  if not inventory_window.initialized:
    raise RuntimeError("Tried running inventory_menu before initializing inventory_window")
  assert(inventory_window.inner_window is not None and inventory_window.outer_window is not None)

  while True:
    refresh()
    msg.displayMessages()
    c = inventory_window.inner_window.get_wch()
    if c==curses.KEY_UP:
      _move_up()
    elif c==curses.KEY_DOWN:
      _move_down()
    elif c in ("\n", "\r", curses.KEY_ENTER):
      if _selected < len(RESERVED_ROWS):
        player.inventory.unequipItem(RESERVED_ROWS[_selected][0])
      else:
        item = player.inventory.getItem(InventorySlot.GENERAL, _selected-len(RESERVED_ROWS))
        if (equippable := item.getComponent(ComponentId.EQUIPPABLE)) is not None:
          player.inventory.equipItem(equippable.inventory_slot, item)
          _move_up() # for last item equips
        elif item.getComponent(ComponentId.CONSUMABLE) is not None:
          consumed = player.inventory.consumeItem(_selected-len(RESERVED_ROWS), player)
          if consumed:
            _move_up()
        else:
          msg.queueMessage(f"{item.display_name} cannot be used in any way")
    elif c == 't':
      if _selected < len(RESERVED_ROWS):
        msg.queueMessage("Unequip item before throwing")
      else:
        item = player.inventory.getItem(InventorySlot.GENERAL, _selected-len(RESERVED_ROWS))
        if item.getComponent(ComponentId.THROWABLE) is not None:
          if game.throw(item.deep_copy()):
            player.inventory.removeItem(InventorySlot.GENERAL, item)
          else:
            msg.queueMessage(f"Failed to throw {item.display_name}")
        else:
            msg.queueMessage(f"{item.display_name} cannot be throw")
    elif c == 'c':
      if _selected < len(RESERVED_ROWS):
        msg.queueMessage("Unequip item before casting")
      else:
        item = player.inventory.getItem(InventorySlot.GENERAL, _selected-len(RESERVED_ROWS))
        if item.getComponent(ComponentId.CASTABLE) is not None:
          use_copy = item.deep_copy()
          if game.cast_item(use_copy):
            if item.durability is not None:
              player.inventory.removeItem(InventorySlot.GENERAL, item)

            if use_copy.durability is not None and use_copy.durability>0:
              player.inventory.addItem(InventorySlot.GENERAL, use_copy)
          else:
            msg.queueMessage(f"Failed to cast {item.display_name}")
        else:
            msg.queueMessage(f"{item.display_name} cannot be cast")
    elif c=='\t':
      return State.STAT
    elif c==curses.KEY_EXIT:
      return State.GAME

def _move_down():
  global _selected, _scroll

  _selected=(_selected+1)%(player.inventory.unique_items+len(RESERVED_ROWS))

  # scroll window if selecting an element outside of it
  if _selected-_scroll>inventory_window.inner_height-1:
    _scroll+=1

  # handle scroll on wraparound
  if _selected==0:
    _scroll=0

def _move_up():
  global _selected, _scroll

  _selected=(_selected-1)%(player.inventory.unique_items+len(RESERVED_ROWS))

  # scroll window if selecting an element outside of it
  if _selected-_scroll<0:
    _scroll-=1

  # handle scroll on wraparound
  if _selected==(player.inventory.unique_items+len(RESERVED_ROWS))-1:
    _scroll=max(0, _selected-inventory_window.inner_height+1)

