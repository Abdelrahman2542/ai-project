"""Multi-goal A*: state = (position, frozenset of goals still to visit)."""
from __future__ import annotations

import heapq
import itertools
from dataclasses import dataclass, field


@dataclass
class SearchResult:
    path: list = field(default_factory=list)   # positions, including the start
    cost: float = 0.0                          # planner cost (includes ghost danger)
    expanded: int = 0
    generated: int = 0
    found: bool = False


def astar(layout, start, goals, heuristic, ghosts=()):
    """Visit every goal in any order. The heuristic is evaluated INSIDE node
    evaluation, so dynamic switching happens per generated node."""
    goals = frozenset(goals)
    start_state = (start, goals - {start})
    counter = itertools.count()
    best_g = {start_state: 0.0}
    parent = {}
    heap = [(heuristic(start, start_state[1], ghosts), next(counter), 0.0, start_state)]
    expanded = generated = 0

    while heap:
        _, _, g, state = heapq.heappop(heap)
        if g > best_g.get(state, float("inf")):
            continue                                  # stale entry
        pos, remaining = state
        if not remaining:                             # all goals visited
            path = [pos]
            while state in parent:
                state = parent[state]
                path.append(state[0])
            path.reverse()
            return SearchResult(path, g, expanded, generated, True)
        expanded += 1
        for nb in layout.neighbors(pos):
            nrem = remaining - {nb} if nb in remaining else remaining
            ns = (nb, nrem)
            ng = g + heuristic.step_cost(nb, ghosts)
            if ng < best_g.get(ns, float("inf")):
                best_g[ns] = ng
                parent[ns] = state
                generated += 1
                f = ng + heuristic(nb, nrem, ghosts)
                heapq.heappush(heap, (f, next(counter), ng, ns))
    return SearchResult(expanded=expanded, generated=generated)
