"""MEMBER 1 MODULE: crates, locations, roads, waves.

*** PLACEHOLDER ***  Produces structurally valid data only (right sheets,
columns, ranges, connected network, disjoint waves) so the whole pipeline can
run.  It does NOT satisfy the six signature rules, the variety rules or the
trap cases 46-48.  Member 1 replaces generate() but keeps this contract:

    generate(seed, case_no, tier, scenario, cfg) -> {sheet: [row dict, ...]}

Rows are dicts keyed by column name WITHOUT case_id (the runner adds it).
Sizes come from cfg: n_crates, V, n_waves.  Use common.rng_for(seed, k, "m1").

Contract with Member 3 (who picks capacity and targets afterwards):
  * at least 3 locations of type S or H besides the HQ (location 0);
  * for case 47 the crates must allow some capacity in 10%-70% of the total
    weight at which value-per-kg greedy gets <= 60% of the optimum;
  * for tier-S cases and case 48 the roads must make fewest-roads routes
    costlier than cheapest routes for some shelter/hospital.
"""
from common import rng_for

PENALTIES = [0, 1, 2, 4, 6]


def generate(seed, k, tier, scenario, cfg):
    rng = rng_for(seed, k, "m1")
    out = {}

    n = cfg["n_crates"]
    serials = rng.sample(range(10_000_000, 100_000_000), n)
    out["crates"] = [dict(crate_id=i + 1, cat=rng.randint(0, 4), weight=rng.randint(1, 20),
                          value=rng.randint(10, 100), expiry=rng.randint(0, 999),
                          serial=serials[i]) for i in range(n)]

    V = cfg["V"]
    types = ["D"] + ["S", "H", "S"] + [rng.choice("DSHJ") for _ in range(V - 4)]
    out["locations"] = [dict(loc_id=i, type=types[i],
                             penalty=0 if i == 0 else rng.choice(PENALTIES)) for i in range(V)]

    edges = {(rng.randrange(v), v) for v in range(1, V)}          # random tree
    target = rng.randint(V - 1, min(3 * V, V * (V - 1) // 2))
    while len(edges) < target:
        a, b = rng.sample(range(V), 2)
        edges.add((min(a, b), max(a, b)))
    edges = sorted(edges)
    out["roads"] = [dict(road_no=i, u=u, v=v, minutes=rng.randint(1, 60),
                         cable=rng.randint(1, 100)) for i, (u, v) in enumerate(edges)]

    E, nw = len(edges), cfg["n_waves"]
    ids = list(range(E))
    rng.shuffle(ids)
    pos, waves = 0, []
    for w in range(1, nw + 1):
        size = rng.randint(1, max(1, E // 4))
        size = max(1, min(size, E - pos - (nw - w)))
        waves += [dict(wave_no=w, road_no=r) for r in ids[pos:pos + size]]
        pos += size
    out["waves"] = waves
    return out
