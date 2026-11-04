"""MEMBER 1 MODULE: crates, locations, roads, waves.
"""
from math import ceil
from common import rng_for

PENALTIES = (0, 1, 2, 4, 6)


def _crate_categories(rng, n, scenario):
    """Return categories while guaranteeing each scenario's required ratio."""
    cats = [rng.randint(0, 4) for _ in range(n)]

    if scenario == 1:       # Delta Flood: >=55% food/water
        required = ceil(0.55 * n)
        selected = list(range(n))
        rng.shuffle(selected)
        for i in selected[:required]:
            cats[i] = rng.choice((0, 1))

    elif scenario == 2:     # Earthquake: >=45% medicine/tools
        required = ceil(0.45 * n)
        selected = list(range(n))
        rng.shuffle(selected)
        for i in selected[:required]:
            cats[i] = rng.choice((2, 3))

    elif scenario == 4:     # Urban Flash Flood: rare equipment >=10%
        required = ceil(0.10 * n)
        selected = list(range(n))
        rng.shuffle(selected)
        for i in selected[:required]:
            cats[i] = 4

    elif scenario == 6:     # Outbreak Camp: >=55% water/medicine
        required = ceil(0.55 * n)
        selected = list(range(n))
        rng.shuffle(selected)
        for i in selected[:required]:
            cats[i] = rng.choice((1, 2))

    return cats


def _make_crates(rng, k, scenario, n):
    """Create crate records. Cases 46 and 47 have deliberately hostile data."""
    cats = _crate_categories(rng, n, scenario)
    serials = rng.sample(range(10_000_000, 100_000_000), n)

    # Trap 47: one high-density item is selected first by the greedy method.
    # It leaves too little capacity for either of the two better combined items.
    if k == 47:
        crates = [
            dict(crate_id=1, cat=cats[0], weight=11, value=20,
                 expiry=100, serial=serials[0]),
            dict(crate_id=2, cat=cats[1], weight=10, value=18,
                 expiry=200, serial=serials[1]),
            dict(crate_id=3, cat=cats[2], weight=10, value=18,
                 expiry=300, serial=serials[2]),
        ]
        for i in range(3, n):
            crates.append(dict(crate_id=i + 1, cat=cats[i], weight=15,
                               value=10, expiry=rng.randint(0, 999),
                               serial=serials[i]))
        return crates

    # Trap 46: in crate_id order, at least three fields are monotone.
    if k == 46:
        weights = sorted(rng.randint(1, 20) for _ in range(n))
        values = sorted(rng.randint(10, 100) for _ in range(n))
        expiries = sorted(rng.randint(0, 999) for _ in range(n))
        serials.sort()
        return [
            dict(crate_id=i + 1, cat=cats[i], weight=weights[i],
                 value=values[i], expiry=expiries[i], serial=serials[i])
            for i in range(n)
        ]

    return [
        dict(crate_id=i + 1, cat=cats[i], weight=rng.randint(1, 20),
             value=rng.randint(10, 100), expiry=rng.randint(0, 999),
             serial=serials[i])
        for i in range(n)
    ]


def _make_locations(rng, V, scenario, k):
    """Location 0 is always HQ. Keep three clear relief targets.

    For scenario 5 and trap 48, exactly three non-HQ S/H locations are used,
    so the target picker must include the deliberately difficult destination.
    """
    types = ["D"] + ["J"] * (V - 1)

    if k == 48:
        # Trap 48's difficult target is location 500.
        types[1] = "S"
        types[2] = "H"
        types[500] = "S"
    elif scenario == 5:
        types[1], types[2], types[V - 1] = "S", "H", "S"
    else:
        types[1], types[2], types[3] = "S", "H", "S"

    penalties = [0] + [rng.choice(PENALTIES) for _ in range(V - 1)]

    if scenario == 1 and k < 46:
        # At least 40% of all locations must have penalty >= 2.
        need = ceil(0.40 * V)
        eligible = list(range(1, V))
        rng.shuffle(eligible)
        for loc in eligible[:need]:
            penalties[loc] = rng.choice((2, 4, 6))

    # Make the path costs in the deliberately planted route example clear.
    if scenario != 5 and k != 48 and V >= 5:
        # The expensive two-road route is 0-1-3; the cheap three-road route
        # is 0-2-4-3. The high-cost edges are assigned in _make_roads.
        pass

    return [
        dict(loc_id=i, type=types[i], penalty=penalties[i])
        for i in range(V)
    ]


def _add_edge(edges, u, v, minutes, cable, rng):
    if u == v:
        return
    a, b = min(u, v), max(u, v)
    if (a, b) not in edges:
        edges[(a, b)] = (minutes, cable)


def _make_route_gadget(rng, V):
    """A 2-road expensive route competes with a 3-road cheap route.

    This gives a guaranteed difference between the fewest-roads route and
    the cheapest route. It is used in tier-S cases for variety rule 2.
    """
    edges = {}
    _add_edge(edges, 0, 1, 60, rng.randint(1, 100), rng)
    _add_edge(edges, 1, 3, 60, rng.randint(1, 100), rng)
    _add_edge(edges, 0, 2, 1, rng.randint(1, 100), rng)
    _add_edge(edges, 2, 4, 1, rng.randint(1, 100), rng)
    _add_edge(edges, 4, 3, 1, rng.randint(1, 100), rng)

    # Attach every other location to HQ. Extra edges will be added separately.
    for node in range(5, V):
        _add_edge(edges, 0, node, rng.randint(1, 60),
                  rng.randint(1, 100), rng)
    return edges


def _make_trap48_graph(rng, V):
    """Build a 500-edge expensive shortest-hop route and a 501-edge cheap route.

    The target is location 500. All remaining locations are attached as leaves
    to HQ, which keeps the two designed routes from receiving shortcuts.
    """
    target = 500
    edges = {}

    # Route A: 0 -> 1 -> ... -> 500 (500 roads, expensive).
    for node in range(0, target):
        _add_edge(edges, node, node + 1, 60, rng.randint(1, 100), rng)

    # Route B: 0 -> 501 -> ... -> 1000 -> 500 (501 roads, cheap).
    _add_edge(edges, 0, 501, 1, rng.randint(1, 100), rng)
    for node in range(501, 1000):
        _add_edge(edges, node, node + 1, 1, rng.randint(1, 100), rng)
    _add_edge(edges, 1000, target, 1, rng.randint(1, 100), rng)

    # Remaining vertices are leaves of HQ; they cannot create shortcuts.
    for node in range(1001, V):
        _add_edge(edges, 0, node, rng.randint(1, 60),
                  rng.randint(1, 100), rng)
    return edges


def _make_scenario5_graph(rng, V):
    """A path graph: degree <=2 and farthest node is V-1 roads away."""
    edges = {}
    for node in range(V - 1):
        _add_edge(edges, node, node + 1, rng.randint(1, 60),
                  rng.randint(1, 100), rng)
    return edges


def _make_general_graph(rng, V, scenario, k):
    """Build a connected graph with the required average-degree signature."""
    use_gadget = (V >= 5 and scenario != 5 and k < 46)
    edges = _make_route_gadget(rng, V) if use_gadget else {}

    # Cases without the route gadget still need a connected spanning tree.
    if not use_gadget and scenario != 5:
        for node in range(1, V):
            parent = rng.randrange(node)
            _add_edge(edges, parent, node, rng.randint(1, 60),
                      rng.randint(1, 100), rng)

    if scenario == 1:
        # Average degree 2.2..3.2 => E/V in 1.1..1.6.
        target_edges = max(V - 1, ceil(1.30 * V))
    elif scenario == 2:
        # Average degree 2.0..2.6 => E/V in 1.0..1.3.
        target_edges = max(V - 1, ceil(1.15 * V))
    elif scenario == 4:
        # Average degree at least 3.5 => E/V >= 1.75.
        target_edges = ceil(1.80 * V)
    elif scenario == 5:
        return _make_scenario5_graph(rng, V)
    else:
        target_edges = max(V - 1, ceil(1.35 * V))

    max_edges = min(3 * V, V * (V - 1) // 2)
    target_edges = min(target_edges, max_edges)

    # The route gadget edges are retained. Additional edges use high travel
    # times so they cannot make the deliberately cheap three-road route lose.
    while len(edges) < target_edges:
        u, v = rng.sample(range(V), 2)
        _add_edge(edges, u, v, 60, rng.randint(1, 100), rng)

    return edges


def _make_waves(rng, edges, n_waves, scenario, k, V):
    """Create disjoint closure waves, each within floor(E/4) roads."""
    road_ids = list(range(len(edges)))
    rng.shuffle(road_ids)

    if scenario in (1, 5) and k < 46:
        n_waves = max(3, n_waves)

    # For scenario 5, close the final road in the path. This disconnects
    # location V-1 from HQ after all closure waves are applied.
    special_road = len(edges) - 1 if scenario == 5 and k < 46 else None
    selected = []
    if special_road is not None:
        selected.append(special_road)
    for road_id in road_ids:
        if road_id not in selected and len(selected) < n_waves:
            selected.append(road_id)

    waves = []
    for index, road_id in enumerate(selected):
        waves.append(dict(wave_no=index + 1, road_no=road_id))
    return waves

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
