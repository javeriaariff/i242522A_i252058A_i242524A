"""Module F: Network Planning using Kruskal's Minimum Spanning Tree.

The cable field is the edge weight. Closed roads are unavailable. We first
find the locations reachable from HQ, then find a minimum spanning tree over
that reachable part of the network.
"""


class DisjointSet:
    """Union-Find structure with path compression and union by rank."""

    def __init__(self, n):
        self.parent = list(range(n))
        self.rank = [0] * n

    def find(self, item):
        if self.parent[item] != item:
            self.parent[item] = self.find(self.parent[item])
        return self.parent[item]

    def union(self, a, b):
        root_a = self.find(a)
        root_b = self.find(b)

        if root_a == root_b:
            return False

        if self.rank[root_a] < self.rank[root_b]:
            root_a, root_b = root_b, root_a

        self.parent[root_b] = root_a

        if self.rank[root_a] == self.rank[root_b]:
            self.rank[root_a] += 1

        return True


def reachable_from_source(number_of_locations, roads, source=0,
                          closed_road_ids=None):
    """Return all vertices reachable using roads that are not closed."""
    closed = set(closed_road_ids or [])
    adjacency = [[] for _ in range(number_of_locations)]

    for road in roads:
        if road["road_no"] in closed:
            continue
        u, v = road["u"], road["v"]
        adjacency[u].append(v)
        adjacency[v].append(u)

    seen = {source}
    stack = [source]

    while stack:
        u = stack.pop()
        for v in adjacency[u]:
            if v not in seen:
                seen.add(v)
                stack.append(v)

    return seen


def kruskal_mst(locations, roads, source=0, closed_road_ids=None):
    """Return a minimum-cable spanning tree for HQ's reachable component.

    Time: O(E log E) for sorting the roads.
    Space: O(V + E).

    If closures split the network, the result spans only the component
    reachable from the source, as required by the phrase 'all reachable
    locations'.
    """
    n = len(locations)
    closed = set(closed_road_ids or [])
    reachable = reachable_from_source(n, roads, source, closed)

    candidates = [
        road for road in roads
        if road["road_no"] not in closed
        and road["u"] in reachable
        and road["v"] in reachable
    ]
    candidates.sort(key=lambda road: (road["cable"], road["road_no"]))

    dsu = DisjointSet(n)
    chosen = []
    total_cable = 0

    for road in candidates:
        if dsu.union(road["u"], road["v"]):
            chosen.append(road)
            total_cable += road["cable"]

            if len(chosen) == len(reachable) - 1:
                break

    return {
        "reachable_locations": sorted(reachable),
        "roads": chosen,
        "total_cable": total_cable,
        "is_spanning_tree": len(chosen) == max(0, len(reachable) - 1),
    }
