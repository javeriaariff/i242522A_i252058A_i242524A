"""Shared constants, size ranges and helpers for the LIFELINE generator.

Owner: Member 3.  Every module imports from here so that seeds, case ids,
tiers, scenarios and sizes are decided in exactly one place.
"""
import random
from fractions import Fraction

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-"   # 38 symbols

# The 20 sheets, in the required order, with their exact headers.
SHEETS = [
    ("cases", ["case_id", "group_seed", "case_no", "tier", "scenario", "capacity",
               "target_0", "target_1", "target_2", "edit_bound", "tour_length",
               "sensor_nodes", "sensor_k", "safety_vars", "rations_target"]),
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
    ("claims", ["case_id", "cargo_opt", "window_count_opt", "window_value_opt",
                "drum_opt", "tour_opt", "cover_min"]),
]
HEADERS = dict(SHEETS)

# Ranges by tier (Section 3 of the project statement).  Tier X uses tier L.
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
# Trap cases override one range each (Section 2).
TRAP_RANGES = {
    46: dict(crates=(1500, 3000)),
    47: dict(crates=(12, 60)),
    48: dict(V=(1500, 3000)),
    49: dict(log=(50000, 100000)),
}


def tier_of(k):
    if k < 20:
        return "S"
    if k < 40:
        return "M"
    if k < 46:
        return "L"
    return "X"


def scenario_of(k):
    return (k % 6) + 1


def case_id(seed, k):
    return f"{seed}-{k:02d}"


def rng_for(seed, k, salt=""):
    """Independent, reproducible random stream for (seed, case, module)."""
    return random.Random(f"lifeline|{seed}|{k}|{salt}")


def size_ranges(k):
    tier = tier_of(k)
    r = dict(RANGES["L" if tier == "X" else tier])
    r.update(TRAP_RANGES.get(k, {}))
    return r


def make_cfg(seed, k):
    """All sizes for case k.  Every module reads its sizes from here."""
    r = size_ranges(k)
    rng = rng_for(seed, k, "cfg")

    def d(key):
        lo, hi = r[key]
        return rng.randint(lo, hi)

    return dict(
        n_crates=d("crates"), V=d("V"), n_waves=d("waves"), log_len=d("log"),
        rep_len_a=d("report"), rep_len_b=d("report"), n_windows=d("windows"),
        n_alarms=d("alarms"), n_sites=d("sites"), n_stages=d("stages"),
        drum_len=d("drum"), sensor_nodes=d("sensors"), safety_vars=d("svars"),
        n_rations=d("rations"), ranges=r,
    )


# ----------------------------------------------------------------- helpers
def manhattan(p, q):
    return abs(p[0] - q[0]) + abs(p[1] - q[1])


def closed_length(pts, order):
    n = len(order)
    return sum(manhattan(pts[order[i]], pts[order[(i + 1) % n]]) for i in range(n))


def edit_distance(a, b):
    """Minimum insertions, deletions and replacements (rolling-row DP)."""
    prev = list(range(len(b) + 1))
    for i in range(1, len(a) + 1):
        cur = [i] + [0] * len(b)
        for j in range(1, len(b) + 1):
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1,
                         prev[j - 1] + (a[i - 1] != b[j - 1]))
        prev = cur
    return prev[-1]


def count_overlapping(text, pat):
    n, i = 0, text.find(pat)
    while i != -1:
        n += 1
        i = text.find(pat, i + 1)
    return n


def vpk(weight, value):
    """Value per kg as an exact fraction (no floating-point ties)."""
    return Fraction(value, weight)
