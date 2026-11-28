"""Module F - Network planning (minimum spanning tree on cable cost).

Primary : Kruskal + disjoint-set union (own merge sort), O(E log E).
Baseline: Prim with a binary heap, O(E log V).
Both order edges by the total order (cable, road_no), so the MST is UNIQUE and
both algorithms return the same edge set.

"""
from ..structures import DSU, MinHeap, merge_sort


def _edges(roads, nodes, blocked):
    ns = set(nodes)
    return [r for r in roads
            if r["road_no"] not in blocked and r["u"] != r["v"]
            and r["u"] in ns and r["v"] in ns]


def _finish(algorithm, nodes, chosen, roads_by_no, components, ops):
    total = sum(roads_by_no[n]["cable"] for n in chosen)
    status = "OK" if components == 1 else "FOREST"
    return {"algorithm": algorithm, "status": status, "roads": sorted(chosen),
            "total_cable": total, "n_nodes": len(nodes), "components": components,
            "ops": ops}


def kruskal(nodes, roads, blocked=frozenset()):
    nodes = sorted(set(nodes))
    if not nodes:
        return {"algorithm": "kruskal", "status": "EMPTY", "roads": [], "total_cable": 0,
                "n_nodes": 0, "components": 0, "ops": {}}
    pos = {n: i for i, n in enumerate(nodes)}
    es = _edges(roads, nodes, blocked)
    stats = {"comparisons": 0, "moves": 0}
    es = merge_sort(es, key=lambda r: (r["cable"], r["road_no"]), stats=stats)
    d = DSU(len(nodes))
    chosen, examined = [], 0
    for r in es:
        examined += 1
        if d.union(pos[r["u"]], pos[r["v"]]):
            chosen.append(r["road_no"])
            if len(chosen) == len(nodes) - 1:
                break
    by_no = {r["road_no"]: r for r in es}
    ops = {"edges_examined": examined, "edges_total": len(es),
           "find_steps": d.find_steps, "unions": d.unions,
           "sort_comparisons": stats["comparisons"], "sort_moves": stats["moves"]}
    return _finish("kruskal", nodes, chosen, by_no, len(nodes) - len(chosen), ops)


def prim(nodes, roads, blocked=frozenset(), start=None):
    """Baseline. Grows one tree per component (restarting at the next unvisited
    node), so a disconnected input also gives a forest like Kruskal."""
    nodes = sorted(set(nodes))
    if not nodes:
        return {"algorithm": "prim", "status": "EMPTY", "roads": [], "total_cable": 0,
                "n_nodes": 0, "components": 0, "ops": {}}
    es = _edges(roads, nodes, blocked)
    adj = {n: [] for n in nodes}
    for r in es:
        adj[r["u"]].append((r["cable"], r["road_no"], r["v"]))
        adj[r["v"]].append((r["cable"], r["road_no"], r["u"]))
    seen, chosen, comps = set(), [], 0
    h = MinHeap()
    examined = 0
    order = nodes if start is None else [start] + [n for n in nodes if n != start]
    if start is not None and start not in adj:
        raise ValueError(f"start {start!r} is not among the nodes")
    for s in order:
        if s in seen:
            continue
        comps += 1
        seen.add(s)
        for e in adj[s]:
            h.push(e)
        while len(h):
            cable, rno, v = h.pop()
            examined += 1
            if v in seen:
                continue
            seen.add(v)
            chosen.append(rno)
            for e in adj[v]:
                if e[2] not in seen:
                    h.push(e)
    by_no = {r["road_no"]: r for r in es}
    ops = {"edges_examined": examined, "edges_total": len(es),
           "queue_ops": h.pushes + h.pops, "heap_comparisons": h.comparisons}
    return _finish("prim", nodes, chosen, by_no, comps, ops)


def solve(nodes, roads, blocked=frozenset(), algorithm="kruskal"):
    if algorithm == "kruskal":
        return kruskal(nodes, roads, blocked)
    if algorithm == "prim":
        return prim(nodes, roads, blocked)
    raise ValueError(f"unknown algorithm {algorithm!r}")
