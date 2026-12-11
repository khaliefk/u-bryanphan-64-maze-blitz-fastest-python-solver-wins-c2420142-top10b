# Maze Blitz: Fastest Python Solver

[![make.fun](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/c/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/khaliefk/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142-top10b/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/khaliefk/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142-top10b/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

Entry for the make.fun 64-Maze Blitz bounty. For each maze in a batch it prints the fewest steps from S to E, or -1 when E cannot be reached. It reads the batch from the single file in /input and writes the answers to the matching file in /output.

## How it works

Each maze becomes one big integer bitmask. Rows are joined with a '#' sentinel, translated to '0' and '1' bytes, and parsed with int(..., 2). The mask is oriented so the S bit sits at the low end: big-int steps then cost in proportion to how far the frontier has spread from S instead of the full mask width on every level.

On larger mazes a short probe search runs from E first, in the orientation where E is low. It settles mazes whose answer is at most 32 steps, proves E unreachable when its component dies out, and measures how wide the E frontier grows. When the E frontier stays narrow, a second probe runs from S on the mask already built: it catches a dead S component the E probe cannot see and measures the S frontier the same way. Those widths, plus a branch mask that counts cells with three or more open neighbours, route each maze to the cheapest exact solver for its shape:

- Near-pure corridors (under two percent branch cells) go to corridor compression. Junction cells plus S and E become graph nodes, each maximal chain of degree-two cells becomes a weighted edge, and Dijkstra over the nodes gives the distance. Straight corridor runs are scanned with bytearray find calls, so a 100-cell straight costs one C scan instead of 100 Python steps.
- Mazes with a low branch ratio (under twelve percent) go to a bidirectional cell BFS on a wall-padded bytearray: two level frontiers, the smaller one expanded each round, meeting in the middle. Dense mazes whose probe frontier stays between eight and sixteen cells wide at level 32, the shape of rooms joined by single doors, take the same search under a pop budget.
- Large open mazes go to a Dial bucket A* search: integer f-scores, buckets instead of a heap, and a last-in-first-out dive inside each bucket that walks straight at E on open ground. It runs under a pop budget derived from the bitset cost estimate; on budget exhaustion the maze falls back to the bitset search, so a misleading heuristic can only waste the budget, never the answer.
- Everything else runs the bitset BFS: the frontier is one integer, one level is four shifts and an AND against the still-unvisited open cells, unrolled two levels at a time.

Small mazes in a batch (at most 1600 cells each) are packed side by side into a single wide bitmask with a uniform row stride and searched together, one packed level advancing every packed maze at once. Mazes leave the packed search as their E bit is hit; dead packed mazes are detected by a periodic frontier slice check, and the packed mask is compacted once enough mazes have finished.

## Run

Python 3.13, standard library only:

```
python3 main.py
```

With no file in /input it reads the batch from standard input and prints the answers, which covers the listing's sample check.
