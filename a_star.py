import heapq
import itertools
from collections.abc import Callable
from math import inf

from gdefs import Vec2


# used for a_star heuristic as proj_cost=manhattan(p)+cost(p)
def manhattan(p1: Vec2, p2: Vec2):
  return abs(p1.x-p2.x)+abs(p1.y-p2.y)

def reconstruct_path(came_from: dict[Vec2, Vec2], current: Vec2) -> list[Vec2]:
  total_path: list[Vec2] = [current]
  while current in came_from:
    current = came_from[current]
    total_path.append(current)

  total_path.reverse()
  return total_path

def a_star(start: Vec2, end: Vec2, cost: Callable[[Vec2], float]) -> list[Vec2] | None:
  """
  Runs the A* algorithm to find the best path from start to end
  cost is a function that determines the cost of going through the specific cell, set to inf for non traversable cells
  it returns a List[Vec2] of the cells it traversed in order from the first(start) to the last(end)
  """
  # implementation of the algorithm presented by wikipedia: https://en.wikipedia.org/wiki/A*_search_algorithm

  def h(node: Vec2): return manhattan(node, end)

  open_set: list[tuple[float, int, Vec2]] = []
  counter = itertools.count() # needed for tiebreakers

  came_from: dict[Vec2, Vec2] = {}

  g_score: dict[Vec2, float] = {}
  g_score[start] = 0

  f_score: dict[Vec2, float] = {}
  f_score[start] = h(start)

  def open_set_push(node: Vec2): heapq.heappush(open_set, (f_score.get(node,inf), next(counter), node))
  def open_set_pop(): return heapq.heappop(open_set)

  open_set_push(start)
  cycles = 0
  while open_set and cycles<8000:
    current = open_set_pop()[2]
    if current == end:
      return reconstruct_path(came_from, current)

    for dx,dy in ((-1,0),(1,0),(0,-1),(0,1)):
      neighbor = Vec2(current.y+dy,current.x+dx)

      tentative_g_score = g_score.get(current, inf) + cost(neighbor)
      if tentative_g_score < g_score.get(neighbor, inf):
        came_from[neighbor] = current
        g_score[neighbor] = tentative_g_score
        f_score[neighbor] = tentative_g_score + h(neighbor)
        # no check before adding because the heuristic is both admissible and consistent
        open_set_push(neighbor)

    cycles+=1

  return None
