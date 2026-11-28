from src.decision_modules import module_f as F
from invariants import check_tree


def roads(*es):
    return [{"road_no": i, "u": u, "v": v, "minutes": 1, "cable": c} for i, (u, v, c) in enumerate(es)]


def test_triangle():
    rs = roads((0, 1, 5), (1, 2, 3), (0, 2, 4))
    k, p = F.kruskal([0, 1, 2], rs), F.prim([0, 1, 2], rs)
    assert k["total_cable"] == p["total_cable"] == 7
    assert k["roads"] == p["roads"] == [1, 2]
    check_tree([0, 1, 2], rs, k)


def test_equal_cable_same_tree_both_algorithms():
    rs = roads((0, 1, 2), (1, 2, 2), (0, 2, 2), (2, 3, 2), (1, 3, 2))
    k, p = F.kruskal(range(4), rs), F.prim(range(4), rs)
    assert k["roads"] == p["roads"]               # unique under (cable, road_no)


def test_single_node_and_empty():
    assert F.kruskal([0], [])["total_cable"] == 0 and F.kruskal([0], [])["status"] == "OK"
    assert F.kruskal([], [])["status"] == "EMPTY" and F.prim([], [])["status"] == "EMPTY"


def test_blocked_road_forces_detour_or_forest():
    rs = roads((0, 1, 1), (1, 2, 1), (0, 2, 9))
    assert F.kruskal(range(3), rs, blocked={1})["total_cable"] == 10
    f = F.kruskal(range(3), rs, blocked={1, 2})
    assert f["status"] == "FOREST" and f["components"] == 2
    p = F.prim(range(3), rs, blocked={1, 2})
    assert p["status"] == "FOREST" and p["components"] == 2


def test_only_requested_nodes_are_spanned():
    rs = roads((0, 1, 1), (1, 2, 1), (2, 3, 1))
    r = F.kruskal([0, 1], rs)
    assert r["roads"] == [0] and r["n_nodes"] == 2


def test_self_loop_and_duplicates_ignored():
    rs = roads((0, 0, 1), (0, 1, 5), (0, 1, 3))
    r = F.kruskal([0, 1], rs)
    assert r["total_cable"] == 3


def test_unknown_algorithm_and_prim_start():
    import pytest
    with pytest.raises(ValueError):
        F.solve([0], [], algorithm="x")
    with pytest.raises(ValueError):
        F.prim([0, 1], roads((0, 1, 1)), start=9)
