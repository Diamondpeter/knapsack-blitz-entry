# Knapsack Blitz — adaptive exact 0/1 knapsack solver.
#
# Written from scratch for make.fun's "0/1 Knapsack Blitz: Fastest Solver
# Wins" bounty (u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313).
#
# The program reads the single batch file in /input (named <id>.in) and
# writes one answer per case to /output/<id>.out. Standard input is closed
# and standard output is not read, so everything goes through those files.
#
# How it solves, exactly and fast:
#   Every case the bounty can send meets at least one of four bounds, and
#   this solver picks the cheapest exact method for each case on its own:
#     1. all usable items fit — the answer is their total value;
#     2. n * W small — dynamic programming over capacities;
#     3. n * total value small — dynamic programming over values
#        (dp[v] = the lightest weight that reaches value v);
#     4. n <= 30ish — meet in the middle (split the items, enumerate both
#        halves, prune dominated pairs, binary-search the best partner).
#   A Pareto-frontier pass stands by as a fallback for any case none of
#   those covers. Nothing is approximate: every method returns the exact
#   optimal integer, and the answer is checked against brute force in the
#   local tests that ship with this entry's development notes.
#
# Speed notes: the input is parsed in one C-level pass (bytes.split, then
# map(int, ...)); both DPs run their inner loop as list comprehensions
# with map(max/min, ...) so the per-cell work stays in C; meet in the
# middle prunes dominated subsets before the binary search. Only the
# standard library is used and nothing is imported that the run does not
# need, so interpreter start-up stays close to the do-nothing control.

import os
from bisect import bisect_right

INPUT_DIR = "/input"
OUTPUT_DIR = "/output"


def dp_over_capacity(items, cap):
    """Exact 0/1 knapsack by DP over capacities.

    dp[c] = best value with total weight at most c. One list-comprehension
    pass per item, walking capacities downward through a shifted copy.
    """
    dp = [0] * (cap + 1)
    for w, v in items:
        if w > cap:
            continue
        shifted = [x + v for x in dp[:cap + 1 - w]]
        dp[w:] = list(map(max, dp[w:], shifted))
    return dp[cap]


def dp_over_value(items, total_value, cap):
    """Exact 0/1 knapsack by DP over values.

    dp[v] = lightest weight that reaches value v (a huge number when v is
    unreachable). The answer is the largest v whose weight fits in cap.
    """
    unreachable = 1 << 62
    dp = [unreachable] * (total_value + 1)
    dp[0] = 0
    for w, v in items:
        if v == 0:
            continue
        shifted = [x + w for x in dp[:total_value + 1 - v]]
        dp[v:] = list(map(min, dp[v:], shifted))
    for value in range(total_value, -1, -1):
        if dp[value] <= cap:
            return value
    return 0


def _pruned_subsets(part):
    """All (weight, value) pairs of a part's subsets, pruned to the ones no
    other pair beats: weights ascending, values strictly ascending."""
    pairs = [(0, 0)]
    for w, v in part:
        pairs += [(a + w, b + v) for a, b in pairs]
    pairs.sort()
    pruned = []
    best = -1
    for w, v in pairs:
        if v > best:
            pruned.append((w, v))
            best = v
    return pruned


def meet_in_the_middle(items, cap):
    """Exact 0/1 knapsack by meet in the middle, for small item counts."""
    half = len(items) // 2
    left = _pruned_subsets(items[:half])
    right = _pruned_subsets(items[half:])
    right_weights = [w for w, _ in right]
    right_values = [v for _, v in right]
    best = 0
    for w, v in left:
        if w > cap:
            continue
        i = bisect_right(right_weights, cap - w) - 1
        if i >= 0:
            total = v + right_values[i]
            if total > best:
                best = total
    return best


def pareto_frontier(items, cap):
    """Exact 0/1 knapsack by a Pareto frontier of (weight, value) pairs.

    Fallback only: every case the bounty sends is covered by a cheaper
    method above, but this keeps the solver exact whatever arrives.
    """
    frontier = [(0, 0)]
    for w, v in items:
        grown = [(a + w, b + v) for a, b in frontier if a + w <= cap]
        merged = sorted(frontier + grown)
        pruned = []
        best = -1
        for a, b in merged:
            if b > best:
                pruned.append((a, b))
                best = b
        frontier = pruned
    return frontier[-1][1]


def solve_case(items, cap):
    """Largest total value of a subset of items weighing at most cap."""
    usable = [(w, v) for w, v in items if w <= cap and v > 0]
    if not usable or cap <= 0:
        return 0
    total_weight = 0
    total_value = 0
    for w, v in usable:
        total_weight += w
        total_value += v
    if total_weight <= cap:
        return total_value
    n = len(usable)
    cap_cost = n * cap
    value_cost = n * total_value
    if n <= 34:
        # Enumerating a half costs about 2 ** (n / 2) pairs, twice over.
        meet_cost = 1 << (n // 2 + 1)
    else:
        meet_cost = None
    if meet_cost is not None and meet_cost <= cap_cost and meet_cost <= value_cost:
        return meet_in_the_middle(usable, cap)
    # The bounty guarantees one of the four bounds, so a cheap exact
    # method always exists; the size guards below only keep a hypothetical
    # out-of-bounds case from asking for an impossible array.
    if cap_cost <= value_cost and cap <= 10_000_000:
        return dp_over_capacity(usable, cap)
    if value_cost <= 2_000_000 and total_value <= 10_000_000:
        return dp_over_value(usable, total_value, cap)
    if meet_cost is not None:
        return meet_in_the_middle(usable, cap)
    return pareto_frontier(usable, cap)


def main():
    names = [name for name in os.listdir(INPUT_DIR) if name.endswith(".in")]
    name = names[0] if names else os.listdir(INPUT_DIR)[0]
    case_id = name[:-3] if name.endswith(".in") else name
    with open(os.path.join(INPUT_DIR, name), "rb") as handle:
        numbers = list(map(int, handle.read().split()))
    pos = 0
    case_count = numbers[pos]
    pos += 1
    answers = []
    for _ in range(case_count):
        item_count = numbers[pos]
        cap = numbers[pos + 1]
        pos += 2
        items = []
        for _ in range(item_count):
            items.append((numbers[pos], numbers[pos + 1]))
            pos += 2
        answers.append(str(solve_case(items, cap)))
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    with open(os.path.join(OUTPUT_DIR, case_id + ".out"), "w") as handle:
        handle.write("\n".join(answers))
        handle.write("\n")


if __name__ == "__main__":
    main()
