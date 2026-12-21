from collections.abc import Iterable
import curses

from gdefs import Rect, Vec2
from init_color import initColor

GAME_WIDTH_PERCENTAGE=0.75
INVENTORY_HEIGHT_PERCENTAGE=0.8
MSG_PADDING=8
BOARD_HEIGHT = 32
BOARD_WIDTH = 64

class Window:
  def __init__(self, has_border: bool = True):
    self.has_border: bool = has_border
    self.inner_window: curses.window | None = None
    self.outer_window: curses.window | None = None # mostly here for the border

    self.inner_y: int = 0
    self.inner_x: int = 0
    self.outer_y: int = 0
    self.outer_x: int = 0

    self.inner_width: int = 0
    self.inner_height: int = 0
    self.outer_height: int = 0
    self.outer_width: int = 0

  @property
  def initialized(self) -> bool:
    if self.inner_window is None:
      return False
    if self.has_border:
      if self.outer_window is None:
        return False

      if self.outer_height<=0 or self.outer_width<=0:
        return False

    if self.inner_height<=0 or self.inner_width<=0:  # noqa: SIM103
      return False

    return True

  @property
  def inner_rect(self) -> Rect:
    return Rect(Vec2(self.inner_y, self.inner_x), Vec2(self.inner_y+self.inner_height-1,self.inner_x+self.inner_width-1))
  @property
  def outer_rect(self) -> Rect:
    return Rect(Vec2(self.outer_y, self.outer_x), Vec2(self.outer_y+self.outer_height-1,self.outer_x+self.outer_width-1))

  def initWindow(self):
    if not (self.inner_height>0 and self.inner_width>0):
      raise ValueError("Invalid height/width for inner window", self.inner_height, self.inner_width)
    if  self.has_border and not (self.outer_height>0 and self.outer_width>0):
      raise ValueError("Invalid height/width for outer window", self.outer_height, self.outer_width)

    initColor()

    self.inner_window=curses.newwin(self.inner_height,self.inner_width, self.inner_y, self.inner_x)
    self.inner_window.keypad(True)
    self.inner_window.bkgd(" ", curses.color_pair(1))

    if self.has_border:
      self.outer_window=curses.newwin(self.outer_height, self.outer_width, self.outer_y, self.outer_x)
      self.outer_window.bkgd(" ", curses.color_pair(1))
      self.outer_window.border()

    self.refresh()

  def border(self):
    if self.has_border and self.initialized:
      assert(self.outer_window is not None)
      self.outer_window.border()
    else:
      raise RuntimeError("Tried drawing border on window without border")

  def refresh(self):
    if self.initialized:
      if self.has_border:
        assert(self.outer_window is not None)
        self.outer_window.noutrefresh()

      assert(self.inner_window is not None)
      self.inner_window.noutrefresh()

      curses.doupdate()

  def centerMessage(self, messages: str | Iterable[str]):
    if not self.initialized:
      raise RuntimeError("Tried display centered message before initialization")
    assert(self.inner_window is not None)

    messages = (messages,) if isinstance(messages, str) else tuple(messages)

    pady = (self.inner_height-len(messages))//2

    self.inner_window.erase()
    for message in messages:
      padx = (self.inner_width-len(message))//2

      self.inner_window.addstr(pady, padx, message)
      pady+=1

    self.inner_window.refresh()
    while self.inner_window.get_wch() not in (' ', '\n', '\r', curses.KEY_ENTER): ...

game_window = Window()
inventory_window = Window()
stat_window = Window()
msg_window = Window(has_border=False)


def init():
  updateSizes()

  msg_window.initWindow() # msg_window has to be initialized before game_window
  game_window.initWindow()
  stat_window.initWindow()
  inventory_window.initWindow()

  initColor()

  # inventory needs pad so we replace
  inventory_window.inner_window=curses.newpad(inventory_window.inner_height, inventory_window.inner_width)
  inventory_window.inner_window.bkgd(" ", curses.color_pair(1))
  inventory_window.inner_window.keypad(True)

  # same for stat
  stat_window.inner_window=curses.newpad(25, stat_window.inner_width)
  stat_window.inner_window.bkgd(" ", curses.color_pair(1))
  stat_window.inner_window.keypad(True)


def updateSizes():
  msg_window.inner_height=1; msg_window.inner_width=round(curses.COLS*GAME_WIDTH_PERCENTAGE)-MSG_PADDING*2
  msg_window.inner_y=0; msg_window.inner_x=MSG_PADDING

  game_window.outer_height=curses.LINES; game_window.outer_width=round(curses.COLS*GAME_WIDTH_PERCENTAGE)
  game_window.inner_height=BOARD_HEIGHT; game_window.inner_width=BOARD_WIDTH
  game_window.outer_y=0;game_window.outer_x=0
  game_window.inner_y=(game_window.outer_height-BOARD_HEIGHT)//2;game_window.inner_x=(game_window.outer_width-BOARD_WIDTH)//2
  print(game_window.inner_width, game_window.inner_height, game_window.inner_x, game_window.inner_y)

  inventory_window.outer_height=round(curses.LINES*INVENTORY_HEIGHT_PERCENTAGE); inventory_window.outer_width=curses.COLS-1-game_window.outer_width
  inventory_window.inner_height=inventory_window.outer_height-2; inventory_window.inner_width=inventory_window.outer_width-2
  inventory_window.outer_y=0;inventory_window.outer_x=game_window.outer_width
  inventory_window.inner_y=1;inventory_window.inner_x=inventory_window.outer_x+1

  stat_window.outer_height=curses.LINES-inventory_window.outer_height; stat_window.outer_width=inventory_window.outer_width
  stat_window.inner_height=stat_window.outer_height-2; stat_window.inner_width=stat_window.outer_width-2
  stat_window.outer_y=inventory_window.outer_height;stat_window.outer_x=inventory_window.outer_x
  stat_window.inner_y=stat_window.outer_y+1;stat_window.inner_x=stat_window.outer_x+1

  # TODO: add windows resizing

