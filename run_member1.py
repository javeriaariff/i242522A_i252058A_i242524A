"""Run Member 1's algorithms on one case in cases.xlsx.

Example:
    python run_member1.py --workbook cases.xlsx --case 123-00
"""
import argparse
import os
import sys
from openpyxl import load_workbook

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, "algorithms"))

from member1.inventory import knapsack_with_items, greedy_by_value_per_kg
from member1.routing import route_report
from member1.network import kruskal_mst


def read_sheet_rows(workbook, sheet_name):
    worksheet = workbook[sheet_name]
    headers = [cell.value for cell in worksheet[1]]
    rows = []
    for values in worksheet.iter_rows(min_row=2, values_only=True):
        if values[0] is None:
            continue
        rows.append(dict(zip(headers, values)))
    return rows


def main():
    parser = argparse.ArgumentParser(description="Run Member 1 LIFELINE algorithms")
    parser.add_argument("--workbook", default="cases.xlsx")
    parser.add_argument("--case", required=True, help="case id, e.g. 123-00")
    args = parser.parse_args()

    wb = load_workbook(args.workbook, data_only=True)
    tables = {
        name: read_sheet_rows(wb, name)
        for name in ("cases", "crates", "locations", "roads", "waves")
    }

    case_rows = [r for r in tables["cases"] if r["case_id"] == args.case]
    if not case_rows:
        raise SystemExit(f"Case {args.case!r} was not found in {args.workbook}")
    case = case_rows[0]

    def belonging_to_case(sheet):
        return [r for r in tables[sheet] if r["case_id"] == args.case]

    crates = belonging_to_case("crates")
    locations = belonging_to_case("locations")
    roads = belonging_to_case("roads")
    waves = belonging_to_case("waves")

    capacity = case["capacity"]
    best_value, selected_ids = knapsack_with_items(crates, capacity)
    greedy_value, _greedy_ids = greedy_by_value_per_kg(crates, capacity)

    closed = {w["road_no"] for w in waves}
    targets = [case["target_0"], case["target_1"], case["target_2"]]
    routes = route_report(locations, roads, targets, 0, closed)
    network = kruskal_mst(locations, roads, 0, closed)

    print("=" * 65)
    print(f"LIFELINE / MEMBER 1 RESULTS: {args.case}")
    print("=" * 65)

    print("\nMODULE A — RELIEF INVENTORY")
    print(f"Truck capacity: {capacity}")
    print(f"Optimal total value: {best_value}")
    print(f"Selected crate IDs: {selected_ids}")
    print(f"Greedy baseline value: {greedy_value}")

    print("\nMODULE B — ROUTE PLANNING")
    print(f"Closed road IDs: {sorted(closed)}")
    print(f"Reachable locations: {len(routes['reachable_locations'])}/{len(locations)}")
    for target, result in routes["targets"].items():
        print(f"\nTarget location {target}:")
        print(f"  Cheapest cost: {result['cheapest_cost']}")
        print(f"  Cheapest path: {result['cheapest_path']}")
        print(f"  Fewest roads: {result['fewest_roads']}")
        print(f"  Fewest-road path: {result['fewest_roads_path']}")

    print("\nMODULE F — NETWORK PLANNING (KRUSKAL MST)")
    print(f"Reachable locations: {len(network['reachable_locations'])}")
    print(f"Roads selected: {len(network['roads'])}")
    print(f"Total cable cost: {network['total_cable']}")
    print(f"Spanning tree complete: {network['is_spanning_tree']}")


if __name__ == "__main__":
    main()
