"""V1 (per-case part) and V2: identity, tier, scenario, every size and value
inside its range.  Owner: Member 3.  Sheet/header/type structure (the other
half of V1) lives in validate.check_structure."""
import re

import spec


def v1_case_identity(case):
    errs, row = [], case.row
    m = re.fullmatch(r"(\d+)-(\d\d)", str(case.cid))
    if not m:
        return [f"V1: case_id {case.cid!r} is not '<seed>-<two digit case_no>'"]
    if int(m.group(1)) != row["group_seed"] or int(m.group(2)) != row["case_no"]:
        errs.append(f"V1: case_id {case.cid} does not match group_seed/case_no "
                    f"({row['group_seed']}, {row['case_no']})")
    k = row["case_no"]
    if not 0 <= k <= 49:
        return errs + [f"V1: case_no {k} outside 0..49"]
    if row["tier"] != spec.tier_of(k):
        errs.append(f"V1: tier is {row['tier']!r}, case {k} must be tier {spec.tier_of(k)!r}")
    if row["scenario"] != (k % 6) + 1:
        errs.append(f"V1: scenario is {row['scenario']}, must be {(k % 6) + 1}")
    return errs


def _inside(errs, label, value, lo, hi):
    if not lo <= value <= hi:
        errs.append(f"V2: {label} = {value} outside {lo}..{hi}")


def v2_ranges(case):
    errs, row, k = [], case.row, case.k
    if not 0 <= k <= 49:
        return errs
    r = spec.ranges_for(k)

    # ---- sizes
    n_loc, n_road = len(case.rows("locations")), len(case.rows("roads"))
    _inside(errs, "number of crates", len(case.rows("crates")), *r["crates"])
    _inside(errs, "number of locations V", n_loc, *r["V"])
    _inside(errs, "number of roads E", n_road, n_loc - 1, 3 * n_loc)
    _inside(errs, "number of closure waves", len({w["wave_no"] for w in case.rows("waves")}), *r["waves"])
    log_len = sum(len(p["text"]) for p in case.rows("radio_log"))
    _inside(errs, "radio log length", log_len, *r["log"])
    for rep in case.rows("radio_reports"):
        _inside(errs, "report_a length", len(rep["report_a"]), *r["report"])
        _inside(errs, "report_b length", len(rep["report_b"]), *r["report"])
    _inside(errs, "number of windows", len(case.rows("windows")), *r["windows"])
    _inside(errs, "number of alarms", len(case.rows("incidents")), *r["alarms"])
    _inside(errs, "number of relief sites", len(case.rows("sites")), *r["sites"])
    _inside(errs, "pipeline stages n", len(case.rows("pipeline_dims")) - 1, *r["stages"])
    _inside(errs, "drum length", len(case.rows("drum_prices")), *r["drum"])
    _inside(errs, "sensor_nodes", row["sensor_nodes"], *r["sensors"])
    _inside(errs, "safety_vars", row["safety_vars"], *r["svars"])
    _inside(errs, "number of rations", len(case.rows("rations")), *r["rations"])
    if len(case.rows("safety_rules")) and row["safety_vars"]:
        ratio = len(case.rows("safety_rules")) / row["safety_vars"]
        if not 2.0 <= ratio <= 6.0:
            errs.append(f"V2: safety rules per switch = {ratio:.2f} outside 2.0..6.0")
    if len(case.rows("radio_patterns")) != 6:
        errs.append(f"V2: {len(case.rows('radio_patterns'))} radio patterns, expected exactly 6")
    for want, p in zip((2, 4, 8, 12, 20, 40), sorted(case.rows("radio_patterns"), key=lambda p: p["pattern_no"])):
        if len(p["pattern"]) != want:
            errs.append(f"V2: pattern {p['pattern_no']} has length {len(p['pattern'])}, expected {want}")

    # ---- column values
    for (sheet, col), (lo, hi) in spec.VALUE_RANGES.items():
        bad = [x[col] for x in case.rows(sheet) if not lo <= x[col] <= hi]
        if bad:
            errs.append(f"V2: {sheet}.{col} has {len(bad)} value(s) outside {lo}..{hi} (e.g. {bad[0]})")
    bad = [l["penalty"] for l in case.rows("locations") if l["penalty"] not in (0, 1, 2, 4, 6)]
    if bad:
        errs.append(f"V2: locations.penalty has invalid value(s), e.g. {bad[0]}")
    bad = [l["type"] for l in case.rows("locations") if l["type"] not in ("D", "S", "H", "J")]
    if bad:
        errs.append(f"V2: locations.type has invalid value(s), e.g. {bad[0]!r}")
    bad = [w for w in case.rows("windows") if not 5 <= w["finish"] - w["start"] <= 480 or w["start"] >= w["finish"]]
    if bad:
        errs.append(f"V2: {len(bad)} window(s) with duration outside 5..480 (e.g. id {bad[0]['window_id']})")
    texts = [p["text"] for p in case.rows("radio_log")] + [p["pattern"] for p in case.rows("radio_patterns")]
    for rep in case.rows("radio_reports"):
        texts += [rep["report_a"], rep["report_b"]]
    if any(set(t) - spec.ALPHABET for t in texts):
        errs.append("V2: a radio text uses a symbol outside the 38-symbol alphabet")
    if any(len(p["text"]) > 10000 for p in case.rows("radio_log")):
        errs.append("V2: a radio_log cell holds more than 10,000 symbols")
    if row["capacity"] < 1:
        errs.append("V2: capacity below 1")
    prices = {p["length"]: p["price"] for p in case.rows("drum_prices")}
    if prices and all(prices[j] == j * prices.get(1, 0) for j in prices):
        errs.append("V2: drum prices are all proportional to length")
    return errs


PER_CASE = [v1_case_identity, v2_ranges]
GLOBAL = []
