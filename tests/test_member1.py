"""Small unit tests for Member 1's algorithms. Run: python -m unittest discover -s tests."""
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "algorithms"))

from algorithms.inventory import knapsack_dp, knapsack_with_items, greedy_by_value_per_kg
from algorithms.routing import dijkstra, fewest_roads
from algorithms.network import kruskal_mst


class Member1AlgorithmTests(unittest.TestCase):
    def setUp(self):
        self.crates = [
            {"crate_id": 1, "weight": 10, "value": 60},
            {"crate_id": 2, "weight": 20, "value": 100},
            {"crate_id": 3, "weight": 30, "value": 120},
        ]

    def test_knapsack_optimum(self):
        self.assertEqual(knapsack_dp(self.crates, 50), 220)

    def test_knapsack_reconstructs_items(self):
        value, ids = knapsack_with_items(self.crates, 50)
        self.assertEqual(value, 220)
        self.assertEqual(set(ids), {2, 3})

    def test_greedy_is_baseline_not_optimum(self):
        greedy, _ = greedy_by_value_per_kg(self.crates, 50)
        self.assertEqual(greedy, 160)

    def test_dijkstra_uses_cheapest_route(self):
        locations = [
            {"loc_id": 0, "penalty": 0},
            {"loc_id": 1, "penalty": 0},
            {"loc_id": 2, "penalty": 0},
            {"loc_id": 3, "penalty": 0},
        ]
        roads = [
            {"road_no": 0, "u": 0, "v": 1, "minutes": 60, "cable": 4},
            {"road_no": 1, "u": 1, "v": 3, "minutes": 60, "cable": 4},
            {"road_no": 2, "u": 0, "v": 2, "minutes": 1, "cable": 2},
            {"road_no": 3, "u": 2, "v": 3, "minutes": 1, "cable": 2},
        ]
        distance, _ = dijkstra(locations, roads)
        self.assertEqual(distance[3], 2)

    def test_bfs_fewest_roads(self):
        locations = [{"loc_id": i, "penalty": 0} for i in range(4)]
        roads = [
            {"road_no": 0, "u": 0, "v": 1, "minutes": 1, "cable": 1},
            {"road_no": 1, "u": 1, "v": 3, "minutes": 1, "cable": 1},
            {"road_no": 2, "u": 0, "v": 2, "minutes": 1, "cable": 1},
            {"road_no": 3, "u": 2, "v": 3, "minutes": 1, "cable": 1},
        ]
        hops, _ = fewest_roads(locations, roads)
        self.assertEqual(hops[3], 2)

    def test_kruskal_mst_cost(self):
        locations = [{"loc_id": i, "penalty": 0} for i in range(3)]
        roads = [
            {"road_no": 0, "u": 0, "v": 1, "minutes": 1, "cable": 5},
            {"road_no": 1, "u": 1, "v": 2, "minutes": 1, "cable": 3},
            {"road_no": 2, "u": 0, "v": 2, "minutes": 1, "cable": 10},
        ]
        result = kruskal_mst(locations, roads)
        self.assertEqual(result["total_cable"], 8)
        self.assertTrue(result["is_spanning_tree"])


if __name__ == "__main__":
    unittest.main()
