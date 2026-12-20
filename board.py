import curses
from typing import cast, final, overload

from board_gen import populateBoard
from cells import Cell
from gdefs import Vec2
from win_manager import BOARD_HEIGHT, BOARD_WIDTH, game_window


@final
class Board:
  def __init__(self, start_pos: Vec2, points: int):
    """
    Create board and generate the inside, start_pos
    start_pos is the coordinates of the starting staircase
    """
    self.board: list[list[Cell | None]] = [[None] * BOARD_WIDTH for _ in range(BOARD_HEIGHT)] # comprehension to avoid references

    self.entrace_pos = start_pos
    self.exit_pos, self.enemies = populateBoard(self.board, start_pos, points)

    # update board reference for all enemies
    for enemy in self.enemies:
      enemy.setBoard(self)

    # entrance is always revealed
    self.floodDiscover(self.entrace_pos)

  @property
  def height(self): return BOARD_HEIGHT
  @property
  def width(self): return BOARD_WIDTH

  @overload
  def __getitem__(self, key: int) -> list[Cell | None]: ...
  @overload
  def __getitem__(self, key: tuple[int, int]) -> Cell | None: ...

  def __getitem__(self, key: int | tuple[int, int]):
    if isinstance(key, int):
      return self.board[key]
    else:
      y,x = key # deconstruct tuple assuming (y,x)
      return self.board[y][x]

  def __setitem__(self, key: tuple[int, int], value: Cell | None):
    y,x = key # deconstruct tuple assuming (y,x)
    self.board[y][x]=value

  def __delitem__(self, key: tuple[int, int]):
    y,x = key # deconstruct tuple assuming (y,x)
    self.board[y][x]=None

  def noutrefresh(self):
    if not game_window.initialized:
      raise RuntimeError("Tried running refresh before initializing board")
    assert(game_window.inner_window is not None and game_window.outer_window is not None)

    for y in range(BOARD_HEIGHT):
      for x in range(BOARD_WIDTH):
        if (cell := self.board[y][x]) is not None and cell.discovered:
          try:
            game_window.inner_window.addch(y,x,cell.char)
          except curses.error:
            pass  # writing to last cell fails, kinda bandaid fix but whatev

  def refresh(self):
    self.noutrefresh()
    game_window.refresh()

  # flood fill map discovery
  def floodDiscover(self, pos: Vec2):

    discover_queue: list[Vec2] = [pos]
    # the cell that's being discovered will discover neighbors regardless of it's discoverability
    discover_queue+=[Vec2(pos.y-1, pos.x),Vec2(pos.y, pos.x-1),Vec2(pos.y+1, pos.x),Vec2(pos.y, pos.x+1)]

    while discover_queue:
      p = discover_queue.pop(0)

      if not (0 <= p.y < BOARD_HEIGHT and 0 <= p.x < BOARD_WIDTH): continue
      if self.board[p.y][p.x] is None: continue
      if cast(Cell, self.board[p.y][p.x]).discovered: continue

      cast(Cell, self.board[p.y][p.x]).discovered = True

      if cast(Cell, self.board[p.y][p.x]).discoverable:
        discover_queue+=[Vec2(p.y-1, p.x),Vec2(p.y, p.x-1),Vec2(p.y+1, p.x),Vec2(p.y, p.x+1)]

