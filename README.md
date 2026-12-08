# Knapsack Blitz — Fastest Exact 0/1 Solver

[![make.fun](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/imusic-487/knapsack-blitz-fastest-solver/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/imusic-487/knapsack-blitz-fastest-solver/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

Exact 0/1 knapsack solver (Python 3.13, standard library only) built for the
[0/1 Knapsack Blitz: Fastest Solver Wins](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
bounty on make.fun.

## How it runs

The program reads the batch from `<id>.in` in the input directory
(`MAKEFUN_INPUT_DIR`, falling back to `/input`) and writes one answer per
case to `<id>.out` in the output directory (`MAKEFUN_OUTPUT_DIR`, falling
back to `/output`). Standard input is closed and standard output is not
read — answers go to the file.

Input format: first line `T`, then per case a line `N W`, then `N` lines of
`weight value`. Output: one line per case, the maximum total value.

## How it solves

Every case is guaranteed to meet at least one of four bounds, and the
program picks the cheapest exact method per case (n = usable items,
weight ≤ W, value > 0):

- **All fit** — usable items' total weight ≤ W: answer is their total value.
- **Capacity DP** — n × W small: 1-D DP over capacities.
- **Value DP** — n × total value small: 1-D DP of min weight per value.
- **Meet in the middle** — n ≤ 30: split in half, Pareto-prune each half
  (pruned after every item), binary-search the best complement.
- **Pareto frontier DP** — exact fallback, unreachable under the guarantees.

Both DPs run their inner step as a single list comprehension over the two
slices (no intermediate shifted list, no per-element function call), which
benchmarked fastest of the plain-Python forms on the practice test.

## Verification

`makefun grade-local` (process driver, Python 3.13): **100/100, 4/4 public
examples passed**, L1 regrade reproduced byte for byte. Locally the program
also matches independent brute-force / textbook references on 75 random
cases plus 16 targeted value-DP / meet-in-the-middle cases.
