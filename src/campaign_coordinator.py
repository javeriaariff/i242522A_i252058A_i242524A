"""Campaign coordinator (Section 7.4).

Implemented here: the Member 1 chain  B (route) -> A (load) -> F (cable).
Other members' modules plug in through `extra_modules`: a dict
{name: callable(ctx) -> result}, called once per day with the day context.
The coordinator checks every constraint it can and never returns a
plausible-looking invalid answer: infeasible trips are reported as SKIPPED.
"""
from .decision_modules import module_a, module_b, module_f

DAYS = {
    1: ("Normal", "target_0"),
    2: ("Storm", "target_1"),
    3: ("Food shortage", "target_2"),
    4: ("Dangerous area", "target_0"),
    5: ("Medical emergency", "target_1"),
    6: ("Flood", "target_2"),
    7: ("Evacuation", "target_0"),
}
ALGOS = {
    "primary": {"A": "dp", "B": "dijkstra", "F": "kruskal"},
    "baseline": {"A": "greedy", "B": "bellman_ford", "F": "prim"},
}


def run_day(case, day, mode="primary", extra_modules=None, bf_limit=2_000_000):
    """Play one day on one loaded case. mode: 'primary' or 'baseline'."""
    algo = ALGOS[mode]
    event, tkey = DAYS[day]
    info = case["case"]
    target = info[tkey]
    out = {"case_id": case["case_id"], "day": day, "event": event, "mode": mode,
           "destination": target, "checks": []}

    roads, locs = module_b.apply_day_world(case["roads"], case["locations"], day)
    blocked = module_b.blocked_roads(case["waves"], day)
    out["blocked_roads"] = len(blocked)
    graph = module_b.build_graph(locs, roads, blocked)

    b_algo = algo["B"]
    if b_algo == "bellman_ford" and graph["V"] * len(roads) > bf_limit:
        b_algo = "dijkstra"                      # baseline too slow: documented fallback
        out["note"] = "Bellman-Ford skipped (V*E above limit); Dijkstra used"
    route = module_b.solve(graph, 0, target, b_algo)
    out["route"] = {k: route[k] for k in ("status", "cost", "route", "fewest_roads",
                                           "fewest_roads_route", "n_reachable")}
    out["route"]["algorithm"] = b_algo
    if route["status"] != "OK":
        out["status"] = "SKIPPED"
        out["reason"] = f"destination {target} unreachable under today's closures"
        out["load"] = None
        out["network"] = None
        out["checks"].append("destination reachable: NO -> trip skipped")
        return _extras(out, case, day, mode, extra_modules, route, graph)
    out["checks"].append("destination reachable: yes")
    out["checks"].append("route uses only open roads: " + str(_route_ok(graph, route)))

    if day <= 6:
        crates = module_a.apply_day_values(case["crates"], day)
        load = module_a.solve(crates, info["capacity"], algo["A"])
        out["load"] = {k: load[k] for k in ("algorithm", "status", "total_value", "total_weight",
                                              "capacity")}
        out["load"]["n_crates"] = len(load["selected"])
        out["load"]["selected"] = load["selected"]
        ok = load["total_weight"] <= info["capacity"]
        out["checks"].append(f"load within capacity ({load['total_weight']}/{info['capacity']}): {ok}")
        if load["status"] == "NOTHING_FITS":
            out["checks"].append("WARNING: no crate fits the truck")
    else:
        out["load"] = None
        out["checks"].append("day 7: no loading (evacuation)")

    net = module_f.solve(route["reachable"], roads, blocked, algo["F"])
    out["network"] = {k: net[k] for k in ("algorithm", "status", "total_cable", "n_nodes", "components")}
    out["network"]["n_roads"] = len(net["roads"])
    out["checks"].append(f"cable layout connects all {net['n_nodes']} reachable locations: {net['status'] == 'OK'}")
    out["status"] = "DONE"
    return _extras(out, case, day, mode, extra_modules, route, graph)


def _route_ok(graph, route):
    try:
        return module_b.route_cost(graph, route["route"]) == route["cost"]
    except ValueError:
        return False


def _extras(out, case, day, mode, extra_modules, route, graph):
    if extra_modules:
        ctx = {"case": case, "day": day, "mode": mode, "route": route, "graph": graph,
               "trip_made": out["status"] == "DONE"}
        out["extra"] = {name: fn(ctx) for name, fn in extra_modules.items()}
    return out


def run_campaign(case, mode="primary", extra_modules=None):
    """Seven days on one case. Returns the list of daily outcomes."""
    return [run_day(case, d, mode, extra_modules) for d in range(1, 8)]


def compare(primary_days, baseline_days):
    """Per-day difference primary vs baseline (value gained, cost, cable)."""
    rows = []
    for p, b in zip(primary_days, baseline_days):
        row = {"case_id": p["case_id"], "day": p["day"], "event": p["event"], "status": p["status"]}
        if p["status"] == "DONE":
            row["route_cost"] = (p["route"]["cost"], b["route"]["cost"])
            row["cable"] = (p["network"]["total_cable"], b["network"]["total_cable"])
            if p["load"]:
                row["value"] = (p["load"]["total_value"], b["load"]["total_value"])
        rows.append(row)
    return rows


def format_day(d):
    L = [f"  Day {d['day']} - {d['event']}  [{d['mode']}]  dest={d['destination']}  "
         f"closed roads={d['blocked_roads']}  -> {d['status']}"]
    r = d["route"]
    if r["status"] == "OK":
        path = r["route"]
        shown = path if len(path) <= 8 else path[:4] + ["..."] + path[-3:]
        L.append(f"    route ({r['algorithm']}): cost {r['cost']} min, {len(path) - 1} roads {shown}; "
                 f"fewest-roads route has {r['fewest_roads']} roads; reachable {r['n_reachable']}")
    else:
        L.append(f"    route: NONE - {d.get('reason')}")
    if d["load"]:
        l = d["load"]
        L.append(f"    load ({l['algorithm']}): value {l['total_value']}, weight {l['total_weight']}/{l['capacity']}, "
                 f"{l['n_crates']} crates")
    if d["network"]:
        n = d["network"]
        L.append(f"    cable ({n['algorithm']}): {n['total_cable']} over {n['n_roads']} roads, "
                 f"{n['n_nodes']} locations, components={n['components']}")
    for c in d["checks"]:
        L.append(f"    check: {c}")
    if d.get("note"):
        L.append(f"    note: {d['note']}")
    return "\n".join(L)

# ---- Member 2 part: what modules C and D do on one campaign day -------------
from src.decision_modules.module_c import (available_windows, weighted_interval_dp,
                                           earliest_finish_greedy, total_value, is_compatible)
from src.decision_modules.module_d import add_alarm, process_heap, process_scan


def member2_day(windows, incidents, day):
    """Apply the calendar rules for modules C and D on one day (1..7).
    Rules: windows with (window_id + day) % 5 == 0 are unavailable; Day 2 adds a priority-9
    alarm and Day 5 a priority-10 alarm at tick 0 (for that day only).
    Returns a dict with the decisions, the baseline results and the checks."""
    avail = available_windows(windows, day)
    best_value, ids = weighted_interval_dp(avail, "value")
    best_count, ids_count = weighted_interval_dp(avail, "count")
    greedy_count, greedy_ids = earliest_finish_greedy(avail)
    alarms = list(incidents)
    if day == 2:
        alarms = add_alarm(alarms, 9)
    elif day == 5:
        alarms = add_alarm(alarms, 10)
    hs, ss = {}, {}
    order = process_heap(alarms, hs)
    baseline_order = process_scan(alarms, ss)
    return {
        "day": day, "windows_available": len(avail), "windows_removed": len(windows) - len(avail),
        "schedule_value": best_value, "schedule_ids": ids,
        "schedule_count": best_count,
        "greedy_count": greedy_count, "greedy_value": total_value(avail, greedy_ids),
        "value_gain_over_greedy": best_value - total_value(avail, greedy_ids),
        "compatible": is_compatible(avail, ids) and is_compatible(avail, ids_count),
        "alarms": len(alarms), "first_release": order[:3], "last_release_tick": order[-1][0] if order else None,
        "queue_matches_baseline": order == baseline_order,
        "heap_comparisons": hs.get("comparisons"), "scan_comparisons": ss.get("comparisons"),
    }
