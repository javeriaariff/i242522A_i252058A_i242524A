"""Deliberate faults (Section 7.2): each mutant of a module is run through the
same checks as the real code and the suite must FAIL (i.e. detect it).

A mutant = the real source text with one replacement, executed as a module.
"""
import os, random, sys
import pytest
from invariants import check_load, check_route, check_tree
from ref_impl import ref_knapsack, ref_floyd, ref_mst_cost

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def mutant(module, old, new):
    path = os.path.join(ROOT, "src", "decision_modules", module + ".py")
    src = open(path, encoding="utf-8").read()
    assert old in src, f"mutation target not found in {module}: {old!r}"
    ns = {"__name__": f"src.decision_modules._mut_{module}", "__package__": "src.decision_modules"}
    exec(compile(src.replace(old, new, 1), path, "exec"), ns)
    class M: pass
    m = M()
    m.__dict__.update(ns)
    return m


# ---- the "suite": checks that the real modules pass (see unit/reference tests)
def suite_knapsack(mod):
    rng = random.Random(1)
    for _ in range(80):
        n = rng.randint(1, 9)
        cs = [{"crate_id": i + 1, "cat": 0, "weight": rng.randint(1, 9), "value": rng.randint(1, 40)} for i in range(n)]
        cap = rng.randint(1, 25)
        r = mod.knapsack_dp(cs, cap)
        check_load(cs, cap, r)
        assert r["total_value"] == ref_knapsack(cs, cap)


def suite_greedy_ties(mod):
    cs = [{"crate_id": i, "cat": 0, "weight": 2, "value": 4} for i in (1, 2, 3)]
    assert mod.greedy_ratio(cs, 4)["selected"] == [1, 2]


def suite_routes(mod):
    from src import data_loader as dl
    rng = random.Random(3)
    for trial in range(30):
        V = rng.randint(3, 8)
        locs, roads = dl.synthetic_graph(V, seed=trial)
        pen = [l["penalty"] for l in locs]
        fw = ref_floyd(V, roads, pen)
        g = mod.build_graph(locs, roads)
        for t in range(V):
            assert mod.solve(g, 0, t)["cost"] == fw[0][t]


def suite_mst(mod):
    from src import data_loader as dl
    for trial in range(25):
        locs, roads = dl.synthetic_graph(5, seed=trial, extra_ratio=1.0)
        roads = roads[:8]
        nodes = list(range(5))
        r = mod.kruskal(nodes, roads)
        assert r["total_cable"] == ref_mst_cost(nodes, roads)


def real(name):
    return mutant(name, "import", "import")        # identity mutation = the real code


def test_suite_passes_on_real_code():
    suite_knapsack(real("module_a")); suite_greedy_ties(real("module_a"))
    suite_routes(real("module_b")); suite_mst(real("module_f"))


FAULTS = [
    # wrong boundary condition: item of weight == remaining capacity is missed
    ("F1 knapsack boundary", "module_a", "for w in range(cap, wt - 1, -1):", "for w in range(cap, wt, -1):", suite_knapsack),
    # wrong tie rule: equal ratios broken by crate_id DEscending
    ("F2 greedy tie rule", "module_a", 'return -1 if a["crate_id"] < b["crate_id"] else (1 if a["crate_id"] > b["crate_id"] else 0)',
     'return 1 if a["crate_id"] < b["crate_id"] else (-1 if a["crate_id"] > b["crate_id"] else 0)', suite_greedy_ties),
    # wrong cost model: penalty of the source instead of the destination
    ("F3 penalty on wrong end", "module_b", 'adj[u].append((v, r["minutes"] + pen[v], r["road_no"]))',
     'adj[u].append((v, r["minutes"] + pen[u], r["road_no"]))', suite_routes),
    # missing check: Kruskal sorts cable descending -> maximum spanning tree
    ("F4 kruskal order", "module_f", 'key=lambda r: (r["cable"], r["road_no"]), stats=stats)',
     'key=lambda r: (-r["cable"], r["road_no"]), stats=stats)', suite_mst),
    # missing check: a stale value of 'best' is never improved strictly (>= instead of >)
    ("F5 relaxation never updates", "module_b", "if d + c < dist[v]:", "if d + c < dist[v] and dist[v] == INF:", suite_routes),
]


@pytest.mark.parametrize("name,module,old,new,suite", FAULTS, ids=[f[0] for f in FAULTS])
def test_suite_detects_fault(name, module, old, new, suite):
    bad = mutant(module, old, new)
    with pytest.raises(AssertionError):
        suite(bad)
