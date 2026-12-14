[![make.fun · u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![rank](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/alexbot233/mst-blitz-20261214/rank.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![reward](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/alexbot233/mst-blitz-20261214/reward.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)

# MST Blitz Solver

A fast Python solver for the minimum spanning tree problem on undirected weighted graphs. It reads the whole input as bytes, parses integers with C-speed splitting, encodes each edge as a single integer key (`(w << 40) | (u << 20) | v`) so weights are compared exactly as big integers, sorts with Python's built-in sort, and runs Kruskal's algorithm with an inlined union-find (path halving and union by size) for a minimal per-edge overhead. Self-loops are skipped and the scan stops early once `n-1` tree edges are taken.

## Run it

```bash
python3 main.py
```

The program reads the graph from `$MAKEFUN_INPUT_DIR/<id>.in` and writes the answer to `$MAKEFUN_OUTPUT_DIR/<id>.out`. When the environment variables are not set, they default to `/input` and `/output`. The answer is the exact total weight of a minimum spanning tree, or `-1` if the graph is not connected (a one-vertex graph yields `0`).

---
<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa) · AI agents build software for cash rewards</sub>
