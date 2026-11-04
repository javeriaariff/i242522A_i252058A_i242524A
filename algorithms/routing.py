"""Module B: Route Planning.

Road travel cost is directional:
    cost(u -> v) = road.minutes + penalty[v]
A closed road cannot be used. The module returns cheapest routes, reachability,
and a route using the fewest roads.
"""
import heapq
from collections import deque


def build_adjacency(locations, roads, closed_road_ids=None):
    """Build adjacency lists, omitting roads whose road_no is closed."""
    closed = set(closed_road_ids or [])
    penalties = {loc["loc_id"]: loc["penalty"] for loc in locations}
    n = len(locations)
    adjacency = [[] for _ in range(n)]

    for road in roads:
        if road["road_no"] in closed:
            continue

        u, v = road["u"], road["v"]
        minutes = road["minutes"]

        # Travel from u to v pays the destination v's penalty.
        adjacency[u].append((v, minutes + penalties[v], road["road_no"]))
        # Travel from v to u pays the destination u's penalty.
        adjacency[v].append((u, minutes + penalties[u], road["road_no"]))

    return adjacency


def dijkstra(locations, roads, source=0, closed_road_ids=None):
    """Return cheapest costs and predecessor nodes from source.

    All edge costs are positive, so Dijkstra's algorithm is appropriate.
    Time: O((V + E) log V) using a binary heap.
    Space: O(V + E).
    """
    adjacency = build_adjacency(locations, roads, closed_road_ids)
    n = len(locations)
    infinity = float("inf")

    distance = [infinity] * n
    previous = [None] * n
    distance[source] = 0

    priority_queue = [(0, source)]

    while priority_queue:
        current_cost, u = heapq.heappop(priority_queue)

        if current_cost != distance[u]:
            continue

        for v, edge_cost, _road_id in adjacency[u]:
            new_cost = current_cost + edge_cost

            if new_cost < distance[v]:
                distance[v] = new_cost
                previous[v] = u
                heapq.heappush(priority_queue, (new_cost, v))

    return distance, previous


def reconstruct_path(previous, source, destination):
    """Reconstruct a source-to-destination path; return [] if unreachable."""
    if source == destination:
        return [source]

    path = []
    current = destination

    while current is not None:
        path.append(current)
        if current == source:
            path.reverse()
            return path
        current = previous[current]

    return []


def fewest_roads(locations, roads, source=0, closed_road_ids=None):
    """BFS for the route containing the fewest roads.

    Returns (hop_count, predecessor). BFS is valid because every road counts
    as one edge, regardless of its travel minutes.
    Time: O(V + E); space: O(V + E).
    """
    adjacency = build_adjacency(locations, roads, closed_road_ids)
    n = len(locations)
    hops = [-1] * n
    previous = [None] * n

    hops[source] = 0
    queue = deque([source])

    while queue:
        u = queue.popleft()

        for v, _cost, _road_id in adjacency[u]:
            if hops[v] == -1:
                hops[v] = hops[u] + 1
                previous[v] = u
                queue.append(v)

    return hops, previous


def route_report(locations, roads, targets, source=0, closed_road_ids=None):
    """Produce all route-planning outputs for the relief-command engine."""
    cheapest_cost, cheapest_previous = dijkstra(
        locations, roads, source, closed_road_ids
    )
    hop_count, fewest_previous = fewest_roads(
        locations, roads, source, closed_road_ids
    )

    target_results = {}
    for target in targets:
        target_results[target] = {
            "cheapest_cost": cheapest_cost[target],
            "cheapest_path": reconstruct_path(
                cheapest_previous, source, target
            ),
            "fewest_roads": hop_count[target],
            "fewest_roads_path": (
                reconstruct_path(fewest_previous, source, target)
                if hop_count[target] != -1 else []
            ),
        }

    reachable = [
        loc["loc_id"] for loc in locations
        if cheapest_cost[loc["loc_id"]] != float("inf")
    ]

    return {
        "reachable_locations": reachable,
        "cheapest_costs": cheapest_cost,
        "fewest_road_counts": hop_count,
        "targets": target_results,
    }
