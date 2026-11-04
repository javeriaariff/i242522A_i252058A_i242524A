""" validator: V3, V4, graph/crate V7 signatures and V8 traps.
"""
import heapq
from collections import deque
from fractions import Fraction
from math import ceil


def _consecutive(rows, field, start):
    values = sorted(row[field] for row in rows)
    return values == list(range(start, start + len(values)))


def _connected(V, roads, closed=None):
    closed = set(closed or [])
    adjacency = [[] for _ in range(V)]
    for road in roads:
        if road["road_no"] in closed:
            continue
        adjacency[road["u"]].append(road["v"])
        adjacency[road["v"]].append(road["u"])

    seen = {0}
    queue = deque([0])
    while queue:
        u = queue.popleft()
        for v in adjacency[u]:
            if v not in seen:
                seen.add(v)
                queue.append(v)
    return seen, adjacency


def _route_metrics(case, source=0):
    """Independent Dijkstra + BFS calculation for the unclosed network.

    """
    locations = case.rows("locations")
    roads = case.rows("roads")
    V = len(locations)
    penalty = {loc["loc_id"]: loc["penalty"] for loc in locations}
    adjacency = [[] for _ in range(V)]

    for road in roads:
        u, v = road["u"], road["v"]
        minutes = road["minutes"]
        adjacency[u].append((v, minutes + penalty[v]))
        adjacency[v].append((u, minutes + penalty[u]))

    inf = float("inf")
    distance = [inf] * V
    distance[source] = 0
    heap = [(0, source)]

    while heap:
        cost, u = heapq.heappop(heap)
        if cost != distance[u]:
            continue
        for v, edge_cost in adjacency[u]:
            new_cost = cost + edge_cost
            if new_cost < distance[v]:
                distance[v] = new_cost
                heapq.heappush(heap, (new_cost, v))

    hops = [-1] * V
    fewest_cost = [inf] * V
    hops[source] = 0
    fewest_cost[source] = 0
    queue = deque([source])

    while queue:
        u = queue.popleft()
        for v, edge_cost in adjacency[u]:
            if hops[v] == -1:
                hops[v] = hops[u] + 1
                queue.append(v)
            if hops[v] == hops[u] + 1:
                fewest_cost[v] = min(
                    fewest_cost[v], fewest_cost[u] + edge_cost
                )

    return distance, hops, fewest_cost


# ------------------------------------------------------------ V3 identifiers
def v3_member1_identifiers(case):
    errs = []
    crates = case.rows("crates")
    locations = case.rows("locations")
    roads = case.rows("roads")
    waves = case.rows("waves")

    if not _consecutive(crates, "crate_id", 1):
        errs.append("V3: crate_id is not consecutive from 1")
    if not _consecutive(locations, "loc_id", 0):
        errs.append("V3: loc_id is not consecutive from 0")
    if not _consecutive(roads, "road_no", 0):
        errs.append("V3: road_no is not consecutive from 0")

    if locations:
        if locations[0]["loc_id"] != 0 or locations[0]["type"] != "D":
            errs.append("V3: location 0 must be the HQ depot")
        if locations[0]["penalty"] != 0:
            errs.append("V3: HQ penalty must be 0")

    valid_locations = {loc["loc_id"] for loc in locations}
    seen_pairs = set()

    for road in roads:
        u, v = road["u"], road["v"]
        if u >= v:
            errs.append(f"V3: road {road['road_no']} must have u < v")
            break
        if u not in valid_locations or v not in valid_locations:
            errs.append(f"V3: road {road['road_no']} references a missing location")
            break
        pair = (u, v)
        if pair in seen_pairs:
            errs.append(f"V3: repeated road endpoint pair {pair}")
            break
        seen_pairs.add(pair)

    road_ids = {road["road_no"] for road in roads}
    for wave in waves:
        if wave["road_no"] not in road_ids:
            errs.append(f"V3: wave {wave['wave_no']} references missing road {wave['road_no']}")
            break

    return errs

def v4_network_and_waves(case):
    errs = []
    V = len(case.rows("locations"))
    roads = case.rows("roads")
    waves = case.rows("waves")

    if V == 0:
        return ["V4: no locations exist"]

    seen, _adj = _connected(V, roads)
    if len(seen) != V:
        errs.append(f"V4: network is disconnected before closures ({len(seen)}/{V} reachable)")

    grouped = {}
    used_roads = set()
    for wave in waves:
        wave_no = wave["wave_no"]
        road_no = wave["road_no"]
        grouped.setdefault(wave_no, []).append(road_no)
        if road_no in used_roads:
            errs.append(f"V4: road {road_no} appears in more than one closure wave")
            break
        used_roads.add(road_no)

    max_size = max(1, len(roads) // 4)
    for wave_no, ids in grouped.items():
        if not 1 <= len(ids) <= max_size:
            errs.append(
                f"V4: wave {wave_no} has {len(ids)} roads; allowed 1..{max_size}"
            )
            break

    wave_numbers = sorted(grouped)
    if wave_numbers and wave_numbers != list(range(1, len(wave_numbers) + 1)):
        errs.append("V4: wave_no values are not consecutive from 1")

    return errs


# --------------------------------------------------------- V7 signatures
def v7_member1_signatures(case):
    if case.k >= 46:
        return []  # The four trap cases waive their story signatures.

    errs = []
    scenario = case.scenario
    V = len(case.rows("locations"))
    E = len(case.rows("roads"))
    average_degree = (2 * E / V) if V else 0
    crates = case.rows("crates")
    locations = case.rows("locations")
    waves = case.rows("waves")

    if scenario == 1:
        if not 2.2 <= average_degree <= 3.2:
            errs.append(f"V7: Delta Flood average degree {average_degree:.2f}, expected 2.2..3.2")
        penalized = sum(1 for loc in locations if loc["penalty"] >= 2)
        if penalized < ceil(0.40 * V):
            errs.append(f"V7: Delta Flood has {penalized}/{V} locations with penalty >=2; need 40%")
        if len({w["wave_no"] for w in waves}) < 3:
            errs.append("V7: Delta Flood needs at least 3 closure waves")
        food_water = sum(1 for c in crates if c["cat"] in (0, 1))
        if food_water < ceil(0.55 * len(crates)):
            errs.append("V7: Delta Flood needs at least 55% food/water crates")

    elif scenario == 2:
        if not 2.0 <= average_degree <= 2.6:
            errs.append(f"V7: Earthquake average degree {average_degree:.2f}, expected 2.0..2.6")
        medicine_tools = sum(1 for c in crates if c["cat"] in (2, 3))
        if medicine_tools < ceil(0.45 * len(crates)):
            errs.append("V7: Earthquake needs at least 45% medicine/tool crates")

    elif scenario == 4:
        if average_degree < 3.5:
            errs.append(f"V7: Urban Flash Flood average degree {average_degree:.2f}, expected >=3.5")
        if case.tier in ("M", "L"):
            rare = sum(1 for c in crates if c["cat"] == 4)
            if rare < ceil(0.10 * len(crates)):
                errs.append("V7: Urban Flash Flood needs at least 10% rare crates on M/L")

    elif scenario == 5:
        if average_degree > 2.4:
            errs.append(f"V7: Landslide average degree {average_degree:.2f}, expected <=2.4")
        adjacency = [[] for _ in range(V)]
        for road in case.rows("roads"):
            adjacency[road["u"]].append(road["v"])
            adjacency[road["v"]].append(road["u"])
        if any(len(neighbors) > 4 for neighbors in adjacency):
            errs.append("V7: Landslide has a location with more than 4 roads")

        # Farthest shortest-path distance from HQ, measured in number of roads.
        distances = [-1] * V
        distances[0] = 0
        queue = deque([0])
        while queue:
            u = queue.popleft()
            for v in adjacency[u]:
                if distances[v] == -1:
                    distances[v] = distances[u] + 1
                    queue.append(v)
        farthest = max(distances) if distances else 0
        if farthest < V // 4:
            errs.append(f"V7: Landslide farthest location is {farthest} roads away; need >= {V // 4}")
        if len({w["wave_no"] for w in waves}) < 3:
            errs.append("V7: Landslide needs at least 3 closure waves")

        closed = {w["road_no"] for w in waves}
        reachable_after, _ = _connected(V, case.rows("roads"), closed)
        targets = [
            case.row["target_0"], case.row["target_1"], case.row["target_2"]
        ]
        if all(target in reachable_after for target in targets):
            errs.append("V7: Landslide closure waves leave every target reachable from HQ")

    elif scenario == 6:
        medicine_water = sum(1 for c in crates if c["cat"] in (1, 2))
        if medicine_water < ceil(0.55 * len(crates)):
            errs.append("V7: Outbreak Camp needs at least 55% medicine/water crates")

    return errs


# ---------------------------------------------------------------------- V8
def _greedy_value_per_kg(crates, capacity):
    ordered = sorted(
        crates,
        key=lambda c: (-Fraction(c["value"], c["weight"]), c["crate_id"])
    )
    total_weight = 0
    total_value = 0
    for crate in ordered:
        if total_weight + crate["weight"] <= capacity:
            total_weight += crate["weight"]
            total_value += crate["value"]
    return total_value


def _knapsack_value(crates, capacity):
    dp = [0] * (capacity + 1)
    for crate in crates:
        for cap in range(capacity, crate["weight"] - 1, -1):
            dp[cap] = max(dp[cap], dp[cap - crate["weight"]] + crate["value"])
    return dp[capacity]


def v8_trap_cases(case):
    if case.k not in (46, 47, 48):
        return []

    errs = []
    crates = case.rows("crates")

    if case.k == 46:
        if not 1500 <= len(crates) <= 3000:
            errs.append("V8: case 46 needs 1,500..3,000 crates")
        fields = [
            [c["value"] for c in crates],
            [c["weight"] for c in crates],
            [c["expiry"] for c in crates],
            [c["serial"] for c in crates],
            [Fraction(c["value"], c["weight"]) for c in crates],
        ]
        monotone_count = 0
        for values in fields:
            increasing = all(values[i] <= values[i + 1] for i in range(len(values) - 1))
            decreasing = all(values[i] >= values[i + 1] for i in range(len(values) - 1))
            if increasing or decreasing:
                monotone_count += 1
        if monotone_count < 3:
            errs.append(f"V8: case 46 has only {monotone_count}/5 monotone crate fields; need >=3")

    elif case.k == 47:
        if not 12 <= len(crates) <= 60:
            errs.append("V8: case 47 needs 12..60 crates")
        capacity = case.row["capacity"]
        greedy = _greedy_value_per_kg(crates, capacity)
        optimum = _knapsack_value(crates, capacity)
        if optimum == 0 or 5 * greedy > 3 * optimum:
            errs.append(
                f"V8: case 47 greedy value {greedy} is more than 60% of optimum {optimum}"
            )

    elif case.k == 48:
        V = len(case.rows("locations"))
        if not 1500 <= V <= 3000:
            errs.append("V8: case 48 needs 1,500..3,000 locations")

        # Check the maximum shortest-path distance from HQ.
        _seen, adjacency = _connected(V, case.rows("roads"))
        distances = [-1] * V
        distances[0] = 0
        queue = deque([0])
        while queue:
            u = queue.popleft()
            for v in adjacency[u]:
                if distances[v] == -1:
                    distances[v] = distances[u] + 1
                    queue.append(v)
        if max(distances) < 500:
            errs.append(f"V8: case 48 longest HQ distance is {max(distances)} roads; need >=500")

        distance, hops, fewest_cost = _route_metrics(case)
        targets = [case.row["target_0"], case.row["target_1"], case.row["target_2"]]
        good = [
            target for target in targets
            if distance[target] != float("inf")
            and fewest_cost[target] != float("inf")
            and 2 * fewest_cost[target] >= 3 * distance[target]
        ]
        if not good:
            errs.append("V8: case 48 has no target whose fewest-road route costs >=1.5 times cheapest")

    return errs


PER_CASE = [
    v3_member1_identifiers,
    v4_network_and_waves,
    v7_member1_signatures,
    v8_trap_cases,
]
GLOBAL = []
