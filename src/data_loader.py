
"""Dataset loading layer for master_release_v1 (one CSV per table).

Member 1: cases, crates, locations, roads, waves, claims.
Member 2: windows, incidents, radio.
Member 3: pipeline_dims, drum_prices, safety_rules, safety_planted,
          rations, sites, tour, sensor_edges, sensor_cover.
Shared: sampling, case loading and validation helpers.
"""

import csv
import os
import random


class DataError(Exception):
    """Raised when a dataset file is missing or invalid."""
    pass


# Required columns for all dataset tables.
TABLE_COLUMNS = {
    "cases": {
        "case_id", "group_seed", "case_no", "tier", "scenario",
        "capacity", "target_0", "target_1", "target_2",
        "edit_bound", "tour_length", "sensor_nodes", "sensor_k",
        "safety_vars", "rations_target"
    },
    "crates": {
        "case_id", "crate_id", "cat", "weight", "value", "expiry", "serial"
    },
    "locations": {
        "case_id", "loc_id", "type", "penalty"
    },
    "roads": {
        "case_id", "road_no", "u", "v", "minutes", "cable"
    },
    "waves": {
        "case_id", "wave_no", "road_no"
    },
    "claims": {
        "case_id", "cargo_opt", "window_count_opt",
        "window_value_opt", "drum_opt", "tour_opt", "cover_min"
    },

    # Member 3 tables
    "pipeline_dims": {
        "case_id", "idx", "dim"
    },
    "drum_prices": {
        "case_id", "length", "price"
    },
    "safety_rules": {
        "case_id", "rule_no", "lit_1", "lit_2", "lit_3"
    },
    "safety_planted": {
        "case_id", "switch", "value"
    },
    "rations": {
        "case_id", "item", "value", "planted"
    },
    "sites": {
        "case_id", "site_no", "x", "y"
    },
    "tour": {
        "case_id", "step", "site_no"
    },
    "sensor_edges": {
        "case_id", "u", "v"
    },
    "sensor_cover": {
        "case_id", "node"
    }
}


# Columns converted from CSV strings to integers.
INTEGER_COLUMNS = {
    "cases": {
        "group_seed", "case_no", "scenario", "capacity",
        "target_0", "target_1", "target_2", "edit_bound",
        "tour_length", "sensor_nodes", "sensor_k",
        "safety_vars", "rations_target"
    },
    "crates": {
        "crate_id", "cat", "weight", "value", "expiry", "serial"
    },
    "locations": {"loc_id", "penalty"},
    "roads": {"road_no", "u", "v", "minutes", "cable"},
    "waves": {"wave_no", "road_no"},
    "claims": {
        "cargo_opt", "window_count_opt", "window_value_opt",
        "drum_opt", "tour_opt", "cover_min"
    },

    # Member 3 tables
    "pipeline_dims": {"idx", "dim"},
    "drum_prices": {"length", "price"},
    "safety_rules": {"rule_no", "lit_1", "lit_2", "lit_3"},
    "safety_planted": {"switch", "value"},
    "rations": {"item", "value", "planted"},
    "sites": {"site_no", "x", "y"},
    "tour": {"step", "site_no"},
    "sensor_edges": {"u", "v"},
    "sensor_cover": {"node"}
}


def read_table(data_dir, table, case_ids=None):
    """Read a CSV table, retaining only requested case IDs.

    Returns:
        {case_id: [row, row, ...]}
    """
    if table not in TABLE_COLUMNS:
        raise DataError(f"Unknown table: {table}")

    path = os.path.join(data_dir, table + ".csv")

    if not os.path.isfile(path):
        raise DataError(f"Missing dataset file: {path}")

    result = {}

    try:
        with open(path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)

            if reader.fieldnames is None:
                raise DataError(f"{table}.csv has no header")

            missing = TABLE_COLUMNS[table] - set(reader.fieldnames)

            if missing:
                raise DataError(
                    f"{table}.csv missing columns: {sorted(missing)}"
                )

            wanted = set(case_ids) if case_ids is not None else None

            for row in reader:
                cid = row["case_id"]

                if wanted is not None and cid not in wanted:
                    continue

                try:
                    for column in INTEGER_COLUMNS[table]:
                        row[column] = int(row[column])
                except (ValueError, TypeError):
                    raise DataError(
                        f"Invalid integer in {table}.csv, "
                        f"case {cid}, column {column}"
                    )

                result.setdefault(cid, []).append(row)

    except DataError:
        raise
    except (OSError, csv.Error) as e:
        raise DataError(f"Could not read {table}.csv: {e}") from e

    return result


def _rows(data_dir, table, case_ids):
    """Stream rows whose case_id is in the requested IDs."""
    path = os.path.join(data_dir, table + ".csv")

    if not os.path.exists(path):
        raise FileNotFoundError(f"missing dataset file: {path}")

    wanted = set(case_ids)

    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["case_id"] in wanted:
                yield row


def list_cases(data_dir, tier=None):
    """Return cases in master order, optionally filtered by tier."""
    cases = read_table(data_dir, "cases")

    rows = [case_list[0] for case_list in cases.values()]

    if tier is not None:
        rows = [case for case in rows if case["tier"] == tier]

    return rows


def sample_cases(data_dir, tier, n, group_seed=53):
    """Select the first n cases at seed-mod-7 positions within a tier."""
    cases = list_cases(data_dir, tier)
    return cases[group_seed % 7::7][:n]


def sample_case_ids(data_dir, tier, n, group_seed=53):
    """Return sampled case IDs using the Sec. 4.3 sampling rule."""
    return [
        case["case_id"]
        for case in sample_cases(data_dir, tier, n, group_seed)
    ]


def load_cases(data_dir, case_ids, tables=None):
    """Load selected cases and their requested dataset tables.

    Default tables are Member 1's crates, locations, roads and waves.
    """
    if tables is None:
        tables = ("crates", "locations", "roads", "waves")

    case_rows = read_table(data_dir, "cases", case_ids)

    data = {}

    for cid, rows in case_rows.items():
        data[cid] = {"case": rows[0]}

    for table in tables:
        table_rows = read_table(data_dir, table, case_ids)

        for cid in data:
            data[cid][table] = table_rows.get(cid, [])

    return data


def load_case(data_dir, case_id):
    """Load one case and its default dataset tables."""
    data = load_cases(data_dir, [case_id])

    if case_id not in data:
        raise DataError(f"Case not found: {case_id}")

    return data[case_id]


def load_module_data(data_dir, case_id):
    """Load all inputs required by Modules G, H and I for one case."""

    tables = (
        "claims",
        "pipeline_dims",
        "drum_prices",
        "safety_rules",
        "safety_planted",
        "rations",
        "sites",
        "tour",
        "sensor_edges",
        "sensor_cover"
    )

    data = load_cases(data_dir, [case_id], tables=tables)

    if case_id not in data:
        raise DataError(f"Case not found: {case_id}")

    return data[case_id]


# ---------------------------------------------------------
# Member 2 loaders
# ---------------------------------------------------------

def load_windows(data_dir, case_ids):
    """Return {case_id: [{window_id, start, finish, value}, ...]}."""
    out = {c: [] for c in case_ids}

    for r in _rows(data_dir, "windows", case_ids):
        out[r["case_id"]].append({
            "window_id": int(r["window_id"]),
            "start": int(r["start"]),
            "finish": int(r["finish"]),
            "value": int(r["value"])
        })

    return out


def load_incidents(data_dir, case_ids):
    """Return {case_id: [{alarm_id, tick, priority}, ...]}."""
    out = {c: [] for c in case_ids}

    for r in _rows(data_dir, "incidents", case_ids):
        out[r["case_id"]].append({
            "alarm_id": int(r["alarm_id"]),
            "tick": int(r["tick"]),
            "priority": int(r["priority"])
        })

    return out


def load_radio(data_dir, case_ids):
    """Load radio logs, patterns and reports for requested cases."""
    out = {
        c: {
            "log": "",
            "patterns": [],
            "report_a": "",
            "report_b": ""
        }
        for c in case_ids
    }

    parts = {c: [] for c in case_ids}

    for r in _rows(data_dir, "radio_log", case_ids):
        parts[r["case_id"]].append((int(r["part"]), r["text"]))

    for c, p in parts.items():
        out[c]["log"] = "".join(t for _, t in sorted(p))

    pats = {c: [] for c in case_ids}

    for r in _rows(data_dir, "radio_patterns", case_ids):
        pats[r["case_id"]].append((
            int(r["pattern_no"]),
            r["pattern"],
            int(r["count"])
        ))

    for c, p in pats.items():
        out[c]["patterns"] = [
            (pattern, count)
            for _, pattern, count in sorted(p)
        ]

    for r in _rows(data_dir, "radio_reports", case_ids):
        out[r["case_id"]]["report_a"] = r["report_a"]
        out[r["case_id"]]["report_b"] = r["report_b"]

    return out


def load_claims(data_dir, case_ids):
    """Load tier-S reference optima."""
    return {
        r["case_id"]: {
            k: int(v)
            for k, v in r.items()
            if k not in ("case_id", "group_no", "orig_case_id")
        }
        for r in _rows(data_dir, "claims", case_ids)
    }


def load_data(data_dir):
    """Load the shared Member 1 and Member 2 data for all cases.

    This is intended for smaller selected datasets, not the entire
    multi-million-row master release.
    """
    cases = list_cases(data_dir)
    case_ids = [case["case_id"] for case in cases]

    data = load_cases(data_dir, case_ids)

    windows = load_windows(data_dir, case_ids)
    incidents = load_incidents(data_dir, case_ids)
    radio = load_radio(data_dir, case_ids)

    for cid in data:
        data[cid]["windows"] = windows[cid]
        data[cid]["incidents"] = incidents[cid]
        data[cid]["radio"] = radio[cid]

    return data


# ---------------------------------------------------------
# Shared experiment helpers
# ---------------------------------------------------------

def pool_crates(cases):
    """Combine crates from cases, preserving case order."""
    pooled = []

    for case in cases:
        sorted_crates = sorted(
            case.get("crates", []),
            key=lambda crate: crate["crate_id"]
        )

        for crate in sorted_crates:
            new_crate = crate.copy()
            new_crate["crate_id"] = len(pooled) + 1
            pooled.append(new_crate)

    return pooled


PENALTIES = (0, 1, 2, 4, 6)


def synthetic_graph(n, seed=53, extra_ratio=0.5):
    """Generate a connected, seeded undirected graph for experiments."""
    if n < 1:
        raise ValueError("n must be at least 1")

    if extra_ratio < 0:
        raise ValueError("extra_ratio cannot be negative")

    rng = random.Random(seed)

    # Location 0 is the headquarters.
    locs = [
        {
            "loc_id": i,
            "type": "D" if i == 0 else "J",
            "penalty": 0 if i == 0 else rng.choice(PENALTIES)
        }
        for i in range(n)
    ]

    edges = set()

    # Create a connected spanning tree.
    for v in range(1, n):
        u = rng.randrange(v)
        edges.add((u, v))

    # Calculate how many additional edges are possible.
    max_edges = n * (n - 1) // 2
    max_extra = max_edges - (n - 1)

    # Never request more edges than the graph can contain.
    extra_count = min(int(n * extra_ratio), max_extra)

    # Add extra edges.
    while len(edges) < (n - 1) + extra_count:
        u = rng.randrange(n)
        v = rng.randrange(n)

        if u != v:
            edges.add((min(u, v), max(u, v)))

    roads = []

    for road_no, (u, v) in enumerate(sorted(edges)):
        roads.append({
            "road_no": road_no,
            "u": u,
            "v": v,
            "minutes": rng.randint(1, 60),
            "cable": rng.randint(1, 100)
        })

    return locs, roads
