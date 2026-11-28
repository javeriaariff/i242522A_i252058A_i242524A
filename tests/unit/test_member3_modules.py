"""Unit tests for Member 3: Modules G, H and I."""

from src.decision_modules import module_g, module_h, module_i


# ============================================================
# MODULE G: DYNAMIC PROGRAMMING
# ============================================================

def test_matrix_chain_dp():
    dimensions = [10, 30, 5, 60]

    result = module_g.matrix_chain_order(dimensions)

    assert result["minimum_cost"] == 4500
    assert result["exact"] is True


def test_matrix_chain_against_exhaustive():
    dimensions = [5, 10, 3, 12, 5]

    dp_result = module_g.matrix_chain_order(dimensions)
    brute_result = module_g.matrix_chain_exhaustive(dimensions)

    assert dp_result["minimum_cost"] == brute_result["minimum_cost"]


def test_rod_cutting_dp():
    prices = [1, 5, 8, 9, 10, 17, 17, 20]

    result = module_g.rod_cutting(prices)

    assert result["maximum_revenue"] == 22
    assert sum(result["cuts"]) == 8


def test_rod_cutting_against_exhaustive():
    prices = [2, 5, 7, 8, 10]

    dp_result = module_g.rod_cutting(prices)
    brute_result = module_g.rod_cutting_exhaustive(prices)

    assert dp_result["maximum_revenue"] == brute_result["maximum_revenue"]


# ============================================================
# MODULE H: DPLL, SUBSET SUM, TSP, VERTEX COVER
# ============================================================

def test_dpll_satisfiable():
    clauses = [
        (1, 2, 3),
        (-1, 2, 3),
        (1, -2, 3),
        (1, 2, -3)
    ]

    result = module_h.dpll_3sat(clauses)

    assert result["satisfiable"] is True
    assert result["exact"] is True


def test_dpll_unsatisfiable():
    # These four clauses cannot all be satisfied.
    clauses = [
        (1, 2, 3),
        (1, 2, -3),
        (1, -2, 3),
        (1, -2, -3),
        (-1, 2, 3),
        (-1, 2, -3),
        (-1, -2, 3),
        (-1, -2, -3)
    ]

    result = module_h.dpll_3sat(clauses)

    assert result["satisfiable"] is False


def test_subset_sum_dp():
    values = [3, 34, 4, 12, 5, 2]

    result = module_h.subset_sum(values, 9)

    assert result["found"] is True
    assert result["sum"] == 9
    assert sum(result["subset"]) == 9


def test_subset_sum_against_exhaustive():
    values = [3, 7, 2, 8, 4]
    target = 11

    dp_result = module_h.subset_sum(values, target)
    brute_result = module_h.subset_sum_exhaustive(values, target)

    assert dp_result["found"] == brute_result["found"]

    if dp_result["found"]:
        assert dp_result["sum"] == brute_result["sum"]


def test_tsp_held_karp():
    points = [
        (0, 0),
        (0, 1),
        (1, 1),
        (1, 0)
    ]

    result = module_h.tsp_held_karp(points)

    assert result["length"] == 4
    assert result["exact"] is True


def test_tsp_held_karp_against_bruteforce():
    points = [
        (0, 0),
        (2, 0),
        (2, 2),
        (0, 2),
        (1, 1)
    ]

    exact = module_h.tsp_held_karp(points)
    brute = module_h.tsp_bruteforce(points)

    assert exact["length"] == brute["length"]


def test_tsp_heuristic():
    points = [
        (0, 0),
        (0, 1),
        (1, 1),
        (1, 0)
    ]

    nn = module_h.tsp_nearest_neighbour(points)
    improved = module_h.tsp_two_opt(points)

    assert nn["exact"] is False
    assert improved["exact"] is False
    assert improved["length"] <= nn["length"]


def test_vertex_cover():
    edges = [
        (0, 1),
        (1, 2),
        (0, 2)
    ]

    result = module_h.minimum_vertex_cover(
        num_vertices=3,
        edges=edges
    )

    assert result["found"] is True
    assert result["size"] == 2

    cover = set(result["cover"])

    assert all(
        u in cover or v in cover
        for u, v in edges
    )


def test_vertex_cover_against_exhaustive():
    edges = [
        (0, 1),
        (1, 2),
        (2, 3),
        (0, 3)
    ]

    exact = module_h.minimum_vertex_cover(4, edges)
    brute = module_h.vertex_cover_exhaustive(4, edges)

    assert exact["size"] == brute["size"]


# ============================================================
# MODULE I: CLOSEST PAIR AND KARATSUBA
# ============================================================

def test_closest_pair():
    points = [
        (0, 0),
        (5, 5),
        (1, 1),
        (10, 10)
    ]

    result = module_i.closest_pair(points)

    assert abs(result["distance"] - 2 ** 0.5) < 1e-9
    assert result["exact"] is True


def test_closest_pair_against_bruteforce():
    points = [
        (1, 5),
        (4, 2),
        (7, 8),
        (3, 3),
        (9, 1)
    ]

    divide_conquer = module_i.closest_pair(points)
    brute = module_i.closest_pair_bruteforce(points)

    assert abs(
        divide_conquer["distance"] - brute["distance"]
    ) < 1e-9


def test_karatsuba():
    x = 123456789
    y = 987654321

    result = module_i.karatsuba_multiply(x, y)

    assert result == x * y


def test_karatsuba_negative_numbers():
    assert module_i.karatsuba_multiply(-12345, 6789) == -12345 * 6789
    assert module_i.karatsuba_multiply(-12345, -6789) == 12345 * 6789


def test_karatsuba_against_schoolbook():
    x = 987654321012345
    y = 123456789098765

    karatsuba = module_i.karatsuba_multiply(x, y)
    schoolbook = module_i.schoolbook_multiply(x, y)

    assert karatsuba == schoolbook