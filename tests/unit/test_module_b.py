import pytest
from src.decision_modules import module_b as B
from invariants import check_route


def mk(V, edges, pens=None):
    locs = [{"loc_id": i, "type": "J", "penalty": (pens or {}).get(i, 0)} for i in range(V)]
    roads = [{"road_no": i, "u": u, "v": v, "minutes": m, "cable": 1} for i, (u, v, m) in enumerate(edges)]
    return locs, roads


def test_cost_uses_destination_penalty_directed():
    locs, roads = mk(2, [(0, 1, 10)], {0: 5, 1: 3})
    g = B.build_graph(locs, roads)
    assert B.solve(g, 0, 1)["cost"] == 13           # 10 + penalty[1]
    assert B.solve(g, 1, 0)["cost"] == 15           # 10 + penalty[0]


def test_cheapest_differs_from_fewest_roads():
    locs, roads = mk(5, [(0, 1, 60), (1, 3, 60), (0, 2, 1), (2, 4, 1), (4, 3, 1)])
    g = B.build_graph(locs, roads)
    r = B.solve(g, 0, 3)
    assert r["route"] == [0, 2, 4, 3] and r["cost"] == 3
    assert r["fewest_roads_route"] == [0, 1, 3] and r["fewest_roads"] == 2


def test_bfs_ascending_id_tie():
    locs, roads = mk(4, [(0, 2, 1), (0, 1, 1), (1, 3, 1), (2, 3, 1)])
    r = B.solve(B.build_graph(locs, roads), 0, 3)
    assert r["fewest_roads_route"] == [0, 1, 3]


def test_blocked_road_and_no_route():
    locs, roads = mk(3, [(0, 1, 1), (1, 2, 1)])
    g = B.build_graph(locs, roads, blocked={1})
    r = B.solve(g, 0, 2)
    assert r["status"] == "NO_ROUTE" and r["route"] is None and r["cost"] is None
    assert r["reachable"] == [0, 1]


def test_source_equals_target():
    locs, roads = mk(2, [(0, 1, 4)])
    r = B.solve(B.build_graph(locs, roads), 0, 0)
    assert r["cost"] == 0 and r["route"] == [0]


def test_bad_inputs():
    locs, roads = mk(2, [(0, 1, 4)])
    g = B.build_graph(locs, roads)
    with pytest.raises(ValueError):
        B.solve(g, 0, 9)
    with pytest.raises(ValueError):
        B.solve(g, -1, 1)
    with pytest.raises(ValueError):
        B.solve(g, 0, 1, "teleport")
    bad = [{"road_no": 0, "u": 0, "v": 7, "minutes": 1, "cable": 1}]
    with pytest.raises(ValueError):
        B.build_graph(locs, bad)


def test_day_world_changes():
    locs, roads = mk(3, [(0, 1, 5), (1, 2, 7)], {1: 1, 2: 2})
    rs, ls = B.apply_day_world(roads, locs, 2)
    assert [r["minutes"] for r in rs] == [8, 11]                # ceil(7.5), ceil(10.5)
    rs, ls = B.apply_day_world(roads, locs, 4)
    assert [l["penalty"] for l in ls] == [0, 1, 4]               # only >= 2 doubled
    assert roads[0]["minutes"] == 5 and locs[2]["penalty"] == 2  # inputs untouched


def test_blocked_roads_calendar():
    waves = [{"wave_no": 0, "road_no": 1}, {"wave_no": 1, "road_no": 2}, {"wave_no": 2, "road_no": 3}]
    assert B.blocked_roads(waves, 1) == set()
    assert B.blocked_roads(waves, 2) == {1}
    assert B.blocked_roads(waves, 3) == {2}
    assert B.blocked_roads(waves, 4) == {3}
    assert B.blocked_roads(waves, 5) == {1}        # wave 3 mod 3 = 0
    assert B.blocked_roads(waves, 6) == B.blocked_roads(waves, 7) == {1, 2, 3}
    assert B.blocked_roads([], 6) == set()


def test_bellman_ford_matches_and_route_valid():
    locs, roads = mk(6, [(0, 1, 3), (1, 2, 4), (0, 3, 9), (3, 2, 1), (2, 5, 2), (4, 5, 1)], {2: 1, 5: 2})
    g = B.build_graph(locs, roads)
    for t in range(6):
        a, b = B.solve(g, 0, t, "dijkstra"), B.solve(g, 0, t, "bellman_ford")
        assert a["cost"] == b["cost"]
        check_route(g, a, 0, t)
        check_route(g, b, 0, t)
