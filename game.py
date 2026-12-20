import curses
import random

import msg
from board import Board
from gdefs import Vec2
from player import player
from state_switching import State
from win_manager import BOARD_HEIGHT, BOARD_WIDTH, game_window

LEVEL_COUNT = 5

levels: list[Board] = []
current_level: int = 0

def init():
  if not game_window.initialized:
    raise RuntimeError("Tried initializing game before win_manager")
  assert(game_window.inner_window is not None)

  text="Generating levels"

  padx = (game_window.inner_width-(len(text)+5))//2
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

def refresh():
  if game_window.inner_window is None:
    raise RuntimeError("Tried refreshing game before initialization")
  game_window.inner_window.erase()

  _ = levels[current_level].noutrefresh()

  game_window.refresh()

def run() -> State:
  global current_level
  if game_window.inner_window is None:
    raise RuntimeError("Tried running game menu before initialization")

  while True:
    refresh()
    c = game_window.inner_window.get_wch()

    if c==curses.KEY_UP or c=="w":
      _=player.move(0,-1)

    elif c==curses.KEY_DOWN or c=="s":
      _=player.move(0,1)

    elif c==curses.KEY_LEFT or c=="a":
      _=player.move(-1,0)

    elif c==curses.KEY_RIGHT or c=="d":
      _=player.move(1,0)

    elif c in ("\n", "\r", curses.KEY_ENTER):
      if player.pos==levels[current_level].exit_pos:
        if current_level < LEVEL_COUNT-1:
          current_level+=1
          player.setBoard(levels[current_level])
        else:
          # TODO: kill player for being greedy
          msg.queueMessage("You are a greedy")
          msg.displayMessages()

      elif player.pos==levels[current_level].entrace_pos:
        if current_level > 0:
          current_level-=1
          player.setBoard(levels[current_level])
        else:
          # TODO: kill player for being a coward, unless they have the medallion
          msg.queueMessage("You are a coward")
          msg.displayMessages()

    elif c=="q":
      if msg.askInput("Do you want to quit(y/N)?").lower().strip() in ("y", "yes"):
        refresh() # askInput erases inner window
        if msg.askInput("Are you sure(y/N)?").lower().strip() in ("y", "yes"):
          return State.EXIT

    elif c=="\t":
      return State.INVENTORY

