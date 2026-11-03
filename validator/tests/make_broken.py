#!/usr/bin/env python3
"""Builds the rejection tests.

    python validator/tests/make_broken.py cases.xlsx [CASE_NO_A] [CASE_NO_B]

* valid_A.xlsx, valid_B.xlsx   one valid case each (default: a tier-S case 3
                               and a tier-M case 24), cut out of cases.xlsx
* broken_<A|B>__<Vn>_<name>.xlsx   the same case broken in ONE way; <Vn> is
                               the rule that must reject it

Run validator/validate.py cases.xlsx --tests validator/tests to see them all
rejected.  Re-run this script after the final data is generated, so the valid
copies are cut from the final workbook.
"""
import os
import sys

from openpyxl import Workbook, load_workbook

HERE = os.path.dirname(os.path.abspath(__file__))


# ------------------------------------------------------------ workbook utils
def cut_case(src, cid, dst):
    """Copy one case (all of its rows, all 20 sheets) into a new workbook."""
    wb_in, wb_out = load_workbook(src), Workbook()
    wb_out.remove(wb_out.active)
    for ws_in in wb_in:
        ws = wb_out.create_sheet(ws_in.title)
        for i, row in enumerate(ws_in.iter_rows(values_only=True)):
            if i == 0 or row[0] == cid:
                ws.append(list(row))
    wb_out.save(dst)


def cell_rows(ws, cid):
    return [i for i in range(2, ws.max_row + 1) if ws.cell(i, 1).value == cid]


def col(ws, header):
    return [c.value for c in ws[1]].index(header) + 1


def get(wb, sheet, cid, header, n=0):
    ws = wb[sheet]
    return ws.cell(cell_rows(ws, cid)[n], col(ws, header)).value


def put(wb, sheet, cid, header, value, n=0):
    ws = wb[sheet]
    ws.cell(cell_rows(ws, cid)[n], col(ws, header)).value = value


def delete_rows(wb, sheet, cid, predicate):
    ws = wb[sheet]
    for i in reversed(cell_rows(ws, cid)):
        if predicate({h.value: ws.cell(i, j + 1).value for j, h in enumerate(ws[1])}):
            ws.delete_rows(i)


# -------------------------------------------------------------- mutations
def m_bad_header(wb, cid):
    ws = wb["crates"]
    ws.cell(1, col(ws, "weight")).value = "wt"


def m_missing_sheet(wb, cid):
    wb.remove(wb["rations"])


def m_wrong_tier(wb, cid):
    put(wb, "cases", cid, "tier", "X")


def m_scenario_as_text(wb, cid):
    put(wb, "cases", cid, "scenario", str(get(wb, "cases", cid, "scenario")))


def m_weight_out_of_range(wb, cid):
    put(wb, "crates", cid, "weight", 25)


def m_bad_penalty(wb, cid):
    put(wb, "locations", cid, "penalty", 3, n=1)


def m_capacity_too_big(wb, cid):
    total = sum(wb["crates"].cell(i, col(wb["crates"], "weight")).value for i in cell_rows(wb["crates"], cid))
    put(wb, "cases", cid, "capacity", total)


def m_drum_price_over_500(wb, cid):
    put(wb, "drum_prices", cid, "price", 501, n=2)


def m_target_is_hq(wb, cid):
    put(wb, "cases", cid, "target_0", 0)


def m_tour_repeats_site(wb, cid):
    put(wb, "tour", cid, "site_no", get(wb, "tour", cid, "site_no", 1), n=2)


def m_wrong_tour_length(wb, cid):
    put(wb, "cases", cid, "tour_length", get(wb, "cases", cid, "tour_length") + 1)


def m_cover_missing_node(wb, cid):
    ws = wb["sensor_cover"]
    ws.delete_rows(cell_rows(ws, cid)[0])


def m_assignment_breaks_rule(wb, cid):
    lits = [get(wb, "safety_rules", cid, h) for h in ("lit_1", "lit_2", "lit_3")]
    ws = wb["safety_planted"]
    for l in lits:                       # make all three literals of rule 1 false
        put(wb, "safety_planted", cid, "value", 0 if l > 0 else 1, n=abs(l) - 1)


def m_ration_target_wrong(wb, cid):
    put(wb, "cases", cid, "rations_target", get(wb, "cases", cid, "rations_target") + 1)


def m_claim_cargo_wrong(wb, cid):
    put(wb, "claims", cid, "cargo_opt", get(wb, "claims", cid, "cargo_opt") + 1)


def m_edit_bound_too_small(wb, cid):
    sys.path.insert(0, os.path.join(HERE, ".."))
    from checks_m3 import _edit_distance
    d = _edit_distance(get(wb, "radio_reports", cid, "report_a"), get(wb, "radio_reports", cid, "report_b"))
    put(wb, "cases", cid, "edit_bound", d - 1)


# Member 1 / Member 2 checks (rejected only once their V3/V4/V5 checks exist)
def m_duplicate_crate_id(wb, cid):
    put(wb, "crates", cid, "crate_id", get(wb, "crates", cid, "crate_id"), n=1)


def m_disconnected_network(wb, cid):
    ws = wb["locations"]
    last = max(ws.cell(i, col(ws, "loc_id")).value for i in cell_rows(ws, cid))
    delete_rows(wb, "roads", cid, lambda r: last in (r["u"], r["v"]))


def m_pattern_count_wrong(wb, cid):
    put(wb, "radio_patterns", cid, "count", get(wb, "radio_patterns", cid, "count", 2) + 1, n=2)


# (rule that must reject it, name, function, needs tier S?)
MUTATIONS = [
    ("V1", "bad_header", m_bad_header, False),
    ("V1", "missing_sheet", m_missing_sheet, False),
    ("V1", "wrong_tier", m_wrong_tier, False),
    ("V1", "scenario_as_text", m_scenario_as_text, False),
    ("V2", "weight_out_of_range", m_weight_out_of_range, False),
    ("V2", "bad_penalty", m_bad_penalty, False),
    ("V2", "capacity_too_big", m_capacity_too_big, False),
    ("V2", "drum_price_over_500", m_drum_price_over_500, False),
    ("V3", "target_is_hq", m_target_is_hq, False),
    ("V3", "duplicate_crate_id", m_duplicate_crate_id, False),
    ("V4", "disconnected_network", m_disconnected_network, False),
    ("V5", "claim_cargo_wrong", m_claim_cargo_wrong, True),
    ("V5", "edit_bound_too_small", m_edit_bound_too_small, False),
    ("V5", "pattern_count_wrong", m_pattern_count_wrong, False),
    ("V6", "tour_repeats_site", m_tour_repeats_site, False),
    ("V6", "wrong_tour_length", m_wrong_tour_length, False),
    ("V6", "cover_missing_node", m_cover_missing_node, False),
    ("V6", "assignment_breaks_rule", m_assignment_breaks_rule, False),
    ("V6", "ration_target_wrong", m_ration_target_wrong, False),
]


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    src = sys.argv[1]
    nos = [int(x) for x in sys.argv[2:4]] or [3, 24]
    wb = load_workbook(src, read_only=True)
    ids = {r[2]: r[0] for r in wb["cases"].iter_rows(min_row=2, values_only=True)}
    wb.close()
    for tag, no in zip("AB", nos):
        cid = ids[no]
        valid = os.path.join(HERE, f"valid_{tag}.xlsx")
        cut_case(src, cid, valid)
        tier_s = no < 20
        made = 0
        for code, name, fn, needs_s in MUTATIONS:
            if needs_s and not tier_s:
                continue
            w = load_workbook(valid)
            fn(w, cid)
            w.save(os.path.join(HERE, f"broken_{tag}__{code}_{name}.xlsx"))
            made += 1
        print(f"case {cid}: valid_{tag}.xlsx + {made} broken copies")


if __name__ == "__main__":
    main()
