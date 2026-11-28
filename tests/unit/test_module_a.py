import pytest
from src.decision_modules import module_a as A
from invariants import check_load
from ref_impl import ref_knapsack


def crates(*wv):
    return [{"crate_id": i + 1, "cat": 0, "weight": w, "value": v} for i, (w, v) in enumerate(wv)]


def test_simple_optimum():
    cs = crates((5, 10), (4, 40), (6, 30), (3, 50))
    r = A.knapsack_dp(cs, 10)
    assert r["total_value"] == 90 and r["selected"] == [2, 4]
    check_load(cs, 10, r)


def test_greedy_trap_ratio_is_suboptimal():
    cs = crates((11, 100), (10, 90), (10, 90))       # trap 47 shape
    assert A.knapsack_dp(cs, 20)["total_value"] == 180
    g = A.greedy_ratio(cs, 20)
    assert g["total_value"] == 100
    check_load(cs, 20, g)


def test_boundary_exact_capacity():
    cs = crates((7, 5))
    assert A.knapsack_dp(cs, 7)["selected"] == [1]
    assert A.knapsack_dp(cs, 6)["selected"] == []


def test_empty_and_zero_capacity():
    assert A.knapsack_dp([], 10)["total_value"] == 0
    r = A.knapsack_dp(crates((3, 3)), 0)
    assert r["selected"] == [] and r["status"] == "NOTHING_FITS"
    assert A.greedy_ratio(crates((3, 3)), 0)["selected"] == []


def test_nothing_fits_is_reported_not_faked():
    r = A.solve(crates((50, 99)), 10)
    assert r["status"] == "NOTHING_FITS" and r["total_value"] == 0


def test_ratio_is_exact_not_float():
    # 1/3 vs 333333333333333333/999999999999999999: exactly equal -> tie by id
    cs = [{"crate_id": 2, "cat": 0, "weight": 999999999999999999, "value": 333333333333333333},
          {"crate_id": 1, "cat": 0, "weight": 3, "value": 1}]
    g = A.greedy_ratio(cs, 3)
    assert g["selected"] == [1]


def test_tie_break_by_crate_id():
    cs = crates((2, 4), (2, 4), (2, 4))
    g = A.greedy_ratio(cs, 4)
    assert g["selected"] == [1, 2]


def test_deterministic():
    cs = crates((2, 4), (2, 4), (2, 4), (3, 6))
    assert A.knapsack_dp(cs, 4) == A.knapsack_dp(cs, 4)


@pytest.mark.parametrize("cap", [-1, 2.5, "x"])
def test_bad_capacity(cap):
    with pytest.raises(ValueError):
        A.knapsack_dp(crates((1, 1)), cap)


def test_bad_crates():
    with pytest.raises(ValueError):
        A.knapsack_dp(crates((0, 5)), 5)
    with pytest.raises(ValueError):
        A.knapsack_dp(crates((1, -5)), 5)
    with pytest.raises(ValueError):
        A.knapsack_dp([{"crate_id": 1, "cat": 0, "weight": 1, "value": 1}] * 2, 5)
    with pytest.raises(ValueError):
        A.solve(crates((1, 1)), 5, "magic")


def test_day_values_calendar():
    cs = [{"crate_id": i, "cat": i, "weight": 1, "value": 7} for i in range(5)]
    v = lambda day: [c["value"] for c in A.apply_day_values(cs, day)]
    assert v(1) == [7] * 5
    assert v(2) == [7, 7, 7, 14, 7]            # tools (cat 3) x2
    assert v(3) == [14, 7, 7, 7, 7]            # food (cat 0) x2
    assert v(5) == [7, 7, 21, 7, 7]            # medicine (cat 2) x3
    assert v(4) == v(6) == [7] * 5
    assert cs[3]["value"] == 7                  # input untouched
    # re-applying a different day starts from the base value again
    again = A.apply_day_values(A.apply_day_values(cs, 2), 3)
    assert [c["value"] for c in again] == [14, 7, 7, 7, 7]


def test_random_against_reference():
    import random
    rng = random.Random(53)
    for _ in range(60):
        n = rng.randint(0, 10)
        cs = [{"crate_id": i + 1, "cat": 0, "weight": rng.randint(1, 9), "value": rng.randint(0, 40)} for i in range(n)]
        cap = rng.randint(0, 30)
        r = A.knapsack_dp(cs, cap)
        check_load(cs, cap, r)
        assert r["total_value"] == ref_knapsack(cs, cap)
        g = A.greedy_ratio(cs, cap)
        check_load(cs, cap, g)
        assert g["total_value"] <= r["total_value"]
