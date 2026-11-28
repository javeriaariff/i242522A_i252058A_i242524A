"""Output invariants (Section 7.2) shared by tests and the fault-injection suite."""


def check_load(crates, capacity, res):
    by = {c["crate_id"]: c for c in crates}
    ids = res["selected"]
    assert len(ids) == len(set(ids)), "crate loaded twice"
    assert all(i in by for i in ids), "unknown crate"
    assert sum(by[i]["weight"] for i in ids) <= capacity, "capacity exceeded"
    assert sum(by[i]["value"] for i in ids) == res["total_value"], "value mismatch"
    assert sum(by[i]["weight"] for i in ids) == res["total_weight"], "weight mismatch"


def check_route(graph, res, src, target):
    if res["status"] != "OK":
        return
    r = res["route"]
    assert r[0] == src and r[-1] == target
    total = 0
    for u, v in zip(r, r[1:]):
        steps = [c for (w, c, _) in graph["adj"][u] if w == v]
        assert steps, f"step {u}->{v} uses a blocked / missing road"
        total += min(steps)
    assert total == res["cost"], "cost does not match the route"


def check_tree(nodes, roads, res, blocked=()):
    by = {r["road_no"]: r for r in roads}
    ns = set(nodes)
    assert all(n not in blocked for n in res["roads"]), "blocked road in cable layout"
    assert len(res["roads"]) == len(set(res["roads"]))
    parent = {n: n for n in ns}

    def f(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for n in res["roads"]:
        r = by[n]
        assert r["u"] in ns and r["v"] in ns
        a, b = f(r["u"]), f(r["v"])
        assert a != b, "cable layout contains a cycle"
        parent[a] = b
    assert len({f(n) for n in ns}) == res["components"]
    assert sum(by[n]["cable"] for n in res["roads"]) == res["total_cable"]
