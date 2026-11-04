"""Module A: Relief Inventory.

The truck has a weight capacity. Each crate is indivisible, so this is the
0/1 Knapsack problem: maximize total value without exceeding capacity.
"""
from fractions import Fraction


def knapsack_dp(crates, capacity):
    """Exact 0/1 knapsack using a one-dimensional DP table.

    Time: O(n * capacity)
    Space: O(capacity)

    dp[w] stores the best value achievable with total weight at most w.
    The capacity loop runs backwards so one crate cannot be selected twice.
    """
    dp = [0] * (capacity + 1)

    for crate in crates:
        weight = crate["weight"]
        value = crate["value"]

        for current_capacity in range(capacity, weight - 1, -1):
            candidate = dp[current_capacity - weight] + value
            if candidate > dp[current_capacity]:
                dp[current_capacity] = candidate

    return dp[capacity]


def knapsack_with_items(crates, capacity):
    """Return (maximum_value, selected_crate_ids).

    Uses a 2D table to reconstruct which crates were selected.
    Time: O(n * capacity), space: O(n * capacity).
    """
    n = len(crates)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):
        crate = crates[i - 1]
        weight, value = crate["weight"], crate["value"]

        for cap in range(capacity + 1):
            dp[i][cap] = dp[i - 1][cap]
            if weight <= cap:
                take = dp[i - 1][cap - weight] + value
                if take > dp[i][cap]:
                    dp[i][cap] = take

    selected = []
    cap = capacity
    for i in range(n, 0, -1):
        if dp[i][cap] != dp[i - 1][cap]:
            crate = crates[i - 1]
            selected.append(crate["crate_id"])
            cap -= crate["weight"]

    selected.reverse()
    return dp[n][capacity], selected


def greedy_by_value_per_kg(crates, capacity):
    """A fast baseline: take crates by decreasing value/weight ratio.

    This is NOT guaranteed to be optimal for indivisible (0/1) crates.
    Time: O(n log n) due to sorting; extra space: O(n).
    """
    ordered = sorted(
        crates,
        key=lambda c: (
            -Fraction(c["value"], c["weight"]),
            c["crate_id"]
        )
    )

    total_weight = 0
    total_value = 0
    selected = []

    for crate in ordered:
        if total_weight + crate["weight"] <= capacity:
            total_weight += crate["weight"]
            total_value += crate["value"]
            selected.append(crate["crate_id"])

    return total_value, selected
