import random
from math import inf
from typing import cast

from a_star import a_star, manhattan
from cells import Cell, CellType
from enemies import ENEMY_REGISTRY, Enemy, EnemyFactory
from gdefs import Vec2
from item_components import ComponentId, EquippableComponent
from item_registry import LOOT_REGISTRY, ItemFactory
from items import Item, MeleeWeapon
from perlin_noise import PerlinNoise  # first python implementation i found online
from stats import Stat
from win_manager import BOARD_HEIGHT, BOARD_WIDTH

PATH_NOISE=5


def genRooms(board: list[list[Cell | None]], start_pos: Vec2):
  """
  Generates the rooms that occupy the board, places them directly on the board
  Returns a dict[int, list[Vec2]] that maps every room to the list of it's edges, meant for the genPaths step
  """
  rooms: list[list[Vec2]] = []
  for room in range(random.randint(3,7)):
    rooms.append([])

    # choose room size to be anything bigger than 3x3
    # when generating > 3 rooms the later ones are smaller
    w = random.randint(2,8-(room//3)*2)
    if w <= 3:
      h = random.randint(4,8-(room//3)*2)
    else:
      h = random.randint(2,8-(room//3)*2)

    for attempt in range(50): # give up making this room after 50 attempts
      if attempt==25: # make room smaller after 25 attempts to try and fit it
        if w<h:
          h-=1
        else:
          w-=1

      if room==0:
        # first room generated is guaranteed to be able to contain the start_pos
        sx = random.randint(start_pos.x-w, start_pos.x-1)
        sy = random.randint(start_pos.y-h, start_pos.y-1)
      else:
        sx = random.randrange(1,BOARD_WIDTH-w-1)
        sy = random.randrange(1,BOARD_HEIGHT-h-1)

      # check for collisions with other rooms
      # the walls can collide and be out of the level
      valid = True
      for y in range(sy+1,sy+1+h):
        if not valid: break
        for x in range(sx+1,sx+1+w):
          if y>BOARD_HEIGHT-1 or x>BOARD_WIDTH-1:
            valid = False
            break
          if board[y][x] is not None:
            valid = False
            break

      if not valid: continue

      for y in range(sy,sy+h+2):
        for x in range(sx,sx+w+2):
          if y==sy or y==sy+h+1 or x==sx or x==sx+w+1:
            if not (y<0 or y>BOARD_HEIGHT-1 or x<0 or x>BOARD_WIDTH-1):
              board[y][x] = Cell(CellType.WALL) # edges are walls
            if not (( y==sy or y==sy+h+1 ) and ( x==sx or x==sx+w+1 )):
              rooms[room].append(Vec2(y,x)) # added non-corner walls for later
          else:
            board[y][x] = Cell(CellType.EMPTY)

      break
  return rooms

def genPaths(board: list[list[Cell | None]], rooms: list[list[Vec2]]):
  # generated with A* but random weights to make the path more fun
  # using a smooth noise makes it prefer going in straight lines instead of random zig zags
  noise=PerlinNoise()

  # makes the minimum number of paths needed + a couple maybe
  pathn = len(rooms)-1 + (random.randint(0,1) if len(rooms)>=5 else 0) + (random.randint(0,1) if len(rooms)>=6 else 0)

  connected: list[int] = [0] # the spawn room is the only reachable one
  disconnected: list[int] = list(range(len(rooms)))
  disconnected.remove(0)

  for _ in range(pathn):
    # every path must connect a connected room to an unconnected one
    # until all rooms are connected then it can just do whatev
    if len(connected)!=len(rooms):
      start_room = random.choice(connected)
      end_room = random.choice(disconnected)
    else:
      while True:
        start_room, end_room = random.choices(range(len(rooms)), k=2)

        # stop paths from a room to itself
        if start_room!=end_room: break

    start_node = random.choice(rooms[start_room])
    end_node = random.choice(rooms[end_room])

    def cost(p: Vec2):
      if p==start_node or p==end_node: return 0  # noqa: B023
      if p.x < 0 or p.x > BOARD_WIDTH-1 or p.y < 0 or p.y > BOARD_HEIGHT-1:
        # stop A* from going outside the board
        return inf
      if board[p.y][p.x] is not None and cast(Cell, board[p.y][p.x]).base_cell != CellType.PATH:
        # stop A* from crossing over existing gen while allowing paths crossing over
        return inf

      # measured scaling
      # range with *0.05 is at most -0.6 to 0.6
      # so this should be from 1 to 1+1.2*PATH_NOISE
      return 1 + (0.6+noise((p.x*0.05,p.y*0.05)))*PATH_NOISE

    path = a_star(start_node, end_node, cost)
    if not path: continue # give up on failed paths, assuming it's impossible for some reason

    if len(connected)!=len(rooms):
      connected.append(end_room)
      disconnected.remove(end_room)

    for cell in path:
      board[cell.y][cell.x] = Cell(CellType.PATH)

    board[start_node.y][start_node.x] = Cell(CellType.DOOR)
    board[end_node.y][end_node.x] = Cell(CellType.DOOR)

def populateEnemies(start_pos: Vec2, board: list[list[Cell | None]], points: int):
  enemies: list[Enemy] = []
  while points > 0:
    for enemy_poss in ENEMY_REGISTRY:
      if enemy_poss[0] > points: continue

      if random.uniform(0,1) > enemy_poss[1]: continue

      # create and add enemy to list
      enemy = EnemyFactory.createEnemy(enemy_poss[2])
      points-=enemy_poss[0]

      # find random valid spot to place enemy
      # valid is a empty or path spot with no other entity
      # that isn't too close to the start
      # give up after 200 attempts
      for _ in range(200):
        y = random.randrange(0, BOARD_HEIGHT)
        x = random.randrange(0, BOARD_WIDTH)

        if (
            (cell := board[y][x]) is not None and
            (cell.base_cell == CellType.EMPTY or cell.base_cell == CellType.PATH) and
            cell.entity_cell is None and
            manhattan(Vec2(y,x), start_pos) > 7
          ):
          cast(Cell, board[y][x]).entity_cell = enemy
          enemy.x = x
          enemy.y = y
          break
      else:
        continue
      enemies.append(enemy) # only add enemy if it actually got placed

  return enemies

def populateLoot(board: list[list[Cell | None]], points: int):
  while points > 0:
    for loot_poss in LOOT_REGISTRY:
      if points < LOOT_REGISTRY[-1][0]: return # return in no more loot can be generated
      if loot_poss[0] > points: continue

      if random.uniform(0,1) > loot_poss[1]: continue

      # create and add enemy to list
      loot = ItemFactory.createItem(loot_poss[2])
      points-=loot_poss[0]

      if (equippable := loot.getComponent(ComponentId.EQUIPPABLE)) is not None:
        stat_changes = equippable.stat_changes
        for stat_change in stat_changes:
          if stat_change.stat==Stat.DAMAGE_BONUS:
            upgrades = random.randint(0, points//5)
            stat_change.change+=upgrades  # pyright: ignore[reportOperatorIssue]
            points-=upgrades

      # find random valid spot to place enemy
      # valid is a empty or path spot with no other entity
      # that isn't too close to the start
      # give up after 200 attempts
      for _ in range(200):
        y = random.randrange(0, BOARD_HEIGHT)
        x = random.randrange(0, BOARD_WIDTH)

        if (cell := board[y][x]) is not None and cell.base_cell == CellType.EMPTY:
          cast(Cell, board[y][x]).loot_cell.append(loot)
          break
      else:
        continue

# board is not a Board to avoid the annoying cycling import
def populateBoard(board: list[list[Cell | None]], start_pos: Vec2, points: int) -> tuple[Vec2, list[Enemy]]:
  """
  Directly populates the board that's passed in with rooms, paths, enemies and loot
  points determines the difficulty of enemies and the quality of loot.
  Returns the position of the generated down stairs and the list of the enemies on the level
  """
  rooms=genRooms(board, start_pos)
  board[start_pos.y][start_pos.x] = Cell(CellType.STAIRS_UP)
  genPaths(board, rooms)
  enemies=populateEnemies(start_pos, board, points)
  populateLoot(board, points)


  while True:
    y = random.randrange(0, BOARD_HEIGHT)
    x = random.randrange(0, BOARD_WIDTH)

    if (cell := board[y][x]) is not None and cell.base_cell == CellType.EMPTY:
      board[y][x] = Cell(CellType.STAIR_DOWN)
      return (Vec2(y,x), enemies)


