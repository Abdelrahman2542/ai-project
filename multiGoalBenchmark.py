"""Compare heuristics on the small / medium / large threeGoals layouts.

  python multiGoalBenchmark.py                  # 20 games per cell
  python multiGoalBenchmark.py --episodes 50 --csv results.csv
"""
import argparse
import csv
import random
from statistics import mean

import ghostAgents
import layout
import textDisplay
from pacman import ClassicGameRules

from multiGoalAgents import EpisodeTimeout, MultiGoalAStarAgent

LAYOUTS = {"small": "threeGoalsSmall", "medium": "threeGoalsMedium", "large": "threeGoalsLarge"}
MODES = ("manhattan", "euclidean", "ghost", "dynamic")


def play(lay, agent, seed):
    random.seed(seed)                                   # same ghost randomness for every heuristic
    ghosts = [ghostAgents.DirectionalGhost(i + 1) for i in range(lay.getNumGhosts())]
    game = ClassicGameRules().newGame(lay, agent, ghosts, textDisplay.NullGraphics(), True, False)
    try:
        game.run()
    except EpisodeTimeout:
        pass
    return game.state


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--episodes", type=int, default=20)
    p.add_argument("--d1", type=float, default=4)
    p.add_argument("--d2", type=float, default=10)
    p.add_argument("--R", type=int, default=3)
    p.add_argument("--ghostWeight", type=float, default=3.0)
    p.add_argument("--maxMoves", type=int, default=300)
    p.add_argument("--csv")
    a = p.parse_args()

    rows = []
    for size, name in LAYOUTS.items():
        lay = layout.getLayout(name)
        for mode in MODES:
            agent = MultiGoalAStarAgent(mode, a.d1, a.d2, a.R, a.ghostWeight, a.maxMoves, True)
            stats = []
            for ep in range(a.episodes):
                state = play(lay, agent, ep)
                stats.append(dict(win=state.isWin(), hit=state.isLose(), moves=agent.moves,
                                  nodes=agent.expanded, ms=agent.runtime * 1000))
            ok = [s["moves"] for s in stats if s["win"]]
            rows.append(dict(map=size, heuristic=mode, episodes=a.episodes,
                             nodes_expanded=mean(s["nodes"] for s in stats),
                             runtime_ms=mean(s["ms"] for s in stats),
                             path_cost=mean(ok) if ok else float("nan"),
                             collision_rate=sum(s["hit"] for s in stats) / a.episodes,
                             success_rate=len(ok) / a.episodes))
    hdr = "%-7s%-11s%10s%10s%8s%9s%9s" % ("map", "heuristic", "nodes", "ms", "path", "collide", "success")
    print(hdr + "\n" + "-" * len(hdr))
    for r in rows:
        print("%-7s%-11s%10.0f%10.1f%8.1f%9.0f%%%8.0f%%" % (
            r["map"], r["heuristic"], r["nodes_expanded"], r["runtime_ms"], r["path_cost"],
            100 * r["collision_rate"], 100 * r["success_rate"]))
    if a.csv:
        with open(a.csv, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
        print("saved", a.csv)


if __name__ == "__main__":
    main()
