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
