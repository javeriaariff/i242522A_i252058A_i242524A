"""Input validation layer

validate_case returns a list of problem strings; empty list = valid.
validate_data raises ValidationError listing all problems of all cases.
"""


class ValidationError(Exception):
    pass


def validate_case(case):
    p = []
    cid = case.get("case_id", "?")
    info = case.get("case")
    if not info:
        return [f"{cid}: missing cases row"]
    cap = info.get("capacity")
    if not isinstance(cap, int) or cap < 0:
        p.append(f"{cid}: capacity must be a non-negative integer")

    ids = set()
    for c in case.get("crates", []):
        if c["crate_id"] in ids:
            p.append(f"{cid}: duplicate crate_id {c['crate_id']}")
        ids.add(c["crate_id"])
        if c["weight"] <= 0:
            p.append(f"{cid}: crate {c['crate_id']} weight must be > 0")
        if c["value"] < 0:
            p.append(f"{cid}: crate {c['crate_id']} value must be >= 0")
        if not 0 <= c["cat"] <= 4:
            p.append(f"{cid}: crate {c['crate_id']} category outside 0..4")

    locs = case.get("locations", [])
    lid = [l["loc_id"] for l in locs]
    V = len(lid)
    if V and sorted(lid) != list(range(V)):
        p.append(f"{cid}: loc_id must be exactly 0..V-1")
    for l in locs:
        if l["penalty"] < 0:
            p.append(f"{cid}: location {l['loc_id']} negative penalty")

    rn = set()
    for r in case.get("roads", []):
        if r["road_no"] in rn:
            p.append(f"{cid}: duplicate road_no {r['road_no']}")
        rn.add(r["road_no"])
        if not (0 <= r["u"] < V and 0 <= r["v"] < V):
            p.append(f"{cid}: road {r['road_no']} endpoint outside 0..V-1")
        if r["minutes"] <= 0:
            p.append(f"{cid}: road {r['road_no']} minutes must be > 0")
        if r["cable"] < 0:
            p.append(f"{cid}: road {r['road_no']} negative cable cost")
    for w in case.get("waves", []):
        if w["road_no"] not in rn:
            p.append(f"{cid}: wave {w['wave_no']} closes unknown road {w['road_no']}")
    for k in ("target_0", "target_1", "target_2"):
        t = info.get(k)
        if V and not (0 <= t < V):
            p.append(f"{cid}: {k}={t} is not a location")
    return p


def validate_data(data):
    """`data` is {case_id: case dict}. Raises ValidationError on any problem."""
    problems = []
    for cid, case in data.items():
        case.setdefault("case_id", cid)
        problems.extend(validate_case(case))
    if problems:
        raise ValidationError("\n".join(problems[:50]) +
                              (f"\n... {len(problems) - 50} more" if len(problems) > 50 else ""))
    return True
