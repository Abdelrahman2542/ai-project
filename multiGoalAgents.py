"""Multi-Goal A* with Dynamic Heuristic Switching, for the CS188 Pacman framework.

Drop-in agent: pacman.py loads any module whose name ends in 'gents.py'.

  python pacman.py -l threeGoalsMedium -p MultiGoalAStarAgent -g DirectionalGhost \
      -a heuristic=dynamic,d1=4,d2=10,R=3 -z 0.7

Agent arguments (-a key=value,key=value):
  heuristic   manhattan | euclidean | ghost | dynamic   (default dynamic)
  d1, d2      distance thresholds for switching          (default 4, 10)
  R           ghost danger radius                        (default 3)
  ghostWeight ghost penalty strength                     (default 3.0)
  maxMoves    give up after this many moves              (default 400)

Goals = the food dots left on the board (the threeGoals* layouts have exactly 3).
The plan is recomputed every move because ghosts move.
"""
import time

from game import Agent, Directions
from multigoal.astar import astar
from multigoal.heuristics import Heuristic

_DELTAS = ((0, 1, Directions.NORTH), (0, -1, Directions.SOUTH),
           (1, 0, Directions.EAST), (-1, 0, Directions.WEST))
_ACTION = {(dx, dy): a for dx, dy, a in _DELTAS}


class EpisodeTimeout(Exception):
    """Raised when the agent exceeds maxMoves (used by the benchmark)."""


class _WallGrid:
    """Adapter so multigoal.astar can walk the framework's wall Grid."""

    def __init__(self, walls):
        self.walls, self.width, self.height = walls, walls.width, walls.height

    def neighbors(self, p):
        x, y = p
        for dx, dy, _ in _DELTAS:
            nx, ny = x + dx, y + dy
            if 0 <= nx < self.width and 0 <= ny < self.height and not self.walls[nx][ny]:
                yield (nx, ny)


class MultiGoalAStarAgent(Agent):
    def __init__(self, heuristic="dynamic", d1=4, d2=10, R=3, ghostWeight=3.0,
                 maxMoves=400, raiseOnTimeout=False):
        self.h = Heuristic(heuristic, float(d1), float(d2), int(R), float(ghostWeight))
        self.maxMoves = int(maxMoves)
        self.raiseOnTimeout = bool(raiseOnTimeout)
        self._reset()

    def _reset(self):
        self.expanded, self.runtime, self.plans, self.moves = 0, 0.0, 0, 0
        self.grid = None
        self.h.usage.clear()

    def registerInitialState(self, state):
        self._reset()
        self.grid = _WallGrid(state.getWalls())

    def getAction(self, state):
        if self.moves >= self.maxMoves:
            if self.raiseOnTimeout:
                raise EpisodeTimeout()
            return Directions.STOP
        pos = state.getPacmanPosition()
        goals = set(state.getFood().asList())
        ghosts = [(int(round(g.getPosition()[0])), int(round(g.getPosition()[1])))
                  for g in state.getGhostStates() if g.scaredTimer <= 0]
        if not goals:
            return Directions.STOP
        t0 = time.perf_counter()
        res = astar(self.grid, pos, goals, self.h, ghosts)
        self.runtime += time.perf_counter() - t0
        self.expanded += res.expanded
        self.plans += 1
        if not res.found or len(res.path) < 2:
            return Directions.STOP
        nxt = res.path[1]
        self.moves += 1
        return _ACTION[(nxt[0] - pos[0], nxt[1] - pos[1])]

    def final(self, state):
        outcome = "WIN" if state.isWin() else ("COLLISION" if state.isLose() else "UNFINISHED")
        print("[MultiGoalAStar] %s | moves %d | nodes expanded %d (%d plans) | planning %.1f ms | heuristics used %s"
              % (outcome, self.moves, self.expanded, self.plans, self.runtime * 1000, dict(self.h.usage)))
