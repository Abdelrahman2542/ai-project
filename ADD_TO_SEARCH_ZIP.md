# Adding Multi-Goal A* to the CS188 `search.zip`

This add-on only ADDS files. It does not edit `search.py`, `searchAgents.py` or anything else
from search.zip, so the Project 1 autograder and your Gradescope submission are unaffected.

## 1. Get the base code
Download https://inst.eecs.berkeley.edu/~cs188/fa25/assets/projects/search.zip and unzip it (you get a folder `search/`).

## 2. Copy the add-on over it
Unzip `search_addon.zip` INTO that same folder (merge/overwrite when asked). Result:

    search/
      pacman.py, game.py, search.py, searchAgents.py ...   (original files, untouched)
      multiGoalAgents.py          <- the agent (pacman.py auto-loads files ending in "gents.py")
      multiGoalBenchmark.py       <- nodes / runtime / path cost / collision-rate comparison
      multigoal/                  <- A* + heuristics (astar.py, heuristics.py)
      layouts/threeGoalsSmall.lay, threeGoalsMedium.lay, threeGoalsLarge.lay

Or by hand: copy `multiGoalAgents.py`, `multiGoalBenchmark.py`, the `multigoal` folder, and the three
`.lay` files (into `layouts/`).

## 3. Run it with Pacman graphics (open a terminal in `search/`)
    python pacman.py -l threeGoalsSmall  -p MultiGoalAStarAgent -g DirectionalGhost -a heuristic=dynamic,d1=4,d2=10,R=3
    python pacman.py -l threeGoalsMedium -p MultiGoalAStarAgent -g DirectionalGhost -a heuristic=dynamic,d1=4,d2=10,R=3 -z 0.8
    python pacman.py -l threeGoalsLarge  -p MultiGoalAStarAgent -g DirectionalGhost -a heuristic=dynamic,d1=4,d2=10,R=3 -z 0.5

Compare heuristics by changing `heuristic=` to `manhattan`, `euclidean`, `ghost` or `dynamic`.
Add `--frameTime 0.05` to speed up, `-n 5` to play 5 games, `-q` for no graphics.
Each game prints: outcome, moves, nodes expanded, planning time, and which heuristics were used.

## 4. Full evaluation
    python multiGoalBenchmark.py --episodes 20 --csv results.csv

## Notes
* Goals = the food dots left on the board. The three layouts contain exactly 3 dots, so eating all of
  them = visiting all 3 goals = win. Touching a ghost = collision (game lost).
* Agent flags: heuristic, d1, d2, R (ghost radius), ghostWeight, maxMoves.
* Python 3 required (as for the course code).
* Keep the add-on files out of what you upload to the Project 1 Gradescope assignment; they are not part of it.
