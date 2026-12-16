import curses

GAME_WIDTH_PERCENTAGE=0.75
INVENTORY_HEIGHT_PERCENTAGE=0.8
MSG_PADDING=8

msg_height: int = 0
msg_width: int = 0

game_height: int = 0
game_width: int = 0

inventory_height: int = 0
inventory_width: int = 0

stat_height: int = 0
stat_width: int = 0


def update():
  global msg_height, msg_width, game_height, game_width, inventory_height, inventory_width, stat_height, stat_width

  msg_height=1; msg_width=round(curses.COLS*GAME_WIDTH_PERCENTAGE)-MSG_PADDING*2
  game_height=curses.LINES; game_width=round(curses.COLS*GAME_WIDTH_PERCENTAGE)
  inventory_height=round(curses.LINES*INVENTORY_HEIGHT_PERCENTAGE); inventory_width=curses.COLS-1-game_width
  stat_height=curses.LINES-inventory_height; stat_width=inventory_width

