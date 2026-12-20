import curses
from typing import final, overload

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
        if (cell := self.board[y][x]) is not None:
          try:
            game_window.inner_window.addch(y,x,cell.char)
          except curses.error:
            pass  # writing to last cell fails, kinda bandaid fix but whatev

  def refresh(self):
    self.noutrefresh()
    game_window.refresh()

