"""Small exact solvers used ONLY to build tier-S claims and to steer the
capacity / target choices.  They are deliberately brute force (or plain DP):
the claims sheet needs exhaustive-search optima, and the validator
re-computes everything with different algorithms.

Owner: Member 3.
"""
import heapq
import itertools
from collections import deque

from common import vpk


# ---------------------------------------------------------------- cargo
def greedy_vpk(crates, cap):
    """Take crates by decreasing value per kg, skipping those that do not fit."""
    order = sorted(crates, key=lambda c: (-vpk(c["weight"], c["value"]), c["crate_id"]))
    load = total = 0
    for c in order:
        if load + c["weight"] <= cap:
            load += c["weight"]
            total += c["value"]
    return total


def knapsack_dp(crates, cap):
    best = [0] * (cap + 1)
    for c in crates:
        w, v = c["weight"], c["value"]
        for r in range(cap, w - 1, -1):
            if best[r - w] + v > best[r]:
                best[r] = best[r - w] + v
    return best[cap]


def cargo_exhaustive(crates, cap):
    """Enumerate every feasible subset by doubling (n <= 20 on tier S)."""
    subsets = [(0, 0)]
    for c in crates:
        w, v = c["weight"], c["value"]
        subsets += [(sw + w, sv + v) for sw, sv in subsets if sw + w <= cap]
    return max(sv for _, sv in subsets)


# -------------------------------------------------------------- windows
def windows_exhaustive(windows):
    """Return (max number of windows, max total value) over all pairwise
    compatible subsets; touching windows are compatible."""
    ws = sorted(((w["start"], w["finish"], w["value"]) for w in windows), key=lambda t: t[1])
    n = len(ws)
    best = [0, 0]

    def dfs(i, last_finish, cnt, val):
        best[0] = max(best[0], cnt)
        best[1] = max(best[1], val)
        for j in range(i, n):
            if ws[j][0] >= last_finish:
                dfs(j + 1, ws[j][1], cnt + 1, val + ws[j][2])

    dfs(0, 0, 0, 0)
    return best[0], best[1]


# ----------------------------------------------------------------- drum
def drum_exhaustive(prices):
    """prices[j-1] is the price of a piece of length j.  Plain recursion over
    the first piece (2^(L-1) compositions; L <= 14 on tier S)."""
    L = len(prices)

    def f(r):
        if r == 0:
            return 0
        return max(prices[j - 1] + f(r - j) for j in range(1, r + 1))

    return f(L)


# ----------------------------------------------------------------- tour
def tour_exhaustive(pts):
    n = len(pts)
    d = [[abs(a[0] - b[0]) + abs(a[1] - b[1]) for b in pts] for a in pts]
    best = None
    for perm in itertools.permutations(range(1, n)):
        cur, length = 0, 0
        for s in perm:
            length += d[cur][s]
            cur = s
        length += d[cur][0]
        if best is None or length < best:
            best = length
    return best


# ---------------------------------------------------------------- cover
def cover_exhaustive(n, edges):
    masks = [(1 << u) | (1 << v) for u, v in edges]
    best = n
    for s in range(1 << n):
        pc = bin(s).count("1")
        if pc < best and all(s & m for m in masks):
            best = pc
    return best


# --------------------------------------------------------------- routes
def route_stats(V, roads, penalty, src=0):
    """Return (dist, hops, hcost) from src, with no closures.

    dist[v]  cheapest cost (step u->v costs minutes + penalty[v]);
    hops[v]  fewest roads;
    hcost[v] cheapest cost among routes that use the fewest roads.
    """
    adj = [[] for _ in range(V)]
    for r in roads:
        w_uv = r["minutes"] + penalty[r["v"]]
        w_vu = r["minutes"] + penalty[r["u"]]
        adj[r["u"]].append((r["v"], w_uv))
        adj[r["v"]].append((r["u"], w_vu))
    INF = float("inf")
    dist = [INF] * V
    dist[src] = 0
    pq = [(0, src)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist[u]:
            continue
        for v, w in adj[u]:
            if d + w < dist[v]:
                dist[v] = d + w
                heapq.heappush(pq, (dist[v], v))
    hops = [-1] * V
    hcost = [INF] * V
    hops[src], hcost[src] = 0, 0
    dq = deque([src])
    while dq:
        u = dq.popleft()
        for v, w in adj[u]:
            if hops[v] == -1:
                hops[v] = hops[u] + 1
                dq.append(v)
            if hops[v] == hops[u] + 1 and hcost[u] + w < hcost[v]:
                hcost[v] = hcost[u] + w
    return dist, hops, hcost
