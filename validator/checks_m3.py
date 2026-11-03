"""Member 3 validator checks.

 V2/V3  capacity range, targets exist and are shelters/hospitals
 V3     identifiers consecutive for the sheets Member 3 owns
 V5     edit_bound correct; tier-S claims re-computed with DIFFERENT
        algorithms from the generator (DP / Held-Karp / combinations)
 V6     planted tour, cover, safety assignment, ration selection
 V7     variety rules 1-4 (rule 3 and 4 need all cases; 1-2 need tier S)

Everything is recomputed from the sheets; no field is trusted.
"""
import heapq
import itertools
from bisect import bisect_right
from collections import deque
from fractions import Fraction

import spec


# ----------------------------------------------------------- helpers (own)
def _edit_distance(a, b):
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[-1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def _closed_len(pts, order):
    return sum(abs(pts[order[i]][0] - pts[order[(i + 1) % len(order)]][0]) +
               abs(pts[order[i]][1] - pts[order[(i + 1) % len(order)]][1]) for i in range(len(order)))


def _nn_len(pts, high):
    left, cur, total = set(range(1, len(pts))), 0, 0
    while left:
        d = lambda j: abs(pts[cur][0] - pts[j][0]) + abs(pts[cur][1] - pts[j][1])
        nxt = min(left, key=lambda j: (d(j), -j if high else j))
        total += d(nxt)
        left.remove(nxt)
        cur = nxt
    return total + abs(pts[cur][0] - pts[0][0]) + abs(pts[cur][1] - pts[0][1])


def _greedy(crates, cap):
    order = sorted(crates, key=lambda c: (-Fraction(c["value"], c["weight"]), c["crate_id"]))
    load = tot = 0
    for c in order:
        if load + c["weight"] <= cap:
            load, tot = load + c["weight"], tot + c["value"]
    return tot


def _knapsack(crates, cap):
    best = [0] * (cap + 1)
    for c in crates:
        for r in range(cap, c["weight"] - 1, -1):
            best[r] = max(best[r], best[r - c["weight"]] + c["value"])
    return best[cap]


def _weighted_intervals(items):
    """items (start, finish, value) -> best total value, touching allowed."""
    items = sorted(items, key=lambda t: t[1])
    finishes = [t[1] for t in items]
    best = [0]
    for i, (s, f, v) in enumerate(items):
        p = bisect_right(finishes, s, 0, i)     # windows finishing at or before s
        best.append(max(best[-1], best[p] + v))
    return best[-1]


def _held_karp(pts):
    n = len(pts)
    d = [[abs(a[0] - b[0]) + abs(a[1] - b[1]) for b in pts] for a in pts]
    m = n - 1
    INF = float("inf")
    dp = [[INF] * m for _ in range(1 << m)]
    for j in range(m):
        dp[1 << j][j] = d[0][j + 1]
    for mask in range(1 << m):
        for j in range(m):
            if dp[mask][j] == INF:
                continue
            for t in range(m):
                if not mask >> t & 1:
                    nm = mask | 1 << t
                    dp[nm][t] = min(dp[nm][t], dp[mask][j] + d[j + 1][t + 1])
    return min(dp[(1 << m) - 1][j] + d[j + 1][0] for j in range(m))


def _min_cover(n, edges):
    for size in range(n + 1):
        for comb in itertools.combinations(range(n), size):
            s = set(comb)
            if all(u in s or v in s for u, v in edges):
                return size
    return n


def _route_stats(case):
    V = len(case.rows("locations"))
    pen = {l["loc_id"]: l["penalty"] for l in case.rows("locations")}
    adj = [[] for _ in range(V)]
    for r in case.rows("roads"):
        adj[r["u"]].append((r["v"], r["minutes"] + pen[r["v"]]))
        adj[r["v"]].append((r["u"], r["minutes"] + pen[r["u"]]))
    INF = float("inf")
    dist = [INF] * V
    dist[0] = 0
    pq = [(0, 0)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist[u]:
            continue
        for v, w in adj[u]:
            if d + w < dist[v]:
                dist[v] = d + w
                heapq.heappush(pq, (d + w, v))
    hops, hc = [-1] * V, [INF] * V
    hops[0], hc[0] = 0, 0
    dq = deque([0])
    while dq:
        u = dq.popleft()
        for v, w in adj[u]:
            if hops[v] < 0:
                hops[v] = hops[u] + 1
                dq.append(v)
            if hops[v] == hops[u] + 1:
                hc[v] = min(hc[v], hc[u] + w)
    return dist, hc


def _consecutive(rows, key, start):
    vals = sorted(r[key] for r in rows)
    return vals == list(range(start, start + len(vals)))


# ----------------------------------------------- cases sheet (V2/V3/V5)
def check_cases_row(case):
    errs, row = [], case.row
    W = sum(c["weight"] for c in case.rows("crates"))
    lo, hi = max(1, -(-W // 10)), (7 * W) // 10
    if not lo <= row["capacity"] <= hi:
        errs.append(f"V2: capacity {row['capacity']} outside 10%-70% of total weight {W} ({lo}..{hi})")
    locs = {l["loc_id"]: l["type"] for l in case.rows("locations")}
    targets = [row["target_0"], row["target_1"], row["target_2"]]
    if len(set(targets)) != 3:
        errs.append(f"V3: targets {targets} are not three distinct locations")
    for t in targets:
        if t not in locs:
            errs.append(f"V3: target {t} is not a location")
        elif t == 0 or locs[t] not in ("S", "H"):
            errs.append(f"V3: target {t} must be a shelter or hospital, not the HQ")
    reps = case.rows("radio_reports")
    if len(reps) != 1:
        errs.append(f"V5: expected exactly one radio_reports row, found {len(reps)}")
    else:
        a, b = reps[0]["report_a"], reps[0]["report_b"]
        d = _edit_distance(a, b)
        if not d <= row["edit_bound"] <= len(a) + len(b):
            errs.append(f"V5: edit_bound {row['edit_bound']} not in [{d} (true distance), {len(a) + len(b)}]")
    return errs


# ------------------------------------------------------------------ claims
def check_claims(case):
    rows = case.rows("claims")
    if case.tier != "S":
        return [f"V5: claims row present for non-S case"] if rows else []
    if len(rows) != 1:
        return [f"V5: tier S needs exactly one claims row, found {len(rows)}"]
    c, row, errs = rows[0], case.row, []
    truth = {
        "cargo_opt": _knapsack(case.rows("crates"), row["capacity"]),
        "window_count_opt": _weighted_intervals([(w["start"], w["finish"], 1) for w in case.rows("windows")]),
        "window_value_opt": _weighted_intervals([(w["start"], w["finish"], w["value"]) for w in case.rows("windows")]),
    }
    prices = {p["length"]: p["price"] for p in case.rows("drum_prices")}
    best = [0]
    for r in range(1, len(prices) + 1):
        best.append(max(prices[j] + best[r - j] for j in range(1, r + 1)))
    truth["drum_opt"] = best[-1]
    pts = [(s["x"], s["y"]) for s in sorted(case.rows("sites"), key=lambda s: s["site_no"])]
    truth["tour_opt"] = _held_karp(pts)
    truth["cover_min"] = _min_cover(row["sensor_nodes"], [(e["u"], e["v"]) for e in case.rows("sensor_edges")])
    for key, want in truth.items():
        if c[key] != want:
            errs.append(f"V5: claims.{key} = {c[key]}, recomputed {want}")
    return errs


# --------------------------------------------------------------------- V6
def check_planted(case):
    errs, row = [], case.row

    # ---- sites and planted tour
    sites = sorted(case.rows("sites"), key=lambda s: s["site_no"])
    n = len(sites)
    if not _consecutive(sites, "site_no", 0):
        errs.append("V3: site_no is not 0..n-1")
    if len({(s["x"], s["y"]) for s in sites}) != n:
        errs.append("V3: two sites are equal")
    tour = sorted(case.rows("tour"), key=lambda t: t["step"])
    order = [t["site_no"] for t in tour]
    if [t["step"] for t in tour] != list(range(len(tour))):
        errs.append("V3: tour steps are not 0..n-1")
    elif sorted(order) != list(range(n)) or order[0] != 0:
        errs.append("V6: tour is not a permutation of all sites starting at site 0")
    else:
        pts = [(s["x"], s["y"]) for s in sites]
        length = _closed_len(pts, order)
        if row["tour_length"] != length:
            errs.append(f"V6: tour_length {row['tour_length']} but the tour measures {length}")
        if case.tier in ("L", "X"):
            nn = min(_nn_len(pts, False), _nn_len(pts, True))
            if length > nn:
                errs.append(f"V6: planted tour ({length}) is longer than nearest-neighbour ({nn})")

    # ---- pipeline and drum identifiers
    if not _consecutive(case.rows("pipeline_dims"), "idx", 0):
        errs.append("V3: pipeline_dims idx is not 0..n")
    if not _consecutive(case.rows("drum_prices"), "length", 1):
        errs.append("V3: drum_prices length is not 1..L")

    # ---- sensors and planted cover
    N = row["sensor_nodes"]
    edges = [(e["u"], e["v"]) for e in case.rows("sensor_edges")]
    if any(not (0 <= u < v < N) for u, v in edges):
        errs.append("V3: a sensor edge violates 0 <= u < v < sensor_nodes")
    if len(set(edges)) != len(edges):
        errs.append("V3: repeated sensor edge")
    if len(edges) < N - 1:
        errs.append(f"V3: {len(edges)} sensor edges, need at least {N - 1}")
    cover = [c["node"] for c in case.rows("sensor_cover")]
    k = row["sensor_k"]
    if len(cover) != k or len(set(cover)) != k:
        errs.append(f"V6: sensor_cover has {len(cover)} rows / {len(set(cover))} distinct nodes, sensor_k is {k}")
    elif not 2 <= k <= N // 2:
        errs.append(f"V6: sensor_k {k} not in 2..{N // 2}")
    elif any(not 0 <= c < N for c in cover):
        errs.append("V3: a cover node does not exist")
    else:
        cs = set(cover)
        miss = [e for e in edges if e[0] not in cs and e[1] not in cs]
        if miss:
            errs.append(f"V6: planted cover leaves {len(miss)} sensor edge(s) untouched, e.g. {miss[0]}")

    # ---- safety rules and planted assignment
    n_sw = row["safety_vars"]
    rules = sorted(case.rows("safety_rules"), key=lambda r: r["rule_no"])
    if [r["rule_no"] for r in rules] != list(range(1, len(rules) + 1)):
        errs.append("V3: rule_no is not 1..m")
    assign = {p["switch"]: p["value"] for p in case.rows("safety_planted")}
    if sorted(assign) != list(range(1, n_sw + 1)) or len(case.rows("safety_planted")) != n_sw:
        errs.append("V6: safety_planted must give each switch 1..safety_vars exactly one value")
    else:
        unsat = 0
        for r in rules:
            lits = [r["lit_1"], r["lit_2"], r["lit_3"]]
            if 0 in lits or len({abs(l) for l in lits}) != 3 or any(abs(l) > n_sw for l in lits):
                errs.append(f"V3: rule {r['rule_no']} needs three non-zero literals on three different switches")
                continue
            if not any((assign[abs(l)] == 1) == (l > 0) for l in lits):
                unsat += 1
        if unsat:
            errs.append(f"V6: planted assignment violates {unsat} safety rule(s)")

    # ---- rations
    items = case.rows("rations")
    if not _consecutive(items, "item", 0):
        errs.append("V3: ration items are not 0..n-1")
    total = sum(i["value"] for i in items if i["planted"] == 1)
    if row["rations_target"] <= 0 or total != row["rations_target"]:
        errs.append(f"V6: planted rations sum to {total}, rations_target is {row['rations_target']}")
    return errs


# --------------------------------------------------------------- variety
def _ratio(case):
    return len(case.rows("safety_rules")) / case.row["safety_vars"]


def check_variety(cases, full):
    errs = []
    if full:
        tier_s = [c for c in cases.values() if c.tier == "S"]
        greedy_bad = sum(1 for c in tier_s
                         if _greedy(c.rows("crates"), c.row["capacity"]) < _knapsack(c.rows("crates"), c.row["capacity"]))
        if greedy_bad < 5:
            errs.append((None, f"V7: variety 1: greedy value-per-kg is non-optimal in {greedy_bad} tier-S cases, need >= 5"))
        fewest = 0
        for c in tier_s:
            dist, hc = _route_stats(c)
            if any(hc[t] > dist[t] for t in (c.row["target_0"], c.row["target_1"], c.row["target_2"])):
                fewest += 1
        if fewest < 5:
            errs.append((None, f"V7: variety 2: fewest-roads route is costlier for a target in {fewest} tier-S cases, need >= 5"))

        ml = [c for c in cases.values() if c.tier in ("M", "L")]
        ratios = [_ratio(c) for c in ml]
        low, mid, high = (sum(r < 3.5 for r in ratios), sum(3.5 <= r <= 4.8 for r in ratios),
                          sum(r > 4.8 for r in ratios))
        if not all(2.5 <= r <= 6.0 for r in ratios):
            errs.append((None, "V7: variety 3: a tier M/L case has safety rules per switch outside 2.5..6.0"))
        if len(ml) != 26 or low < 5 or mid < 8 or high < 5:
            errs.append((None, f"V7: variety 3: {len(ml)} M/L cases, buckets <3.5: {low}, 3.5-4.8: {mid}, >4.8: {high} (need 26 and 5/8/5)"))

    # variety 4: no two cases equal in any module of size >= 8 (also in partial mode)
    for sheet, headers in spec.SHEETS:
        if sheet == "cases":
            continue
        seen = {}
        for cid, c in sorted(cases.items()):
            rows = c.rows(sheet)
            if len(rows) < 8:
                continue
            key = tuple(tuple(r[h] for h in headers[1:]) for r in rows)
            if key in seen:
                errs.append((cid, f"V7: variety 4: sheet {sheet} of {cid} equals that of {seen[key]}"))
            seen[key] = cid
    return errs


PER_CASE = [check_cases_row, check_claims, check_planted]
GLOBAL = [check_variety]
