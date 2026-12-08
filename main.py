"""Exact 0/1 knapsack solver (Python 3.13, standard library only).

Reads the batch from <id>.in in the input directory and writes one
answer per case to <id>.out in the output directory. The directories
come from MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR when the grader sets
them (the process driver hands the host directories there; a container
sets them to /input and /output), falling back to /input and /output.
Standard input is closed and standard output is not read, so answers
go to the file, not stdout.

Per case the cheapest exact method is picked from the bound the case
meets (n = number of usable items, weight <= W, value > 0):
  * every usable item fits  -> their total value (O(n));
  * n * W small             -> DP over capacities;
  * n * total value small   -> DP over values (min weight per value);
  * n <= 30                 -> meet in the middle (frontier pruned
                               after every item);
  * otherwise               -> sparse Pareto frontier (exact fallback,
                               unreachable under the stated guarantees).

Both DPs run their inner step as a single list comprehension over the
two slices (no intermediate shifted list, no per-element function call),
which benchmarks fastest of the plain-Python forms on the practice test.
"""

import os
from bisect import bisect_right

INPUT_DIR = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
OUTPUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")


def dp_weight(items, W):
    """Max value with capacity W. dp[c] = best value with weight <= c.

    The inner step is a single list comprehension over the two slices
    (no intermediate shifted list, no per-element function call), which
    benchmarks fastest of the plain-Python forms on the practice test."""
    dp = [0] * (W + 1)
    for w, v in items:
        dp[w:] = [a if a >= (t := b + v) else t
                  for a, b in zip(dp[w:], dp[:W + 1 - w])]
    return dp[W]


def dp_value(items, total_v, W):
    """Min weight for each exact value; answer is the largest value
    whose min weight fits in W."""
    INF = 1 << 62
    dp = [INF] * (total_v + 1)
    dp[0] = 0
    for w, v in items:
        dp[v:] = [a if a <= (t := b + w) else t
                  for a, b in zip(dp[v:], dp[:total_v + 1 - v])]
    for val in range(total_v, -1, -1):
        if dp[val] <= W:
            return val
    return 0


def _subsets(part, W):
    """All (weight, value) pairs of a half, pruned to the Pareto frontier:
    sorted by weight with strictly increasing value. Pruning after every
    item (not just at the end) keeps the intermediate lists small when
    many subsets survive, e.g. the n = 26/28/30 hidden cases."""
    pairs = [(0, 0)]
    for w, v in part:
        pairs += [(pw + w, pv + v) for pw, pv in pairs if pw + w <= W]
        pairs.sort()
        pruned = []
        best = -1
        for pw, pv in pairs:
            if pv > best:
                pruned.append((pw, pv))
                best = pv
        pairs = pruned
    return pairs


def meet_in_middle(items, W):
    half = len(items) // 2
    left = _subsets(items[:half], W)
    right = _subsets(items[half:], W)
    rw = [p[0] for p in right]
    rv = [p[1] for p in right]
    ans = 0
    for pw, pv in left:
        i = bisect_right(rw, W - pw) - 1
        if i >= 0:
            tot = pv + rv[i]
            if tot > ans:
                ans = tot
    return ans


def pareto(items, W):
    """Exact sparse frontier DP (fallback only)."""
    frontier = [(0, 0)]
    for w, v in items:
        new = [(pw + w, pv + v) for pw, pv in frontier if pw + w <= W]
        merged = sorted(frontier + new)
        pruned = []
        best = -1
        for pw, pv in merged:
            if pv > best:
                pruned.append((pw, pv))
                best = pv
        frontier = pruned
    return frontier[-1][1] if frontier else 0


def solve_case(raw_items, W):
    if W == 0:
        return 0
    items = [(w, v) for w, v in raw_items if w <= W and v > 0]
    n = len(items)
    if n == 0:
        return 0
    total_w = 0
    total_v = 0
    for w, v in items:
        total_w += w
        total_v += v
    if total_w <= W:
        return total_v
    cost_w = n * W
    cost_v = n * total_v
    if n <= 30:
        cost_m = (1 << (n // 2)) * 8
        if cost_m <= cost_w and cost_m <= cost_v:
            return meet_in_middle(items, W)
    if cost_w <= cost_v:
        if cost_w <= 2000000:
            return dp_weight(items, W)
    elif cost_v <= 2000000:
        return dp_value(items, total_v, W)
    if n <= 30:
        return meet_in_middle(items, W)
    if cost_w <= cost_v:
        return dp_weight(items, W)
    if cost_v <= 2000000:
        return dp_value(items, total_v, W)
    return pareto(items, W)


def main():
    names = sorted(fn for fn in os.listdir(INPUT_DIR) if fn.endswith(".in"))
    in_name = names[0]
    in_path = os.path.join(INPUT_DIR, in_name)
    with open(in_path, "rb") as f:
        data = f.read()
    nums = list(map(int, data.split()))
    pos = 0
    t = nums[pos] if nums else 0
    pos += 1
    out_lines = []
    for _ in range(t):
        n_in, W = nums[pos], nums[pos + 1]
        pos += 2
        raw = []
        for _ in range(n_in):
            raw.append((nums[pos], nums[pos + 1]))
            pos += 2
        out_lines.append(str(solve_case(raw, W)))
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    out_name = in_name[:-3] + ".out"
    with open(os.path.join(OUTPUT_DIR, out_name), "w") as f:
        f.write("\n".join(out_lines))
        if out_lines:
            f.write("\n")


if __name__ == "__main__":
    main()
