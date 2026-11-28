"""Module G: Dynamic Programming algorithms.

Handles:
    pipeline_dims -> Matrix Chain Multiplication
    drum_prices   -> Rod Cutting

Both main algorithms are exact.
"""

from functools import lru_cache


def matrix_chain_order(dimensions):
    """
    Find the minimum scalar multiplication cost.

    dimensions = [p0, p1, ..., pn]

    Matrices:
        A1 = p0 x p1
        A2 = p1 x p2
        ...
        An = p(n-1) x pn

    Time: O(n^3)
    Space: O(n^2)
    """

    p = list(dimensions)

    if len(p) < 2:
        raise ValueError("At least two dimensions are required.")

    if any(not isinstance(x, int) or x <= 0 for x in p):
        raise ValueError("Dimensions must be positive integers.")

    n = len(p) - 1

    cost = [[0] * n for _ in range(n)]
    split = [[None] * n for _ in range(n)]

    for width in range(2, n + 1):

        for i in range(n - width + 1):

            j = i + width - 1
            best = float("inf")

            for k in range(i, j):

                candidate = (
                    cost[i][k]
                    + cost[k + 1][j]
                    + p[i] * p[k + 1] * p[j + 1]
                )

                if candidate < best:
                    best = candidate
                    split[i][j] = k

            cost[i][j] = best

    def build_order(i, j):

        if i == j:
            return f"A{i + 1}"

        k = split[i][j]

        left = build_order(i, k)
        right = build_order(k + 1, j)

        return f"({left} x {right})"

    return {
        "minimum_cost": cost[0][n - 1],
        "parenthesization": build_order(0, n - 1),
        "cost_table": cost,
        "split_table": split,
        "algorithm": "matrix_chain_dp",
        "exact": True,
        "time_complexity": "O(n^3)",
        "space_complexity": "O(n^2)"
    }


def matrix_chain_exhaustive(dimensions):
    """
    Exhaustive reference solution for small instances.

    Useful for verifying the DP answer.

    Time: Exponential.
    """

    p = list(dimensions)
    n = len(p) - 1

    @lru_cache(None)
    def solve(i, j):

        if i == j:
            return 0, f"A{i + 1}"

        candidates = []

        for k in range(i, j):

            left_cost, left_order = solve(i, k)
            right_cost, right_order = solve(k + 1, j)

            total = (
                left_cost
                + right_cost
                + p[i] * p[k + 1] * p[j + 1]
            )

            order = f"({left_order} x {right_order})"

            candidates.append((total, order))

        return min(candidates, key=lambda x: x[0])

    value, order = solve(0, n - 1)

    return {
        "minimum_cost": value,
        "parenthesization": order,
        "algorithm": "matrix_chain_exhaustive",
        "exact": True
    }


def rod_cutting(prices, length=None):
    """
    Find maximum revenue from cutting a rod.

    prices[i-1] = price of a piece of length i.

    Time: O(L^2)
    Space: O(L)
    """

    prices = list(prices)

    if any(not isinstance(x, (int, float)) for x in prices):
        raise ValueError("Prices must be numeric.")

    n = len(prices) if length is None else length

    if not isinstance(n, int) or n < 0:
        raise ValueError("Rod length must be non-negative.")

    if n > len(prices):
        raise ValueError("Missing price for a possible piece length.")

    revenue = [0] * (n + 1)
    first_cut = [0] * (n + 1)

    for size in range(1, n + 1):

        best = float("-inf")

        for piece in range(1, size + 1):

            candidate = (
                prices[piece - 1]
                + revenue[size - piece]
            )

            if candidate > best:
                best = candidate
                first_cut[size] = piece

        revenue[size] = best

    cuts = []
    remaining = n

    while remaining > 0:

        piece = first_cut[remaining]

        cuts.append(piece)
        remaining -= piece

    return {
        "maximum_revenue": revenue[n],
        "cuts": cuts,
        "revenue_table": revenue,
        "algorithm": "rod_cutting_dp",
        "exact": True,
        "time_complexity": "O(L^2)",
        "space_complexity": "O(L)"
    }


def rod_cutting_exhaustive(prices, length=None):
    """
    Exhaustive reference solution for small rod lengths.
    """

    prices = list(prices)
    n = len(prices) if length is None else length

    if n < 0 or n > len(prices):
        raise ValueError("Invalid rod length.")

    @lru_cache(None)
    def solve(remaining):

        if remaining == 0:
            return 0, ()

        best = (float("-inf"), ())

        for piece in range(1, remaining + 1):

            value, cuts = solve(remaining - piece)

            candidate = (
                prices[piece - 1] + value,
                (piece,) + cuts
            )

            if candidate[0] > best[0]:
                best = candidate

        return best

    value, cuts = solve(n)

    return {
        "maximum_revenue": value,
        "cuts": list(cuts),
        "algorithm": "rod_cutting_exhaustive",
        "exact": True
    }


def solve(data):
    """
    Workbook adapter for Module G.

    Expected:
        pipeline_dims:
            idx, dim

        drum_prices:
            length, price
    """

    result = {}

    dimensions = [
        row["dim"]
        for row in sorted(
            data.get("pipeline_dims", []),
            key=lambda row: row["idx"]
        )
    ]

    prices = [
        row["price"]
        for row in sorted(
            data.get("drum_prices", []),
            key=lambda row: row["length"]
        )
    ]

    if dimensions:
        result["pipeline_dims"] = matrix_chain_order(dimensions)

    if prices:
        result["drum_prices"] = rod_cutting(prices)

    claims = data.get("claims", [])

    if isinstance(claims, dict):
        claim = claims
    else:
        claim = claims[0] if claims else {}

    if "drum_prices" in result and claim.get("drum_opt") is not None:

        result["drum_prices"]["reference_claim"] = claim["drum_opt"]

        result["drum_prices"]["matches_reference"] = (
            result["drum_prices"]["maximum_revenue"]
            == claim["drum_opt"]
        )

    return result