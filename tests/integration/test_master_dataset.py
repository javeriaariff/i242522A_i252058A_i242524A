"""Loader + validation + modules on the real master dataset (skipped if absent)."""
import os
import pytest
from src import data_loader as dl
from src.validation import validate_data
from src.decision_modules import module_a as A, module_b as B, module_f as F
from invariants import check_load, check_route, check_tree
from ref_impl import ref_knapsack

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA = os.path.join(ROOT, "data", "phase2_datasets")
pytestmark = pytest.mark.skipif(not os.path.isfile(os.path.join(DATA, "cases.csv")),
                                reason="extract data/phase2_datasets.zip first")


@pytest.fixture(scope="module")
def tiers():
    s = dl.sample_cases(DATA, "S", 12, 53)
    ids = [c["case_id"] for c in s]
    return ids, dl.load_cases(DATA, ids)


def test_sample_rule():
    allS = dl.list_cases(DATA, "S")
    s = dl.sample_cases(DATA, "S", 5, 53)
    assert [c["case_id"] for c in s] == [c["case_id"] for c in allS[53 % 7::7][:5]]


def test_validation_passes_and_modules_hold_invariants(tiers):
    ids, data = tiers
    validate_data(data)
    for cid in ids:
        c = data[cid]
        cap = c["case"]["capacity"]
        r = A.knapsack_dp(c["crates"], cap)
        check_load(c["crates"], cap, r)
        for wv in range(0, 3):
            blocked = B.blocked_roads(c["waves"], 2 + wv)
            g = B.build_graph(c["locations"], c["roads"], blocked)
            for t in ("target_0", "target_1", "target_2"):
                rr = B.solve(g, 0, c["case"][t])
                check_route(g, rr, 0, c["case"][t])
                tr = F.kruskal(rr["reachable"], c["roads"], blocked)
                check_tree(rr["reachable"], c["roads"], tr, blocked)
                assert tr["status"] == "OK"
                assert F.prim(rr["reachable"], c["roads"], blocked)["roads"] == tr["roads"]


def test_dp_matches_tier_s_claims():
    s = dl.list_cases(DATA, "S")[::6][:60]
    ids = [c["case_id"] for c in s]
    data = dl.load_cases(DATA, ids, tables=("crates",))
    claims = dl.read_table(DATA, "claims", ids)
    for cid in ids:
        r = A.knapsack_dp(data[cid]["crates"], data[cid]["case"]["capacity"])
        assert r["total_value"] == claims[cid][0]["cargo_opt"], cid
        g = A.greedy_ratio(data[cid]["crates"], data[cid]["case"]["capacity"])
        assert g["total_value"] <= r["total_value"]


def test_trap_47_greedy_loses_and_trap_48_hops_differ():
    t = {c["case_no"]: c["case_id"] for c in dl.list_cases(DATA, "X") if c["case_id"].startswith("1-")}
    c47 = dl.load_case(DATA, t[47])
    d, g = A.knapsack_dp(c47["crates"], c47["case"]["capacity"]), A.greedy_ratio(c47["crates"], c47["case"]["capacity"])
    assert g["total_value"] < d["total_value"]
    c48 = dl.load_case(DATA, t[48])
    gr = B.build_graph(c48["locations"], c48["roads"])
    r = B.solve(gr, 0, 500)
    assert r["status"] == "OK" and len(r["route"]) - 1 > r["fewest_roads"]   # cheapest != fewest roads
    assert B.solve(gr, 0, 500, "bellman_ford")["cost"] == r["cost"]
