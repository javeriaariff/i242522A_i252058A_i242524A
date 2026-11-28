"""Independent reference solutions for verification ONLY (not used by src/).

Deliberately different algorithms from the submitted ones:
 * knapsack      : enumerate every subset            (O(2^n))
 * shortest path : Floyd-Warshall on directed steps  (O(V^3))
 * MST           : enumerate every (V-1)-subset of roads (small graphs)
"""
from itertools import combinations

INF = float("inf")


def ref_knapsack(crates, cap):
    best = 0
    for mask in range(1 << len(crates)):
        w = v = 0
        for i, c in enumerate(crates):
            if mask >> i & 1:
                w += c["weight"]; v += c["value"]
        if w <= cap and v > best:
            best = v
    return best


def ref_floyd(V, roads, penalties, blocked=()):
    d = [[INF] * V for _ in range(V)]
    for i in range(V):
        d[i][i] = 0
    for r in roads:
        if r["road_no"] in blocked or r["u"] == r["v"]:
            continue
        d[r["u"]][r["v"]] = min(d[r["u"]][r["v"]], r["minutes"] + penalties[r["v"]])
        d[r["v"]][r["u"]] = min(d[r["v"]][r["u"]], r["minutes"] + penalties[r["u"]])
    for k in range(V):
        for i in range(V):
            for j in range(V):
                if d[i][k] + d[k][j] < d[i][j]:
                    d[i][j] = d[i][k] + d[k][j]
    return d


def ref_reach_hops(V, roads, blocked=()):
    """Hop counts by repeated relaxation (no queue)."""
    h = [None] * V
    h[0] = 0
    for _ in range(V):
        for r in roads:
            if r["road_no"] in blocked:
                continue
            for a, b in ((r["u"], r["v"]), (r["v"], r["u"])):
                if h[a] is not None and (h[b] is None or h[a] + 1 < h[b]):
                    h[b] = h[a] + 1
    return h


def ref_mst_cost(nodes, roads, blocked=()):
    nodes = list(nodes)
    es = [r for r in roads if r["road_no"] not in blocked and r["u"] in nodes and r["v"] in nodes and r["u"] != r["v"]]
    k = len(nodes) - 1
    if k == 0:
        return 0
    best = None
    for comb in combinations(es, k):
        comp = {n: n for n in nodes}

        def f(x):
            while comp[x] != x:
                x = comp[x]
            return x
        ok = True
        for r in comb:
            a, b = f(r["u"]), f(r["v"])
            if a == b:
                ok = False
                break
            comp[a] = b
        if ok:
            c = sum(r["cable"] for r in comb)
            if best is None or c < best:
                best = c
    return best
