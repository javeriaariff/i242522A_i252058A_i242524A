"""Module I: Divide and Conquer algorithms.

Handles:
    sites -> Closest Pair of Points

Also implements:
    Karatsuba multiplication
    Schoolbook multiplication baseline
    Brute-force closest-pair baseline
"""

import math


# ============================================================
# 1. DISTANCE CALCULATION
# ============================================================

def _distance_squared(a, b, metric):

    dx = a[0] - b[0]
    dy = a[1] - b[1]

    if metric == "euclidean":
        return dx * dx + dy * dy

    if metric == "manhattan":
        return abs(dx) + abs(dy)

    raise ValueError(
        "Metric must be euclidean or manhattan."
    )


# ============================================================
# 2. CLOSEST PAIR USING DIVIDE AND CONQUER
# ============================================================

def closest_pair(points, metric="euclidean"):
    """
    Find the closest pair of points using Divide and Conquer.

    Euclidean:
        Time O(n log n)
        Space O(n)

    Manhattan:
        Time O(n log^2 n)
        Space O(n)

    Exact algorithm.
    """

    points = [tuple(p) for p in points]

    if metric not in ("euclidean", "manhattan"):
        raise ValueError(
            "Metric must be euclidean or manhattan."
        )

    if len(points) < 2:

        return {
            "distance": None,
            "pair": None,
            "algorithm": "closest_pair_divide_conquer",
            "exact": True
        }

    indexed = [
        (p[0], p[1], i)
        for i, p in enumerate(points)
    ]

    # Handle duplicate points before the recursion.
    # Their minimum possible distance is zero.
    seen = {}

    for x, y, index in indexed:

        if (x, y) in seen:

            first_index = seen[(x, y)]

            return {
                "distance": 0,
                "pair": (
                    points[first_index],
                    points[index]
                ),
                "indices": (first_index, index),
                "metric": metric,
                "algorithm": "closest_pair_divide_conquer",
                "exact": True
            }

        seen[(x, y)] = index

    # Initial sorting by x coordinate.
    by_x = sorted(indexed)

    def recursive(px):

        n = len(px)

        # Base case: brute force for at most 3 points.
        if n <= 3:

            best_distance = float("inf")
            best_pair = None

            for i in range(n):

                for j in range(i + 1, n):

                    distance = _distance_squared(
                        px[i][:2],
                        px[j][:2],
                        metric
                    )

                    if distance < best_distance:

                        best_distance = distance

                        best_pair = (
                            px[i][2],
                            px[j][2]
                        )

            sorted_y = sorted(
                px,
                key=lambda p: p[1]
            )

            return (
                best_distance,
                best_pair
            ), sorted_y

        # Divide into two halves.
        middle = n // 2

        left = px[:middle]
        right = px[middle:]

        middle_x = px[middle][0]

        (left_distance, left_pair), left_y = recursive(left)

        (right_distance, right_pair), right_y = recursive(right)

        # Select the better result.
        if left_distance <= right_distance:

            best_distance = left_distance
            best_pair = left_pair

        else:

            best_distance = right_distance
            best_pair = right_pair

        # Merge the y-sorted lists.
        merged_y = []

        i = 0
        j = 0

        while i < len(left_y) and j < len(right_y):

            if left_y[i][1] <= right_y[j][1]:

                merged_y.append(left_y[i])
                i += 1

            else:

                merged_y.append(right_y[j])
                j += 1

        merged_y.extend(left_y[i:])
        merged_y.extend(right_y[j:])

        # Check points close to the dividing line.
        if metric == "euclidean":

            delta = math.sqrt(best_distance)

            strip = [
                p for p in merged_y
                if abs(p[0] - middle_x) < delta
            ]

            for i in range(len(strip)):

                for j in range(
                    i + 1,
                    min(i + 8, len(strip))
                ):

                    if strip[j][1] - strip[i][1] >= delta:
                        break

                    distance = _distance_squared(
                        strip[i][:2],
                        strip[j][:2],
                        metric
                    )

                    if distance < best_distance:

                        best_distance = distance

                        best_pair = (
                            strip[i][2],
                            strip[j][2]
                        )

        else:

            # Manhattan strip scanning.
            # Sorting by y allows us to stop once the vertical
            # difference cannot improve the current answer.
            strip = [
                p for p in merged_y
                if abs(p[0] - middle_x) < best_distance
            ]

            for i in range(len(strip)):

                j = i + 1

                while (
                    j < len(strip)
                    and strip[j][1] - strip[i][1] < best_distance
                ):

                    distance = _distance_squared(
                        strip[i][:2],
                        strip[j][:2],
                        metric
                    )

                    if distance < best_distance:

                        best_distance = distance

                        best_pair = (
                            strip[i][2],
                            strip[j][2]
                        )

                    j += 1

        return (
            best_distance,
            best_pair
        ), merged_y

    (best_distance, pair), _ = recursive(by_x)

    if metric == "euclidean":
        final_distance = math.sqrt(best_distance)
        complexity = "O(n log n)"

    else:
        final_distance = best_distance
        complexity = "O(n log^2 n)"

    return {
        "distance": final_distance,
        "pair": (
            points[pair[0]],
            points[pair[1]]
        ),
        "indices": pair,
        "metric": metric,
        "algorithm": "closest_pair_divide_conquer",
        "exact": True,
        "time_complexity": complexity,
        "space_complexity": "O(n)"
    }


# ============================================================
# 3. BRUTE FORCE CLOSEST PAIR
# ============================================================

def closest_pair_bruteforce(points, metric="euclidean"):
    """
    Brute-force closest-pair algorithm.

    Checks every possible pair.

    Time: O(n^2)
    Space: O(1), excluding input and output.

    Used as an exact reference baseline.
    """

    points = [tuple(p) for p in points]

    if metric not in ("euclidean", "manhattan"):
        raise ValueError(
            "Metric must be euclidean or manhattan."
        )

    if len(points) < 2:

        return {
            "distance": None,
            "pair": None,
            "algorithm": "closest_pair_bruteforce",
            "exact": True
        }

    best_distance = float("inf")
    best_pair = None

    n = len(points)

    for i in range(n):

        for j in range(i + 1, n):

            distance = _distance_squared(
                points[i],
                points[j],
                metric
            )

            if distance < best_distance:

                best_distance = distance
                best_pair = (i, j)

    if metric == "euclidean":

        final_distance = math.sqrt(best_distance)

    else:

        final_distance = best_distance

    return {
        "distance": final_distance,
        "pair": (
            points[best_pair[0]],
            points[best_pair[1]]
        ),
        "indices": best_pair,
        "metric": metric,
        "algorithm": "closest_pair_bruteforce",
        "exact": True,
        "time_complexity": "O(n^2)"
    }


# ============================================================
# 4. SCHOOLBOOK MULTIPLICATION
# ============================================================

def schoolbook_multiply(x, y):
    """
    Traditional digit-by-digit integer multiplication.

    This is the baseline for comparing Karatsuba.

    Time: O(d^2)
    Space: O(d)

    where d is the number of digits.
    """

    sign = -1 if (x < 0) ^ (y < 0) else 1

    a = str(abs(int(x)))
    b = str(abs(int(y)))

    result = [0] * (len(a) + len(b))

    for i in range(len(a) - 1, -1, -1):

        for j in range(len(b) - 1, -1, -1):

            product = (
                int(a[i]) * int(b[j])
                + result[i + j + 1]
            )

            result[i + j + 1] = product % 10

            result[i + j] += product // 10

    value = int(
        "".join(map(str, result)).lstrip("0") or "0"
    )

    return sign * value


# ============================================================
# 5. KARATSUBA MULTIPLICATION
# ============================================================

def karatsuba_multiply(x, y, threshold=32):
    """
    Multiply two integers using Karatsuba's algorithm.

    Divide each number into high and low parts.

    Three recursive multiplications are performed:

        z0 = low1 * low2
        z2 = high1 * high2
        z1 = (low1 + high1) * (low2 + high2) - z0 - z2

    Final result:

        z2 * base^2 + z1 * base + z0

    Time:
        O(d^log2(3))

    Recursion depth:
        O(log d)

    Uses schoolbook multiplication for small numbers.
    """

    x = int(x)
    y = int(y)

    if threshold < 1:
        raise ValueError(
            "Threshold must be positive."
        )

    sign = -1 if (x < 0) ^ (y < 0) else 1

    a = abs(x)
    b = abs(y)

    def recursive_multiply(u, v):

        if u == 0 or v == 0:
            return 0

        digits_u = len(str(u))
        digits_v = len(str(v))

        # Base case.
        if max(digits_u, digits_v) <= threshold:

            return schoolbook_multiply(u, v)

        # Divide.
        m = max(digits_u, digits_v) // 2

        base = 10 ** m

        high1, low1 = divmod(u, base)
        high2, low2 = divmod(v, base)

        # Conquer.
        z0 = recursive_multiply(low1, low2)

        z2 = recursive_multiply(high1, high2)

        z1 = recursive_multiply(
            low1 + high1,
            low2 + high2
        ) - z0 - z2

        # Combine.
        return (
            z2 * (base ** 2)
            + z1 * base
            + z0
        )

    return sign * recursive_multiply(a, b)


# ============================================================
# 6. WORKBOOK INPUT ADAPTER
# ============================================================

def solve(data):
    """
    Module I workbook adapter.

    Uses the sites sheet to find the closest pair.

    Expected columns:
        site_no
        x
        y
    """

    rows = sorted(
        data.get("sites", []),
        key=lambda row: row["site_no"]
    )

    if not rows:
        return {}

    points = [
        (row["x"], row["y"])
        for row in rows
    ]

    result = {
        "closest_pair": closest_pair(
            points,
            metric="euclidean"
        )
    }

    # Run brute-force baseline only for small cases.
    if len(points) <= 200:

        baseline = closest_pair_bruteforce(
            points,
            metric="euclidean"
        )

        result["closest_pair"]["bruteforce_reference"] = (
            baseline["distance"]
        )

        result["closest_pair"]["matches_bruteforce"] = (
            result["closest_pair"]["distance"]
            == baseline["distance"]
        )

    return result