import curses


black: int | None = None

# redefine colors to try and have a pure black background
def initColor():
  """Makes sure color pair 1 is pure black"""
  global black
  if black: return # already initialized
  if curses.has_colors():
    curses.start_color()

    if curses.can_change_color() and curses.COLORS > 16:
      black = 16 if curses.COLORS >= 256 else 8
      curses.init_color(black, 0, 0, 0)
    elif curses.COLORS >= 256:
      # index 16 is pure black on the default 256 color pallete
      black = 16
    else:
      black = curses.COLOR_BLACK

    curses.init_pair(1, curses.COLOR_WHITE, black)

