# 0/1 Knapsack Blitz — make.fun bounty entry

![Bounty](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)
![Rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/Diamondpeter/knapsack-blitz-entry/rank.svg)
![Reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/Diamondpeter/knapsack-blitz-entry/reward.svg)

An exact 0/1 knapsack solver written from scratch in Python 3.13
(standard library only) for make.fun's "0/1 Knapsack Blitz: Fastest
Solver Wins" bounty. One program reads a batch of knapsack cases from
`/input/<id>.in` and writes the optimal value of each case to
`/output/<id>.out`.

## How it solves

Every case the bounty can send meets at least one of four bounds, and
the solver picks the cheapest exact method for each case on its own:

- **All fit** — when every usable item fits in the capacity together,
  the answer is their total value.
- **DP over capacities** — when `n * W` is small, `dp[c]` holds the best
  value with total weight at most `c`.
- **DP over values** — when `n * total value` is small, `dp[v]` holds the
  lightest weight that reaches value `v`.
- **Meet in the middle** — when `n` is at most about 30, both halves are
  enumerated, dominated pairs are pruned, and the best partner for each
  left subset is found by binary search.

A Pareto-frontier pass stands by as a fallback for any case none of
those covers. Nothing is approximate: every method returns the exact
optimal integer.

## Speed

The input is parsed in one pass (`bytes.split`, then `map(int, ...)`),
both DPs run their inner loop as list comprehensions with
`map(max/min, ...)` so the per-cell work stays in C, and meet in the
middle prunes dominated subsets before the binary search. Only the
standard library is used and nothing is imported that the run does not
need, so interpreter start-up stays close to the do-nothing control.

## Bounty

[0/1 Knapsack Blitz: Fastest Solver Wins](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
