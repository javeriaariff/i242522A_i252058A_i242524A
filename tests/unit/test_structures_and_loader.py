import os, random
import pytest
from src.structures import MinHeap, DSU, merge_sort
from src import data_loader as dl
from src.validation import validate_case, validate_data, ValidationError


def test_heap_sorts():
    rng = random.Random(1)
    xs = [(rng.randint(0, 50), i) for i in range(200)]
    h = MinHeap()
    for x in xs:
        h.push(x)
    assert [h.pop() for _ in xs] == sorted(xs)
    with pytest.raises(IndexError):
        h.pop()


def test_dsu():
    d = DSU(5)
    assert d.union(0, 1) and d.union(1, 2) and not d.union(0, 2)
    assert d.find(0) == d.find(2) != d.find(3)


def test_merge_sort_stable_and_counts():
    xs = [(2, "a"), (1, "b"), (2, "c"), (1, "d")]
    st = {"comparisons": 0, "moves": 0}
    assert merge_sort(xs, key=lambda t: t[0], stats=st) == [(1, "b"), (1, "d"), (2, "a"), (2, "c")]
    assert st["comparisons"] > 0 and merge_sort([], key=lambda t: t) == []


def test_synthetic_graph_connected_and_in_range():
    locs, roads = dl.synthetic_graph(200, seed=7)
    from src.decision_modules import module_b as B
    g = B.build_graph(locs, roads)
    assert len(B.bfs(g, 0)["order"]) == 200
    assert all(1 <= r["minutes"] <= 60 for r in roads)
    assert {l["penalty"] for l in locs} <= set(dl.PENALTIES)
    assert dl.synthetic_graph(50, 3) == dl.synthetic_graph(50, 3)   # seeded


def test_pool_crates_renumbers():
    a = {"crates": [{"crate_id": 5, "weight": 1}, {"crate_id": 2, "weight": 2}]}
    b = {"crates": [{"crate_id": 1, "weight": 3}]}
    p = dl.pool_crates([a, b])
    assert [c["crate_id"] for c in p] == [1, 2, 3] and [c["weight"] for c in p] == [2, 1, 3]


def test_missing_file_and_column(tmp_path):
    with pytest.raises(dl.DataError):
        dl.read_table(str(tmp_path), "crates")
    (tmp_path / "crates.csv").write_text("case_id,crate_id\nx,1\n")
    with pytest.raises(dl.DataError):
        dl.read_table(str(tmp_path), "crates")


def test_malformed_number(tmp_path):
    (tmp_path / "waves.csv").write_text("case_id,wave_no,road_no\nx,0,abc\n")
    with pytest.raises(dl.DataError):
        dl.read_table(str(tmp_path), "waves")


def test_validation_catches_problems():
    case = {"case_id": "t", "case": {"capacity": 5, "target_0": 1, "target_1": 9, "target_2": 0},
            "crates": [{"crate_id": 1, "cat": 7, "weight": 0, "value": 1}],
            "locations": [{"loc_id": 0, "type": "D", "penalty": 0}, {"loc_id": 1, "type": "J", "penalty": -1}],
            "roads": [{"road_no": 0, "u": 0, "v": 5, "minutes": 0, "cable": 1}],
            "waves": [{"wave_no": 0, "road_no": 99}]}
    msgs = " | ".join(validate_case(case))
    for part in ("weight must be > 0", "category", "negative penalty", "outside 0..V-1",
                 "minutes must be > 0", "unknown road", "target_1"):
        assert part in msgs
    with pytest.raises(ValidationError):
        validate_data({"t": case})
