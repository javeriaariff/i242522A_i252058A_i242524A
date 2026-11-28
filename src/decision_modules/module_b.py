"""Module B - Route planning.

Primary : BFS (reachability + fewest-roads route, O(V+E)) and
          Dijkstra with a binary heap (cheapest route, O((V+E) log V)).
Baseline: Bellman-Ford, O(V*E), for small cases.


"""
from ..structures import MinHeap

INF = float("inf")


def apply_day_world(roads, locations, day):
    """Section 7.4 changes of road minutes / penalties for `day`.

    Day 2: minutes = ceil(minutes * 1.5).  Day 4: penalty >= 2 is doubled.
    Returns (roads, locations) copies.
    """
    rs = [dict(r) for r in roads]
    ls = [dict(l) for l in locations]
    if day == 2:
        for r in rs:
            r["minutes"] = -(-r["minutes"] * 3 // 2)      # exact integer ceil
    if day == 4:
        for l in ls:
            if l["penalty"] >= 2:
                l["penalty"] *= 2
    return rs, ls


def blocked_roads(waves, day):
    """Road numbers closed on `day` (Section 7.4 table)."""
    by_wave = {}
    for w in waves:
        by_wave.setdefault(w["wave_no"], set()).add(w["road_no"])
    if not by_wave:
        return set()
    if day in (6, 7):
        return set().union(*by_wave.values())
    if day == 1:
        return set()
    order = sorted(by_wave)
    return set(by_wave[order[(day - 2) % len(order)]])


def build_graph(locations, roads, blocked=frozenset()):
    """Adjacency lists adj[u] = [(v, step_cost, road_no), ...] sorted by v."""
    V = len(locations)
    pen = [0] * V
    for l in locations:
        if not 0 <= l["loc_id"] < V:
            raise ValueError("loc_id must be 0..V-1")
        pen[l["loc_id"]] = l["penalty"]
    adj = [[] for _ in range(V)]
    for r in roads:
        if r["road_no"] in blocked:
            continue
        u, v = r["u"], r["v"]
        if not (0 <= u < V and 0 <= v < V):
            raise ValueError(f"road {r['road_no']} has an endpoint outside the map")
        if u == v:
            continue
        adj[u].append((v, r["minutes"] + pen[v], r["road_no"]))
        adj[v].append((u, r["minutes"] + pen[u], r["road_no"]))
    for a in adj:
        a.sort()
    return {"V": V, "adj": adj}


def _path(parent, src, target):
    if parent[target] is None and target != src:
        return None
    p, x = [target], target
    while x != src:
        x = parent[x]
        p.append(x)
    p.reverse()
    return p


def bfs(graph, src):
    """Level-by-level exploration. Returns dict with order, hops, parent, ops."""
    V, adj = graph["V"], graph["adj"]
    _chk(V, src)
    hops = [None] * V
    parent = [None] * V
    hops[src] = 0
    q, head = [src], 0
    edges = 0
    while head < len(q):
        u = q[head]; head += 1
        for v, _, _ in adj[u]:
            edges += 1
            if hops[v] is None:
                hops[v] = hops[u] + 1
                parent[v] = u
                q.append(v)
    return {"order": q, "hops": hops, "parent": parent,
            "ops": {"nodes_visited": len(q), "edges_examined": edges,
                    "queue_ops": 2 * len(q)}}


def dijkstra(graph, src, target=None):
    """Cheapest costs from src (stops early when `target` is settled)."""
    V, adj = graph["V"], graph["adj"]
    _chk(V, src)
    dist = [INF] * V
    parent = [None] * V
    done = [False] * V
    dist[src] = 0
    h = MinHeap()
    h.push((0, src))
    visited = edges = relax = 0
    while len(h):
        d, u = h.pop()
        if done[u]:
            continue
        done[u] = True
        visited += 1
        if u == target:
            break
        for v, c, _ in adj[u]:
            edges += 1
            if d + c < dist[v]:
                relax += 1
                dist[v] = d + c
                parent[v] = u
                h.push((dist[v], v))
    return {"dist": dist, "parent": parent,
            "ops": {"nodes_visited": visited, "edges_examined": edges,
                    "relaxations": relax, "queue_ops": h.pushes + h.pops,
                    "heap_comparisons": h.comparisons}}


def bellman_ford(graph, src, target=None):
    """Baseline: V-1 rounds over all directed steps with early stop."""
    V, adj = graph["V"], graph["adj"]
    _chk(V, src)
    dist = [INF] * V
    parent = [None] * V
    dist[src] = 0
    edges = relax = rounds = 0
    for _ in range(V - 1):
        changed = False
        rounds += 1
        for u in range(V):
            du = dist[u]
            if du == INF:
                continue
            for v, c, _ in adj[u]:
                edges += 1
                if du + c < dist[v]:
                    relax += 1
                    dist[v] = du + c
                    parent[v] = u
                    changed = True
        if not changed:
            break
    return {"dist": dist, "parent": parent,
            "ops": {"edges_examined": edges, "relaxations": relax, "rounds": rounds}}


def _chk(V, src):
    if not isinstance(src, int) or not 0 <= src < V:
        raise ValueError(f"source {src!r} is not a location of the map")


def solve(graph, src, target, algorithm="dijkstra"):
    """Route decision for one day.

    Returns status 'OK' or 'NO_ROUTE' (destination unreachable), the cheapest
    route and cost, the reachable set and the fewest-roads route.
    """
    V = graph["V"]
    if not isinstance(target, int) or not 0 <= target < V:
        raise ValueError(f"target {target!r} is not a location of the map")
    b = bfs(graph, src)
    reachable = sorted(b["order"])
    res = {"algorithm": algorithm, "source": src, "target": target,
           "reachable": reachable, "n_reachable": len(reachable),
           "bfs_ops": b["ops"]}
    if b["hops"][target] is None:
        res.update(status="NO_ROUTE", cost=None, route=None,
                   fewest_roads_route=None, fewest_roads=None, ops={})
        return res
    if algorithm == "dijkstra":
        r = dijkstra(graph, src, target)
    elif algorithm == "bellman_ford":
        r = bellman_ford(graph, src, target)
    else:
        raise ValueError(f"unknown algorithm {algorithm!r}")
    res.update(status="OK", cost=r["dist"][target], route=_path(r["parent"], src, target),
               fewest_roads_route=_path(b["parent"], src, target),
               fewest_roads=b["hops"][target], ops=r["ops"])
    return res


def route_cost(graph, route):
    """Recompute the cost of a node path; raises if a step is not an open road."""
    total = 0
    for u, v in zip(route, route[1:]):
        steps = [c for (w, c, _) in graph["adj"][u] if w == v]
        if not steps:
            raise ValueError(f"no open road {u}->{v}")
        total += min(steps)
    return total
