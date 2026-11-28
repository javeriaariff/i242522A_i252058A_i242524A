"""Dataset loading layer for master_release_v1 (one CSV per table).

Member 2 loaders (windows, incidents, radio) are below. load_data() keeps the
original starter signature; teammates can extend it for their own tables.
"""
import csv
import os


def _rows(data_dir, table, case_ids):
    """Stream data_dir/<table>.csv and yield rows whose case_id is in case_ids."""
    path = os.path.join(data_dir, table + ".csv")
    if not os.path.exists(path):
        raise FileNotFoundError(f"missing dataset file: {path}")
    wanted = set(case_ids)
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["case_id"] in wanted:
                yield row


def list_cases(data_dir):
    """All rows of cases.csv in master order (needed for sample selection)."""
    with open(os.path.join(data_dir, "cases.csv"), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def sample_case_ids(data_dir, tier, n, group_seed):
    """Brief Sec 4.3: positions s%7, s%7+7, ... of that tier in master order; first n."""
    ids = [c["case_id"] for c in list_cases(data_dir) if c["tier"] == tier]
    return ids[group_seed % 7::7][:n]


def load_windows(data_dir, case_ids):
    """{case_id: [ {window_id,start,finish,value}, ... ]}"""
    out = {c: [] for c in case_ids}
    for r in _rows(data_dir, "windows", case_ids):
        out[r["case_id"]].append({"window_id": int(r["window_id"]), "start": int(r["start"]),
                                  "finish": int(r["finish"]), "value": int(r["value"])})
    return out


def load_incidents(data_dir, case_ids):
    """{case_id: [ {alarm_id,tick,priority}, ... ]}"""
    out = {c: [] for c in case_ids}
    for r in _rows(data_dir, "incidents", case_ids):
        out[r["case_id"]].append({"alarm_id": int(r["alarm_id"]), "tick": int(r["tick"]),
                                  "priority": int(r["priority"])})
    return out


def load_radio(data_dir, case_ids):
    """{case_id: {'log': str, 'patterns': [(pattern, count)], 'report_a': str, 'report_b': str}}
    radio_log text is split into parts: joined in part order."""
    out = {c: {"log": "", "patterns": [], "report_a": "", "report_b": ""} for c in case_ids}
    parts = {c: [] for c in case_ids}
    for r in _rows(data_dir, "radio_log", case_ids):
        parts[r["case_id"]].append((int(r["part"]), r["text"]))
    for c, p in parts.items():
        out[c]["log"] = "".join(t for _, t in sorted(p))
    pats = {c: [] for c in case_ids}
    for r in _rows(data_dir, "radio_patterns", case_ids):
        pats[r["case_id"]].append((int(r["pattern_no"]), r["pattern"], int(r["count"])))
    for c, p in pats.items():
        out[c]["patterns"] = [(s, n) for _, s, n in sorted(p)]
    for r in _rows(data_dir, "radio_reports", case_ids):
        out[r["case_id"]]["report_a"], out[r["case_id"]]["report_b"] = r["report_a"], r["report_b"]
    return out


def load_claims(data_dir, case_ids):
    """Tier-S optima: {case_id: {window_count_opt, window_value_opt, ...}}"""
    return {r["case_id"]: {k: int(v) for k, v in r.items()
                           if k not in ("case_id", "group_no", "orig_case_id")}
            for r in _rows(data_dir, "claims", case_ids)}


def load_data(data_dir):
    raise NotImplementedError("Team-wide loader: combine the per-module loaders above")
