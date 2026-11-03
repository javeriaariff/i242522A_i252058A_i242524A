"""The validator's OWN copy of the specification (Section 3).  It is typed
out separately from generator/common.py on purpose: if the generator and the
validator shared one table, a typo in it would pass both.
"""
SHEETS = [
    ("cases", ["case_id", "group_seed", "case_no", "tier", "scenario", "capacity", "target_0",
               "target_1", "target_2", "edit_bound", "tour_length", "sensor_nodes", "sensor_k",
               "safety_vars", "rations_target"]),
    ("crates", ["case_id", "crate_id", "cat", "weight", "value", "expiry", "serial"]),
    ("locations", ["case_id", "loc_id", "type", "penalty"]),
    ("roads", ["case_id", "road_no", "u", "v", "minutes", "cable"]),
    ("waves", ["case_id", "wave_no", "road_no"]),
    ("radio_log", ["case_id", "part", "text"]),
    ("radio_patterns", ["case_id", "pattern_no", "pattern", "count"]),
    ("radio_reports", ["case_id", "report_a", "report_b"]),
    ("windows", ["case_id", "window_id", "start", "finish", "value"]),
    ("incidents", ["case_id", "alarm_id", "tick", "priority"]),
    ("sites", ["case_id", "site_no", "x", "y"]),
    ("tour", ["case_id", "step", "site_no"]),
    ("pipeline_dims", ["case_id", "idx", "dim"]),
    ("drum_prices", ["case_id", "length", "price"]),
    ("sensor_edges", ["case_id", "u", "v"]),
    ("sensor_cover", ["case_id", "node"]),
    ("safety_rules", ["case_id", "rule_no", "lit_1", "lit_2", "lit_3"]),
    ("safety_planted", ["case_id", "switch", "value"]),
    ("rations", ["case_id", "item", "value", "planted"]),
    ("claims", ["case_id", "cargo_opt", "window_count_opt", "window_value_opt", "drum_opt",
                "tour_opt", "cover_min"]),
]

# Columns that must be stored as text; every other column must be an integer.
TEXT_COLS = {
    "cases": {"case_id", "tier"},
    "locations": {"case_id", "type"},
    "radio_log": {"case_id", "text"},
    "radio_patterns": {"case_id", "pattern"},
    "radio_reports": {"case_id", "report_a", "report_b"},
}
ALPHABET = set("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-")

RANGES = {
    "S": dict(crates=(8, 20), V=(6, 12), waves=(2, 5), log=(200, 500), report=(10, 30),
              windows=(8, 20), alarms=(10, 40), sites=(5, 9), stages=(4, 8), drum=(5, 14),
              sensors=(6, 14), svars=(6, 15), rations=(8, 20)),
    "M": dict(crates=(40, 200), V=(30, 150), waves=(2, 5), log=(2000, 10000), report=(30, 150),
              windows=(50, 300), alarms=(200, 1000), sites=(10, 16), stages=(15, 60),
              drum=(40, 200), sensors=(20, 40), svars=(20, 50), rations=(24, 40)),
    "L": dict(crates=(500, 1500), V=(500, 2000), waves=(2, 5), log=(20000, 100000),
              report=(200, 1000), windows=(1000, 3000), alarms=(2000, 5000), sites=(200, 500),
              stages=(100, 300), drum=(500, 2000), sensors=(100, 400), svars=(20, 50),
              rations=(50, 100)),
}
TRAP_RANGES = {46: dict(crates=(1500, 3000)), 47: dict(crates=(12, 60)),
               48: dict(V=(1500, 3000)), 49: dict(log=(50000, 100000))}

# (sheet, column) -> inclusive integer range
VALUE_RANGES = {
    ("crates", "cat"): (0, 4), ("crates", "weight"): (1, 20), ("crates", "value"): (10, 100),
    ("crates", "expiry"): (0, 999), ("crates", "serial"): (10_000_000, 99_999_999),
    ("roads", "minutes"): (1, 60), ("roads", "cable"): (1, 100),
    ("windows", "start"): (0, 1439), ("windows", "finish"): (1, 1440),
    ("windows", "value"): (1, 100), ("incidents", "priority"): (1, 10),
    ("sites", "x"): (0, 999), ("sites", "y"): (0, 999), ("pipeline_dims", "dim"): (2, 100),
    ("drum_prices", "price"): (1, 500), ("rations", "value"): (1, 1000),
    ("rations", "planted"): (0, 1), ("safety_planted", "value"): (0, 1),
}


def tier_of(k):
    return "S" if k < 20 else "M" if k < 40 else "L" if k < 46 else "X"


def ranges_for(k):
    r = dict(RANGES["L" if tier_of(k) == "X" else tier_of(k)])
    r.update(TRAP_RANGES.get(k, {}))
    return r
