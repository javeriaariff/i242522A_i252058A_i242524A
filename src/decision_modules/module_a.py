"""Module A - Relief inventory (0/1 knapsack).

Primary : 0/1 knapsack dynamic programming, O(n*W) time, O(n*W) bits to
          rebuild the chosen set (one bytearray row per crate).
Baseline: greedy by value/weight, exact fraction compare (cross-multiplication),
          O(n log n); it is NOT optimal (trap case 47).
Both return the same result dictionary so the campaign can swap them.

Tie rules (documented, deterministic):
  * DP processes crates in crate_id order and takes a crate only when it
    STRICTLY improves a cell, so among optimal sets the reconstruction
    returns the same set every run.
  * Greedy sorts by ratio desc, then crate_id asc (total order of Sec. 4.4)
    and walks the whole list, adding every crate that still fits.
Owner: Member 1 (Zainab Tariq).
"""
from functools import cmp_to_key

from ..structures import merge_sort

# day -> (category, multiplier)   (Section 7.4)
DAY_VALUE_RULES = {2: (3, 2), 3: (0, 2), 5: (2, 3)}


def apply_day_values(crates, day):
    """Return new crate dicts whose 'value' follows the calendar of `day`.

    value = floor(base * multiplier); crates are copied, input is unchanged.
    """
    out = []
    rule = DAY_VALUE_RULES.get(day)
    for c in crates:
        d = dict(c)
        if "base_value" not in d:
            d["base_value"] = c["value"]
        if rule and c["cat"] == rule[0]:
            d["value"] = (d["base_value"] * rule[1])        # integers: floor is exact
        else:
            d["value"] = d["base_value"]
        out.append(d)
    return out


def _check(crates, capacity):
    if not isinstance(capacity, int) or isinstance(capacity, bool) or capacity < 0:
        raise ValueError("capacity must be a non-negative integer")
    seen = set()
    for c in crates:
        if c["weight"] <= 0:
            raise ValueError(f"crate {c['crate_id']}: weight must be positive")
        if c["value"] < 0:
            raise ValueError(f"crate {c['crate_id']}: value must be non-negative")
        if c["crate_id"] in seen:
            raise ValueError(f"duplicate crate_id {c['crate_id']}")
        seen.add(c["crate_id"])


def _result(crates, chosen_ids, capacity, ops, algorithm):
    by_id = {c["crate_id"]: c for c in crates}
    ids = sorted(chosen_ids)
    tw = sum(by_id[i]["weight"] for i in ids)
    tv = sum(by_id[i]["value"] for i in ids)
    status = "OK" if ids or not crates else "NOTHING_FITS"
    if crates and not ids and all(c["value"] == 0 for c in crates):
        status = "OK"
    return {"algorithm": algorithm, "status": status, "selected": ids,
            "total_value": tv, "total_weight": tw, "capacity": capacity, "ops": ops}


def knapsack_dp(crates, capacity):
    """Optimal 0/1 knapsack. Returns the common result dictionary.

    ops: items_examined, cells_computed (table cells written), table_cells
    allocated. Capacity is clipped to the total weight (no gain beyond it).
    """
    _check(crates, capacity)
    items = sorted(crates, key=lambda c: c["crate_id"])
    cap = min(capacity, sum(c["weight"] for c in items))
    best = [0] * (cap + 1)
    keep = []
    examined = cells = 0
    for c in items:
        wt, val = c["weight"], c["value"]
        examined += 1
        row = bytearray(cap + 1)
        if wt <= cap:
            cells += cap - wt + 1
            for w in range(cap, wt - 1, -1):
                cand = best[w - wt] + val
                if cand > best[w]:
                    best[w] = cand
                    row[w] = 1
        keep.append(row)
    chosen, w = [], cap
    for i in range(len(items) - 1, -1, -1):
        if keep[i][w]:
            chosen.append(items[i]["crate_id"])
            w -= items[i]["weight"]
    ops = {"items_examined": examined, "cells_computed": cells,
           "table_cells": len(items) * (cap + 1)}
    return _result(crates, chosen, capacity, ops, "knapsack_dp")


def _ratio_cmp(a, b):
    """value/weight descending (exact), ties by crate_id ascending."""
    lhs = a["value"] * b["weight"]
    rhs = b["value"] * a["weight"]
    if lhs != rhs:
        return -1 if lhs > rhs else 1
    return -1 if a["crate_id"] < b["crate_id"] else (1 if a["crate_id"] > b["crate_id"] else 0)


def greedy_ratio(crates, capacity):
    """Baseline: best value/kg first, add whenever the crate still fits."""
    _check(crates, capacity)
    stats = {"comparisons": 0, "moves": 0}
    # merge sort with the cross-multiplication order, counting comparisons
    order = _sort_by_ratio(crates, stats)
    load, chosen, examined = 0, [], 0
    for c in order:
        examined += 1
        if load + c["weight"] <= capacity:
            load += c["weight"]
            chosen.append(c["crate_id"])
    ops = {"items_examined": examined, "key_comparisons": stats["comparisons"],
           "element_moves": stats["moves"]}
    return _result(crates, chosen, capacity, ops, "greedy_ratio")


def _sort_by_ratio(crates, stats):
    """Merge sort with the exact-fraction comparator (no floats)."""
    items = list(crates)
    n = len(items)
    if n < 2:
        return items
    buf = items[:]

    def rec(lo, hi):
        if hi - lo < 2:
            return
        mid = (lo + hi) >> 1
        rec(lo, mid)
        rec(mid, hi)
        i, j, k = lo, mid, lo
        while i < mid and j < hi:
            stats["comparisons"] += 1
            if _ratio_cmp(items[j], items[i]) < 0:
                buf[k] = items[j]; j += 1
            else:
                buf[k] = items[i]; i += 1
            k += 1
        while i < mid:
            buf[k] = items[i]; i += 1; k += 1
        while j < hi:
            buf[k] = items[j]; j += 1; k += 1
        items[lo:hi] = buf[lo:hi]
        stats["moves"] += hi - lo
    rec(0, n)
    return items


def solve(crates, capacity, algorithm="dp"):
    """Entry point used by the coordinator. algorithm: 'dp' or 'greedy'."""
    if algorithm == "dp":
        return knapsack_dp(crates, capacity)
    if algorithm == "greedy":
        return greedy_ratio(crates, capacity)
    raise ValueError(f"unknown algorithm {algorithm!r}")
