# 0/1 Knapsack Blitz: Fastest Solver Wins

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/AdityaVhrz12/0-1-knapsack-blitz-fastest-solver-wins/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/AdityaVhrz12/0-1-knapsack-blitz-fastest-solver-wins/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

# 0/1 Knapsack Blitz Solver

Exact 0/1 knapsack batch solver written in Python 3.13 using only the standard library (`os`).

## What it does

Reads a batch test file from `/input/<id>.in` (or `$MAKEFUN_INPUT_DIR/<id>.in`) and writes the exact optimal total integer value for each test case, one per line, to `/output/<id>.out` (or `$MAKEFUN_OUTPUT_DIR/<id>.out`).

To handle every bound regime quickly and deterministically without external dependencies:

- **Fast byte-level filtering and all-fit short-circuits** skip parsing items heavier than `W` and avoid weight parsing when all items trivially fit.
- **Weight-bucket dominance reduction** caps items of identical weight `w` to the top `W // w` values when `W` is small and `N` is large.
- **Exact ratio-ordered expanding-core DP** expands outward from the LP break item with exact integer upper-bound pruning and Pareto dominance.
- **Exact LP reduced-cost fixing** fixes items whose reduced cost exceeds the optimality gap before falling back.
- **Zero-shift bit-packed meet-in-the-middle**, **vectorized capacity DP**, and **vectorized value DP** provide exact fallbacks across all four guaranteed bounds (`n * W <= 2,000,000`, `n * V <= 2,000,000`, `n <= 30`, or all usable items fit).

## How to run

Run with Python 3.13:

```bash
MAKEFUN_INPUT_DIR=/path/to/input MAKEFUN_OUTPUT_DIR=/path/to/output python3.13 -P -s main.py
```

Or grade locally against the bounty kit examples:

```bash
node <kit>/cli/makefun.mjs grade-local --kit <kit> --bot . --driver process --worktree
```
