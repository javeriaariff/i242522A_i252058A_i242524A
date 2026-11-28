"""Module H: Exact algorithms and TSP heuristics.

Handles:
    safety_rules -> 3-SAT using DPLL
    rations      -> Subset Sum
    sites        -> Travelling Salesman Problem
    sensor_edges -> Vertex Cover

Exact algorithms:
    DPLL
    Subset Sum
    Held-Karp
    Vertex Cover branching

Heuristics:
    Nearest Neighbour
    2-opt
"""

from itertools import combinations, permutations


# ============================================================
# 1. 3-SAT USING DPLL AND UNIT PROPAGATION
# ============================================================

def _normalise_clauses(clauses):

    result = []

    for clause in clauses:

        clause = tuple(int(x) for x in clause)

        if len(clause) != 3 or any(x == 0 for x in clause):
            raise ValueError(
                "Each 3-SAT clause must contain three nonzero literals."
            )

        if len({abs(x) for x in clause}) != 3:
            raise ValueError(
                "Each clause must use three distinct variables."
            )

        result.append(clause)

    return result


def dpll_3sat(clauses, num_variables=None):
    """
    Solve 3-SAT using the DPLL algorithm.

    Positive literal  = variable is True.
    Negative literal  = variable is False.

    Example:
        (1, -2, 3)

    means:
        x1 OR NOT x2 OR x3

    Uses:
        Unit propagation
        Recursive branching
        Backtracking

    Exact algorithm.

    Worst-case time: O(2^n * m)
    Space: O(n + m)
    """

    clauses = _normalise_clauses(clauses)

    largest_variable = max(
        (abs(x) for clause in clauses for x in clause),
        default=0
    )

    n = num_variables if num_variables is not None else largest_variable

    if n < largest_variable:
        raise ValueError("num_variables is smaller than a literal variable.")

    def propagate(formula, assignment):

        formula = list(formula)

        while True:

            unit = None
            reduced = []

            for clause in formula:

                # Clause is already satisfied.
                satisfied = any(
                    (lit > 0 and assignment.get(abs(lit)) is True)
                    or
                    (lit < 0 and assignment.get(abs(lit)) is False)
                    for lit in clause
                )

                if satisfied:
                    continue

                # Remove assigned variables from the clause.
                remaining = [
                    lit for lit in clause
                    if abs(lit) not in assignment
                ]

                # Empty clause means contradiction.
                if not remaining:
                    return None, None

                # Unit clause forces an assignment.
                if len(remaining) == 1:
                    unit = remaining[0]
                    break

                reduced.append(tuple(remaining))

            if unit is None:
                return reduced, assignment

            variable = abs(unit)
            value = unit > 0

            if variable in assignment and assignment[variable] != value:
                return None, None

            assignment[variable] = value

    def search(formula, assignment):

        formula, assignment = propagate(
            formula,
            dict(assignment)
        )

        if formula is None:
            return None

        # All clauses satisfied.
        if not formula:
            return assignment

        # Choose the most frequently occurring variable.
        frequency = {}

        for clause in formula:

            for literal in clause:

                variable = abs(literal)

                frequency[variable] = (
                    frequency.get(variable, 0) + 1
                )

        variable = max(
            frequency,
            key=lambda v: (frequency[v], -v)
        )

        # Try True, then False.
        for value in (True, False):

            new_assignment = {
                **assignment,
                variable: value
            }

            answer = search(
                formula,
                new_assignment
            )

            if answer is not None:
                return answer

        return None

    assignment = search(clauses, {})

    if assignment is None:

        return {
            "satisfiable": False,
            "assignment": None,
            "algorithm": "dpll_3sat",
            "exact": True,
            "worst_case_time": "O(2^n * m)",
            "space_complexity": "O(n + m)"
        }

    complete_assignment = {
        variable: assignment.get(variable, False)
        for variable in range(1, n + 1)
    }

    return {
        "satisfiable": True,
        "assignment": complete_assignment,
        "algorithm": "dpll_3sat",
        "exact": True,
        "worst_case_time": "O(2^n * m)",
        "space_complexity": "O(n + m)"
    }


# ============================================================
# 2. SUBSET SUM
# ============================================================

def subset_sum(values, target, dp_limit=2_000_000):
    """
    Find a subset whose sum equals target.

    Uses:
        Dynamic Programming for smaller targets.
        Meet-in-the-Middle for larger targets.

    Returns selected input indices.

    Both methods are exact.

    DP:
        Time O(n * target)
        Space O(target)

    Meet-in-the-Middle:
        Time O(2^(n/2))
        Space O(2^(n/2))
    """

    values = list(values)

    if target < 0 or any(
        not isinstance(x, int) or x < 0
        for x in values
    ):
        raise ValueError(
            "Subset Sum requires nonnegative integer values and target."
        )

    if target == 0:

        return {
            "found": True,
            "indices": [],
            "subset": [],
            "sum": 0,
            "algorithm": "subset_sum_dp",
            "exact": True
        }

    # ---------------- DP APPROACH ----------------

    if target <= dp_limit:

        reachable = {0: None}

        for i, value in enumerate(values):

            old_sums = list(reachable.keys())[::-1]

            for old_sum in old_sums:

                new_sum = old_sum + value

                if (
                    new_sum <= target
                    and new_sum not in reachable
                ):

                    reachable[new_sum] = (
                        old_sum,
                        i
                    )

            if target in reachable:
                break

        algorithm = "subset_sum_dp"

        if target not in reachable:

            return {
                "found": False,
                "indices": [],
                "subset": [],
                "sum": None,
                "algorithm": algorithm,
                "exact": True,
                "time_complexity": "O(n * target)",
                "space_complexity": "O(target)"
            }

        indices = []
        current = target

        while current > 0:

            previous, index = reachable[current]

            indices.append(index)
            current = previous

        indices.reverse()

    # ---------------- MEET IN THE MIDDLE ----------------

    else:

        middle = len(values) // 2

        def generate_sums(part):

            result = [(0, 0)]

            for i, value in enumerate(part):

                new_entries = [
                    (total + value, mask | (1 << i))
                    for total, mask in result
                ]

                result += new_entries

            return result

        left = generate_sums(values[:middle])
        right = generate_sums(values[middle:])

        right_lookup = {}

        for total, mask in right:

            if total <= target:
                right_lookup.setdefault(total, mask)

        match = None

        for total, mask in left:

            required = target - total

            if required in right_lookup:

                match = (
                    mask,
                    right_lookup[required]
                )

                break

        algorithm = "subset_sum_meet_in_the_middle"

        if match is None:

            return {
                "found": False,
                "indices": [],
                "subset": [],
                "sum": None,
                "algorithm": algorithm,
                "exact": True,
                "time_complexity": "O(2^(n/2))",
                "space_complexity": "O(2^(n/2))"
            }

        left_mask, right_mask = match

        indices = [
            i for i in range(middle)
            if left_mask & (1 << i)
        ]

        indices += [
            middle + i
            for i in range(len(values) - middle)
            if right_mask & (1 << i)
        ]

    return {
        "found": True,
        "indices": indices,
        "subset": [values[i] for i in indices],
        "sum": sum(values[i] for i in indices),
        "algorithm": algorithm,
        "exact": True
    }


def subset_sum_exhaustive(values, target):
    """
    Brute-force reference implementation.

    Only suitable for small arrays.
    """

    values = list(values)

    for size in range(len(values) + 1):

        for indices in combinations(range(len(values)), size):

            if sum(values[i] for i in indices) == target:

                return {
                    "found": True,
                    "indices": list(indices),
                    "subset": [values[i] for i in indices],
                    "sum": target,
                    "exact": True
                }

    return {
        "found": False,
        "indices": [],
        "subset": [],
        "sum": None,
        "exact": True
    }


# ============================================================
# 3. TRAVELLING SALESMAN PROBLEM
# ============================================================

def _manhattan(a, b):

    return (
        abs(a[0] - b[0])
        + abs(a[1] - b[1])
    )


def tsp_length(points, tour):
    """
    Calculate total Manhattan tour length.

    Includes the return edge to the starting city.
    """

    if not tour:
        return 0

    total = 0

    for i in range(len(tour)):

        current = tour[i]
        next_city = tour[(i + 1) % len(tour)]

        total += _manhattan(
            points[current],
            points[next_city]
        )

    return total


def tsp_held_karp(points, max_vertices=20):
    """
    Exact TSP using Held-Karp Dynamic Programming.

    Vertex 0 is the starting vertex.

    Time: O(n^2 * 2^n)
    Space: O(n * 2^n)

    Exponential memory usage means this should only be used
    for small instances.
    """

    points = [tuple(p) for p in points]

    n = len(points)

    if n == 0:

        return {
            "length": 0,
            "tour": [],
            "algorithm": "held_karp",
            "exact": True
        }

    if n == 1:

        return {
            "length": 0,
            "tour": [0],
            "algorithm": "held_karp",
            "exact": True
        }

    if n > max_vertices:

        raise ValueError(
            f"Held-Karp is limited to {max_vertices} vertices. "
            "Use Nearest Neighbour or 2-opt for larger instances."
        )

    # dp[(mask, j)] = (cost, predecessor)
    dp = {}

    for j in range(1, n):

        mask = 1 << (j - 1)

        dp[(mask, j)] = (
            _manhattan(points[0], points[j]),
            0
        )

    for size in range(2, n):

        for subset in combinations(range(1, n), size):

            mask = sum(
                1 << (v - 1)
                for v in subset
            )

            for j in subset:

                previous_mask = (
                    mask ^ (1 << (j - 1))
                )

                best = min(
                    (
                        dp[(previous_mask, k)][0]
                        + _manhattan(points[k], points[j]),
                        k
                    )
                    for k in subset
                    if k != j
                )

                dp[(mask, j)] = best

    full_mask = (1 << (n - 1)) - 1

    best_cost, last = min(
        (
            dp[(full_mask, j)][0]
            + _manhattan(points[j], points[0]),
            j
        )
        for j in range(1, n)
    )

    # Reconstruct the tour.
    tour = [last]
    mask = full_mask

    while mask:

        cost, previous = dp[(mask, tour[-1])]

        mask ^= 1 << (tour[-1] - 1)

        if previous == 0:
            break

        tour.append(previous)

    tour.reverse()
    tour = [0] + tour

    return {
        "length": best_cost,
        "tour": tour,
        "algorithm": "held_karp",
        "exact": True,
        "time_complexity": "O(n^2 * 2^n)",
        "space_complexity": "O(n * 2^n)"
    }


def tsp_bruteforce(points):
    """
    Exhaustive TSP reference solution.

    Only suitable for very small instances.
    """

    points = [tuple(p) for p in points]

    n = len(points)

    if n <= 1:

        return {
            "length": 0,
            "tour": list(range(n)),
            "algorithm": "tsp_bruteforce",
            "exact": True
        }

    best_cost = float("inf")
    best_tour = None

    for permutation in permutations(range(1, n)):

        tour = [0] + list(permutation)

        cost = tsp_length(points, tour)

        if cost < best_cost:

            best_cost = cost
            best_tour = tour

    return {
        "length": best_cost,
        "tour": best_tour,
        "algorithm": "tsp_bruteforce",
        "exact": True
    }


def tsp_nearest_neighbour(points):
    """
    Nearest Neighbour TSP heuristic.

    NOT guaranteed to find the optimal tour.
    """

    points = [tuple(p) for p in points]

    if not points:
        tour = []

    else:

        tour = [0]
        remaining = set(range(1, len(points)))

        while remaining:

            current = tour[-1]

            next_city = min(
                remaining,
                key=lambda j: (
                    _manhattan(points[current], points[j]),
                    j
                )
            )

            tour.append(next_city)
            remaining.remove(next_city)

    return {
        "length": tsp_length(points, tour),
        "tour": tour,
        "algorithm": "nearest_neighbour_heuristic",
        "exact": False
    }


def tsp_two_opt(points, initial_tour=None):
    """
    Improve a TSP tour using 2-opt.

    Starts with Nearest Neighbour unless a starting tour is supplied.

    This is a heuristic, not an exact algorithm.
    """

    points = [tuple(p) for p in points]

    if not points:

        return {
            "length": 0,
            "tour": [],
            "algorithm": "nearest_neighbour_plus_2opt",
            "exact": False
        }

    if initial_tour is None:

        tour = tsp_nearest_neighbour(points)["tour"]

    else:

        tour = list(initial_tour)

    if sorted(tour) != list(range(len(points))):

        raise ValueError(
            "initial_tour must contain every point exactly once."
        )

    improved = True

    while improved:

        improved = False
        n = len(tour)

        for i in range(1, n - 1):

            for j in range(i + 1, n):

                a = tour[i - 1]
                b = tour[i]

                c = tour[j]
                d = tour[(j + 1) % n]

                old_distance = (
                    _manhattan(points[a], points[b])
                    + _manhattan(points[c], points[d])
                )

                new_distance = (
                    _manhattan(points[a], points[c])
                    + _manhattan(points[b], points[d])
                )

                if new_distance < old_distance:

                    tour[i:j + 1] = reversed(
                        tour[i:j + 1]
                    )

                    improved = True

    return {
        "length": tsp_length(points, tour),
        "tour": tour,
        "algorithm": "nearest_neighbour_plus_2opt",
        "exact": False
    }


# ============================================================
# 4. VERTEX COVER USING PARAMETERISED BRANCHING
# ============================================================

def minimum_vertex_cover(num_vertices, edges, parameter=None):
    """
    Find a minimum Vertex Cover using branching.

    A vertex cover is a set of vertices that touches every edge.

    If parameter k is supplied:
        Decide whether a cover of size <= k exists.

    If k is not supplied:
        Find the minimum cover by testing k = 0, 1, 2, ...

    Exact algorithm.

    Parameterised running time:
        O(2^k * (n + m))
    """

    n = int(num_vertices)

    if n < 0:
        raise ValueError("Number of vertices cannot be negative.")

    edge_set = set()

    for u, v in edges:

        u = int(u)
        v = int(v)

        if not (0 <= u < n and 0 <= v < n):
            raise ValueError("Invalid vertex index.")

        if u == v:
            raise ValueError("Self-loops are not supported.")

        edge_set.add(tuple(sorted((u, v))))

    edge_list = sorted(edge_set)

    def decide(k):

        def branch(remaining_edges, chosen):

            if not remaining_edges:
                return chosen

            if len(chosen) > k:
                return None

            # Choose an uncovered edge.
            u, v = remaining_edges[0]

            # Every valid cover must contain u or v.
            for vertex in (u, v):

                new_edges = [
                    edge
                    for edge in remaining_edges
                    if vertex not in edge
                ]

                answer = branch(
                    new_edges,
                    chosen + (vertex,)
                )

                if answer is not None:
                    return answer

            return None

        return branch(edge_list, tuple())

    if parameter is not None:

        if parameter < 0:
            raise ValueError("Parameter cannot be negative.")

        cover = decide(parameter)

        return {
            "found": cover is not None,
            "cover": sorted(cover or ()),
            "size": len(cover) if cover is not None else None,
            "algorithm": "vertex_cover_parameterised_branching",
            "exact": True,
            "time_complexity": "O(2^k * (n + m))"
        }

    for k in range(n + 1):

        cover = decide(k)

        if cover is not None:

            return {
                "found": True,
                "cover": sorted(cover),
                "size": len(cover),
                "algorithm": "vertex_cover_parameterised_branching",
                "exact": True,
                "time_complexity": "O(2^k * (n + m))"
            }

    return {
        "found": False,
        "cover": [],
        "size": None,
        "algorithm": "vertex_cover_parameterised_branching",
        "exact": True
    }


def vertex_cover_exhaustive(num_vertices, edges):
    """
    Exhaustive reference implementation for small graphs.
    """

    n = num_vertices
    edge_list = list(edges)

    for size in range(n + 1):

        for candidate in combinations(range(n), size):

            chosen = set(candidate)

            if all(
                u in chosen or v in chosen
                for u, v in edge_list
            ):

                return {
                    "cover": list(candidate),
                    "size": size,
                    "exact": True
                }

    return {
        "cover": [],
        "size": None,
        "exact": True
    }


# ============================================================
# 5. WORKBOOK INPUT ADAPTER
# ============================================================

def _first_row(value):

    if isinstance(value, dict):
        return value

    if isinstance(value, list) and value:
        return value[0]

    return {}


def solve(data):
    """
    Solve all Module H problems from workbook data.

    Expected input fields:
        safety_rules
        safety_planted
        safety_vars
        rations
        rations_target
        sites
        tour
        sensor_edges
        sensor_cover
        sensor_nodes
        sensor_k
        claims

    Reference sheets are used for validation only.
    """

    output = {}

    case = _first_row(
        data.get("case", data.get("cases", {}))
    )

    claims = _first_row(data.get("claims", {}))

    # ---------------- 3-SAT ----------------

    rules = sorted(
        data.get("safety_rules", []),
        key=lambda row: row.get("rule_no", 0)
    )

    if rules:

        clauses = [
            (
                row["lit_1"],
                row["lit_2"],
                row["lit_3"]
            )
            for row in rules
        ]

        num_variables = data.get(
            "safety_vars",
            case.get("safety_vars")
        )

        sat_result = dpll_3sat(
            clauses,
            num_variables
        )

        planted_rows = data.get("safety_planted", [])

        if planted_rows and sat_result["satisfiable"]:

            planted = {
                int(row["switch"]): bool(row["value"])
                for row in planted_rows
            }

            sat_result["planted_assignment_satisfies"] = all(
                any(
                    (literal > 0)
                    == planted.get(abs(literal), False)
                    for literal in clause
                )
                for clause in clauses
            )

        output["safety_rules"] = sat_result

    # ---------------- SUBSET SUM ----------------

    ration_rows = sorted(
        data.get("rations", []),
        key=lambda row: row["item"]
    )

    if ration_rows:

        target = data.get(
            "rations_target",
            case.get("rations_target")
        )

        if target is None:
            raise ValueError(
                "rations_target is required in case metadata."
            )

        values = [
            row["value"]
            for row in ration_rows
        ]

        result = subset_sum(values, target)

        planted_sum = sum(
            row["value"]
            for row in ration_rows
            if row.get("planted", 0)
        )

        result["planted_reference_sum"] = planted_sum

        result["planted_reference_matches_target"] = (
            planted_sum == target
        )

        output["rations"] = result

    # ---------------- TSP ----------------

    site_rows = sorted(
        data.get("sites", []),
        key=lambda row: row["site_no"]
    )

    if site_rows:

        points = [
            (row["x"], row["y"])
            for row in site_rows
        ]

        # Held-Karp is used for small cases.
        exact = (
            tsp_held_karp(points, max_vertices=16)
            if len(points) <= 16
            else None
        )

        # Use 2-opt for moderate cases, NN for larger cases.
        heuristic = (
            tsp_two_opt(points)
            if len(points) <= 100
            else tsp_nearest_neighbour(points)
        )

        tour_result = {
            "exact": exact,
            "heuristic": heuristic,
            "note": (
                "Exact result omitted above 16 sites. "
                "Heuristic results are not guaranteed optimal."
            )
        }

        planted_tour_rows = sorted(
            data.get("tour", []),
            key=lambda row: row["step"]
        )

        if planted_tour_rows:

            planted_order = [
                row["site_no"]
                for row in planted_tour_rows
            ]

            reference_length = tsp_length(
                points,
                planted_order
            )

            tour_result["planted_reference"] = {
                "tour": planted_order,
                "length": reference_length,
                "heuristic_no_worse_than_reference": (
                    heuristic["length"] <= reference_length
                )
            }

        if claims.get("tour_opt") is not None and exact is not None:

            tour_result["reference_claim"] = claims["tour_opt"]

            tour_result["matches_reference_claim"] = (
                exact["length"] == claims["tour_opt"]
            )

        output["tour"] = tour_result

    # ---------------- VERTEX COVER ----------------

    edges = [
        (row["u"], row["v"])
        for row in data.get("sensor_edges", [])
    ]

    sensor_nodes = data.get(
        "sensor_nodes",
        case.get("sensor_nodes")
    )

    if sensor_nodes is not None:

        upper = data.get(
            "sensor_k",
            case.get("sensor_k")
        )

        cover_result = None

        # Search from zero up to the known planted-cover size.
        if upper is not None:

            for k in range(int(upper) + 1):

                candidate = minimum_vertex_cover(
                    sensor_nodes,
                    edges,
                    parameter=k
                )

                if candidate["found"]:
                    cover_result = candidate
                    break

        if cover_result is None:

            cover_result = minimum_vertex_cover(
                sensor_nodes,
                edges
            )

        reference_rows = data.get("sensor_cover", [])

        if reference_rows:

            reference_cover = sorted({
                int(row["node"])
                for row in reference_rows
            })

            valid = all(
                u in reference_cover or v in reference_cover
                for u, v in edges
            )

            cover_result["planted_reference"] = reference_cover
            cover_result["planted_reference_valid"] = valid

        if claims.get("cover_min") is not None:

            cover_result["reference_claim"] = claims["cover_min"]

            cover_result["matches_reference_claim"] = (
                cover_result["size"] == claims["cover_min"]
            )

        output["sensor_cover"] = cover_result

    return output