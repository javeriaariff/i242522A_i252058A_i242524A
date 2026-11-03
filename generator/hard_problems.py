"""Member 3 generator module.

generate()            -> sites, tour, pipeline_dims, drum_prices, sensor_edges,
                         sensor_cover, safety_rules, safety_planted, rations
finish_case()         -> cases (one row) and claims (tier S only); it runs
                         AFTER every other module because it needs their data
                         (capacity needs crates, targets need locations/roads,
                         edit_bound needs the reports).

Every planted object is correct BY CONSTRUCTION (see comments).
"""
from common import (closed_length, edit_distance, make_cfg, manhattan, rng_for,
                    tier_of)
from solvers import (cargo_exhaustive, cover_exhaustive, drum_exhaustive,
                     greedy_vpk, knapsack_dp, route_stats, tour_exhaustive,
                     windows_exhaustive)


# ======================================================== sites and tour
def _nn_tour(pts, high_ties=False):
    unvisited = set(range(1, len(pts)))
    cur, tour = 0, [0]
    while unvisited:
        sign = -1 if high_ties else 1
        nxt = min(unvisited, key=lambda j: (manhattan(pts[cur], pts[j]), sign * j))
        unvisited.remove(nxt)
        tour.append(nxt)
        cur = nxt
    return tour


def _two_opt(pts, tour, max_passes=60):
    """Standard 2-opt; site 0 stays at position 0.  Never lengthens the tour."""
    n = len(tour)
    d = lambda a, b: abs(pts[a][0] - pts[b][0]) + abs(pts[a][1] - pts[b][1])
    for _ in range(max_passes):
        improved = False
        for i in range(1, n - 1):
            a, b = tour[i - 1], tour[i]
            for j in range(i + 1, n):
                c, e = tour[j], tour[(j + 1) % n]
                if d(a, c) + d(b, e) < d(a, b) + d(c, e):
                    tour[i:j + 1] = reversed(tour[i:j + 1])
                    b = tour[i]
                    improved = True
        if not improved:
            break
    return tour


def gen_sites_and_tour(rng, n, tier):
    """Distinct integer sites plus a planted tour.  Planted tour = nearest
    neighbour improved by 2-opt, so on tiers L/X its closed length is never
    above the nearest-neighbour length (the rule the validator re-checks)."""
    for _ in range(30):
        seen, pts = set(), []
        while len(pts) < n:
            p = (rng.randint(0, 999), rng.randint(0, 999))
            if p not in seen:
                seen.add(p)
                pts.append(p)
        nn_low, nn_high = _nn_tour(pts), _nn_tour(pts, high_ties=True)
        limit = min(closed_length(pts, nn_low), closed_length(pts, nn_high))
        tour = _two_opt(pts, list(nn_low))
        if closed_length(pts, tour) <= limit or tier in ("S", "M"):
            return pts, tour
    raise RuntimeError("could not build a planted tour no longer than nearest neighbour")


# ============================================================ pipeline, drum
def gen_pipeline(rng, n):
    return [rng.randint(2, 100) for _ in range(n + 1)]


def gen_drum(rng, L):
    """price(j) = min(500, j * u_j), u_j random in [3, 12]: positive, <= 500,
    and (almost surely) not proportional to the length; checked and repaired."""
    prices = [max(1, min(500, int(j * rng.uniform(3, 12)))) for j in range(1, L + 1)]
    if all(prices[j - 1] == j * prices[0] for j in range(1, L + 1)):
        prices[-1] = prices[-1] + 1 if prices[-1] < 500 else prices[-1] - 1
    return prices


# ================================================================== sensors
def gen_sensors(rng, N):
    """Cover first, edges second: every edge has an endpoint in the planted
    cover C (|C| = k, 2 <= k <= N/2), so C touches every edge by construction.
    A path through C plus one edge from each non-cover node to C gives exactly
    N - 1 edges (connected); random extra cover-touching edges follow."""
    k = rng.randint(2, N // 2)
    cover = sorted(rng.sample(range(N), k))
    others = [v for v in range(N) if v not in set(cover)]
    edges = set()
    for a, b in zip(cover, cover[1:]):
        edges.add((a, b))
    for o in others:
        c = rng.choice(cover)
        edges.add((min(o, c), max(o, c)))
    extra, tries = rng.randint(0, N), 0
    while extra > 0 and tries < 20 * N:
        tries += 1
        c, x = rng.choice(cover), rng.randrange(N)
        if c == x:
            continue
        e = (min(c, x), max(c, x))
        if e not in edges:
            edges.add(e)
            extra -= 1
    return cover, sorted(edges)


# =================================================================== safety
def _ratio_for(k, rng):
    """Rules per switch.  Cases 20-45 (tiers M and L) rotate through three
    buckets so that variety rule 3 holds with margin:
    <3.5 (9 cases), 3.5-4.8 (9 cases), >4.8 (8 cases)."""
    if 20 <= k <= 45:
        bucket = (k - 20) % 3
        lo, hi = [(2.55, 3.45), (3.55, 4.75), (4.85, 5.95)][bucket]
        return rng.uniform(lo, hi)
    return rng.uniform(2.2, 5.8)


def gen_safety(rng, k, n):
    """Plant an assignment first; every rule is then forced to hold under it:
    if all three literals are false, one random literal is flipped."""
    m = round(_ratio_for(k, rng) * n)
    planted = {j: rng.randint(0, 1) for j in range(1, n + 1)}
    rules = []
    for _ in range(m):
        vs = rng.sample(range(1, n + 1), 3)
        lits = [v * rng.choice((1, -1)) for v in vs]
        if not any((planted[abs(l)] == 1) == (l > 0) for l in lits):
            i = rng.randrange(3)
            lits[i] = -lits[i]
        rules.append(lits)
    return rules, planted


# ================================================================== rations
def gen_rations(rng, n):
    """Planted subset chosen first; the target IS its sum, so a selection
    summing exactly to the target exists by construction."""
    values = [rng.randint(1, 1000) for _ in range(n)]
    chosen = set(rng.sample(range(n), rng.randint(2, max(2, n // 2))))
    target = sum(values[i] for i in chosen)
    return values, chosen, target


# ============================================================ module entry
def generate(seed, k, tier, scenario, cfg):
    rng = rng_for(seed, k, "m3")
    out = {}

    pts, tour = gen_sites_and_tour(rng, cfg["n_sites"], tier)
    out["sites"] = [dict(site_no=i, x=p[0], y=p[1]) for i, p in enumerate(pts)]
    out["tour"] = [dict(step=s, site_no=v) for s, v in enumerate(tour)]

    dims = gen_pipeline(rng, cfg["n_stages"])
    out["pipeline_dims"] = [dict(idx=i, dim=d) for i, d in enumerate(dims)]

    prices = gen_drum(rng, cfg["drum_len"])
    out["drum_prices"] = [dict(length=j + 1, price=p) for j, p in enumerate(prices)]

    cover, edges = gen_sensors(rng, cfg["sensor_nodes"])
    out["sensor_edges"] = [dict(u=u, v=v) for u, v in edges]
    out["sensor_cover"] = [dict(node=c) for c in cover]

    rules, planted = gen_safety(rng, k, cfg["safety_vars"])
    out["safety_rules"] = [dict(rule_no=i + 1, lit_1=r[0], lit_2=r[1], lit_3=r[2])
                           for i, r in enumerate(rules)]
    out["safety_planted"] = [dict(switch=j, value=v) for j, v in sorted(planted.items())]

    values, chosen, target = gen_rations(rng, cfg["n_rations"])
    out["rations"] = [dict(item=i, value=v, planted=int(i in chosen))
                      for i, v in enumerate(values)]
    out["_rations_target"] = target          # consumed by finish_case
    return out


# ========================================================== cases / claims
def _pick_capacity(crates, k, tier, rng):
    """Capacity must be 10%-70% of total weight.  On tier S we prefer a
    capacity where value-per-kg greedy is NOT optimal (variety rule 1); for
    trap 47 we choose the capacity where greedy does worst."""
    W = sum(c["weight"] for c in crates)
    lo, hi = max(1, -(-W // 10)), (7 * W) // 10
    if k == 47:
        step = max(1, (hi - lo) // 120)
        best_cap, best_ratio = lo, None
        for cap in range(lo, hi + 1, step):
            opt = knapsack_dp(crates, cap)
            ratio = greedy_vpk(crates, cap) / opt if opt else 1
            if best_ratio is None or ratio < best_ratio:
                best_cap, best_ratio = cap, ratio
        return best_cap
    if tier == "S":
        caps = list(range(lo, hi + 1))
        rng.shuffle(caps)
        for cap in caps[:80]:
            if greedy_vpk(crates, cap) < knapsack_dp(crates, cap):
                return cap
    return rng.randint(lo, hi)


def _pick_targets(locations, roads, k, tier, rng):
    """Three distinct shelters/hospitals (not the HQ).  On tier S and on trap
    48 we put first the targets whose fewest-roads routes are costlier than a
    cheapest route (variety rule 2 / trap 48 needs ratio >= 1.5)."""
    cands = [l["loc_id"] for l in locations if l["type"] in ("S", "H") and l["loc_id"] != 0]
    if len(cands) < 3:
        raise ValueError("need at least 3 shelters/hospitals besides the HQ")
    rng.shuffle(cands)
    if tier == "S" or k == 48:
        penalty = {l["loc_id"]: l["penalty"] for l in locations}
        dist, hops, hcost = route_stats(len(locations), roads, penalty)
        if k == 48:
            good = [t for t in cands if 2 * hcost[t] >= 3 * dist[t]]
        else:
            good = [t for t in cands if hcost[t] > dist[t]]
        cands = good + [t for t in cands if t not in good]
    return cands[:3]


def finish_case(seed, k, tier, scenario, cfg, rows):
    """rows: everything produced so far for this case (without case_id).
    Returns {'cases': [row], 'claims': [row] on tier S}."""
    rng = rng_for(seed, k, "m3-finish")
    out = {}
    crates = rows["crates"]
    targets = _pick_targets(rows["locations"], rows["roads"], k, tier, rng)

    a, b = rows["radio_reports"][0]["report_a"], rows["radio_reports"][0]["report_b"]
    d = edit_distance(a, b)
    edit_bound = d + rng.randint(0, min(2, len(a) + len(b) - d))

    pts = [(s["x"], s["y"]) for s in rows["sites"]]
    order = [t["site_no"] for t in sorted(rows["tour"], key=lambda t: t["step"])]
    tour_length = closed_length(pts, order)

    capacity = _pick_capacity(crates, k, tier, rng)
    out["cases"] = [dict(
        group_seed=seed, case_no=k, tier=tier, scenario=scenario, capacity=capacity,
        target_0=targets[0], target_1=targets[1], target_2=targets[2],
        edit_bound=edit_bound, tour_length=tour_length,
        sensor_nodes=cfg["sensor_nodes"], sensor_k=len(rows["sensor_cover"]),
        safety_vars=cfg["safety_vars"], rations_target=rows["_rations_target"])]

    if tier == "S":
        wc, wv = windows_exhaustive(rows["windows"])
        edges = [(e["u"], e["v"]) for e in rows["sensor_edges"]]
        prices = [p["price"] for p in sorted(rows["drum_prices"], key=lambda p: p["length"])]
        out["claims"] = [dict(
            cargo_opt=cargo_exhaustive(crates, capacity), window_count_opt=wc,
            window_value_opt=wv, drum_opt=drum_exhaustive(prices),
            tour_opt=tour_exhaustive(pts),
            cover_min=cover_exhaustive(cfg["sensor_nodes"], edges))]
    return out
