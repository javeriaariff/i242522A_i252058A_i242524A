"""Optimised algorithms vs independent brute-force / Floyd-Warshall references."""
import random
from src.decision_modules import module_a as A, module_b as B, module_f as F
from src import data_loader as dl
from ref_impl import ref_knapsack, ref_floyd, ref_reach_hops, ref_mst_cost
from invariants import check_route, check_tree


def test_routes_vs_floyd_warshall():
    rng = random.Random(11)
    for trial in range(40):
        V = rng.randint(2, 9)
        locs, roads = dl.synthetic_graph(V, seed=trial, extra_ratio=0.6)
        for l in locs[1:]:
            l["penalty"] = rng.choice((0, 1, 2, 4, 6))
        blocked = {r["road_no"] for r in roads if rng.random() < 0.25}
        pen = [l["penalty"] for l in locs]
        fw = ref_floyd(V, roads, pen, blocked)
        hops = ref_reach_hops(V, roads, blocked)
        g = B.build_graph(locs, roads, blocked)
        for t in range(V):
            for algo in ("dijkstra", "bellman_ford"):
                r = B.solve(g, 0, t, algo)
                if fw[0][t] == float("inf"):
                    assert r["status"] == "NO_ROUTE" and hops[t] is None
                else:
                    assert r["cost"] == fw[0][t]
                    assert r["fewest_roads"] == hops[t]
                    check_route(g, r, 0, t)


def test_mst_vs_enumeration():
    rng = random.Random(5)
    for trial in range(40):
        V = rng.randint(2, 6)
        locs, roads = dl.synthetic_graph(V, seed=100 + trial, extra_ratio=0.8)
        roads = roads[:9]
        blocked = {r["road_no"] for r in roads if rng.random() < 0.2}
        g = B.build_graph(locs, roads, blocked)
        nodes = B.bfs(g, 0)["order"]
        ref = ref_mst_cost(nodes, roads, blocked)
        for algo in ("kruskal", "prim"):
            r = F.solve(nodes, roads, blocked, algo)
            assert r["status"] == "OK"
            assert r["total_cable"] == ref
            check_tree(nodes, roads, r, blocked)


def test_knapsack_vs_subsets_on_tier_s_shapes():
    rng = random.Random(9)
    for _ in range(30):
        n = rng.randint(8, 14)
        cs = [{"crate_id": i + 1, "cat": 0, "weight": rng.randint(1, 20), "value": rng.randint(10, 100)} for i in range(n)]
        cap = rng.randint(10, 80)
        assert A.knapsack_dp(cs, cap)["total_value"] == ref_knapsack(cs, cap)
