"""Manhattan, Euclidean and Ghost-Aware heuristics + dynamic switching.

A multi-goal heuristic estimates the cost of visiting ALL remaining goals:
    h = (distance to nearest remaining goal) + MST over the remaining goals
where "distance" is whichever metric the active heuristic uses.
"""
from __future__ import annotations

import math
from collections import Counter

MODES = ("manhattan", "euclidean", "ghost", "dynamic")


def manhattan(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def euclidean(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def _mst(points, dist):
    """Prim's MST weight over a handful of points."""
    pts = list(points)
    if len(pts) < 2:
        return 0.0
    in_tree, total = {0}, 0.0
    best = {i: dist(pts[0], pts[i]) for i in range(1, len(pts))}
    while best:
        j = min(best, key=best.get)
        total += best.pop(j)
        for k in best:
            best[k] = min(best[k], dist(pts[j], pts[k]))
    return total


def goal_term(pos, remaining, dist):
    if not remaining:
        return 0.0
    return min(dist(pos, g) for g in remaining) + _mst(remaining, dist)


class Heuristic:
    """Callable h(pos, remaining_goals, ghosts) with dynamic switching.

    mode      manhattan | euclidean | ghost | dynamic
    d1, d2    distance thresholds (to nearest remaining goal)
    radius    ghost danger radius R
    ghost_weight   strength of the ghost penalty (heuristic + step cost)

    Dynamic rule (evaluated at every node):
      1. any ghost within R of the node        -> Ghost-Aware
      2. nearest goal farther than D2           -> Manhattan   (distant)
      3. nearest goal between D1 and D2         -> Euclidean   (medium)
      4. nearest goal within D1                 -> Manhattan   (close: tightest estimate to finish)
    """

    def __init__(self, mode="dynamic", d1=4, d2=10, radius=3, ghost_weight=3.0):
        if mode not in MODES:
            raise ValueError(f"mode must be one of {MODES}")
        if d1 > d2:
            raise ValueError("D1 must be <= D2")
        self.mode, self.d1, self.d2 = mode, d1, d2
        self.radius, self.ghost_weight = radius, ghost_weight
        self.usage = Counter()          # which heuristic was chosen how often

    # -- ghost danger --------------------------------------------------
    def danger(self, pos, ghosts):
        """0 outside the radius, grows linearly as a ghost gets closer."""
        d = 0.0
        for g in ghosts:
            m = manhattan(pos, g)
            if m <= self.radius:
                d += self.radius - m + 1
        return d

    @property
    def uses_ghosts(self):
        return self.mode in ("ghost", "dynamic")

    def step_cost(self, pos, ghosts):
        """Cost of stepping onto pos. Ghost-aware modes make danger cells expensive."""
        if self.uses_ghosts and ghosts:
            return 1.0 + self.ghost_weight * self.danger(pos, ghosts)
        return 1.0

    # -- selection -----------------------------------------------------
    def select(self, pos, remaining, ghosts):
        if self.mode != "dynamic":
            return self.mode
        if ghosts and any(manhattan(pos, g) <= self.radius for g in ghosts):
            return "ghost"
        if not remaining:
            return "manhattan"
        near = min(manhattan(pos, g) for g in remaining)
        if near > self.d2:
            return "manhattan"
        if near > self.d1:
            return "euclidean"
        return "manhattan"

    def __call__(self, pos, remaining, ghosts=()):
        choice = self.select(pos, remaining, ghosts)
        self.usage[choice] += 1
        if choice == "euclidean":
            return goal_term(pos, remaining, euclidean)
        h = goal_term(pos, remaining, manhattan)
        if choice == "ghost":
            h += self.ghost_weight * self.danger(pos, ghosts)
        return h
