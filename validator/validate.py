#!/usr/bin/env python3
"""LIFELINE validator framework.

    python validator/validate.py cases.xlsx
    python validator/validate.py cases.xlsx --tests validator/tests --report validation_report.txt
    python validator/validate.py some_file.xlsx --partial        (fewer than 50 cases)

Prints PASS or the broken rules for every case.  Checks live in
checks_*.py files next to this one; every such file may define

    PER_CASE = [f(case) -> [ "V2: message", ... ]]
    GLOBAL   = [g(cases, full) -> [ (case_id or None, "V7: message"), ... ]]

so each member adds their own checks without touching the framework.
Exit code 0 only if everything behaved as expected.
"""
import argparse
import glob
import importlib
import os
import re
import sys
from collections import defaultdict

from openpyxl import load_workbook

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import spec  # noqa: E402


class Case:
    """All rows of one case, grouped by sheet (each row is a dict)."""

    def __init__(self, cid, row, tables):
        self.cid, self.row = cid, row
        self.k, self.tier, self.scenario = row["case_no"], row["tier"], row["scenario"]
        self.t = tables

    def rows(self, sheet):
        return self.t.get(sheet, [])


def _short(errs, limit=3):
    return errs[:limit] + ([f"... and {len(errs) - limit} more"] if len(errs) > limit else [])


# ----------------------------------------------------------- V1: structure
def check_structure(wb):
    errs = []
    expected = [n for n, _ in spec.SHEETS]
    if wb.sheetnames != expected:
        errs.append(f"V1: sheets are {wb.sheetnames}, expected {expected}")
    for name, headers in spec.SHEETS:
        if name not in wb.sheetnames:
            continue
        ws = wb[name]
        rows = list(ws.iter_rows(values_only=True))
        if not rows or list(rows[0]) != headers:
            errs.append(f"V1 ({name}): header is {list(rows[0]) if rows else None}, expected {headers}")
            continue
        if ws.merged_cells.ranges:
            errs.append(f"V1 ({name}): merged cells present")
        if ws.max_column != len(headers):
            errs.append(f"V1 ({name}): extra columns")
        bad, last_key = [], None
        for line, row in enumerate(rows[1:], start=2):
            if all(c is None for c in row):
                bad.append(f"row {line} is empty")
                continue
            for h, c in zip(headers, row):
                if isinstance(c, str) and c.startswith("="):
                    bad.append(f"row {line} {h}: formula")
                elif h in spec.TEXT_COLS.get(name, {"case_id"}) or h == "case_id":
                    if not isinstance(c, str) or not c.isascii():
                        bad.append(f"row {line} {h}: must be ASCII text, got {c!r}"[:80])
                elif isinstance(c, bool) or not isinstance(c, int):
                    bad.append(f"row {line} {h}: must be an integer, got {c!r}"[:80])
            key = (row[0], row[1])
            try:
                if last_key is not None and key < last_key:
                    bad.append(f"row {line}: rows not sorted by case_id then {headers[1]}")
            except TypeError:
                bad.append(f"row {line}: mixed types in sort columns")
            last_key = key
        errs += [f"V1 ({name}): {m}" for m in _short(bad)]
    return errs


# ------------------------------------------------------------------ loading
def load_cases(wb, partial):
    errs, tables = [], {}
    for name, headers in spec.SHEETS:
        rows = list(wb[name].iter_rows(values_only=True))[1:]
        tables[name] = [dict(zip(headers, r)) for r in rows]
    cases_rows = tables["cases"]
    ids = [r["case_id"] for r in cases_rows]
    if len(set(ids)) != len(ids):
        errs.append("V1: duplicate case_id in the cases sheet")
    if not partial and len(ids) != 50:
        errs.append(f"V1: {len(ids)} cases, expected exactly 50")
    known = set(ids)
    grouped = defaultdict(lambda: defaultdict(list))
    for name, rows in tables.items():
        for r in rows:
            if r["case_id"] not in known:
                errs.append(f"V1 ({name}): case_id {r['case_id']!r} is not in the cases sheet")
                break
            grouped[r["case_id"]][name].append(r)
    cases = {}
    for r in cases_rows:
        cases[r["case_id"]] = Case(r["case_id"], r, dict(grouped[r["case_id"]]))
    if len({r["group_seed"] for r in cases_rows}) > 1:
        errs.append("V1: more than one group_seed")
    if not partial and sorted(r["case_no"] for r in cases_rows) != list(range(50)):
        errs.append("V1: case_no values are not exactly 0..49")
    return cases, errs


def discover_checks():
    per_case, global_checks = [], []
    for path in sorted(glob.glob(os.path.join(HERE, "checks_*.py"))):
        mod = importlib.import_module(os.path.basename(path)[:-3])
        per_case += getattr(mod, "PER_CASE", [])
        global_checks += getattr(mod, "GLOBAL", [])
    return per_case, global_checks


def validate_file(path, partial=False):
    """Returns (file_errors, {case_id: [errors]}) -- both empty means PASS."""
    try:
        wb = load_workbook(path)
    except Exception as exc:  # unreadable file
        return [f"V1: cannot open workbook: {exc}"], {}
    file_errs = check_structure(wb)
    if file_errs:
        return file_errs, {}
    try:
        cases, errs = load_cases(wb, partial)
    except Exception as exc:
        return [f"V1: workbook content cannot be read: {exc!r}"], {}
    per_case_checks, global_checks = discover_checks()
    results = {cid: [] for cid in cases}
    for cid, case in cases.items():
        for f in per_case_checks:
            try:
                results[cid] += f(case)
            except Exception as exc:
                results[cid].append(f"CRASH in {f.__name__}: {exc!r}")
    full = len(cases) == 50 and not partial
    for g in global_checks:
        try:
            for cid, msg in g(cases, full):
                target = results[cid] if cid in results else errs   # cid None -> file level
                target.append(msg)
        except Exception as exc:
            errs.append(f"CRASH in {g.__name__}: {exc!r}")
    return errs, results


def print_case_results(results, out):
    for cid, errs in sorted(results.items()):
        if not errs:
            out(f"{cid}  PASS")
        else:
            codes = sorted({re.match(r"(V\d|CRASH)", e).group(1) if re.match(r"(V\d|CRASH)", e) else "?" for e in errs})
            out(f"{cid}  FAIL  broken rules: {', '.join(codes)}")
            for e in _short(errs, 6):
                out(f"      {e}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("workbook")
    ap.add_argument("--partial", action="store_true", help="allow fewer than 50 cases")
    ap.add_argument("--tests", help="folder of valid_*.xlsx / broken_*.xlsx test copies")
    ap.add_argument("--report", help="also write the output to this file")
    args = ap.parse_args()

    lines = []

    def out(s=""):
        print(s)
        lines.append(s)

    ok = True
    out(f"=== Validating {args.workbook} ===")
    file_errs, results = validate_file(args.workbook, args.partial)
    for e in file_errs:
        out(f"FILE  {e}")
    print_case_results(results, out)
    n_pass = sum(1 for e in results.values() if not e)
    out(f"--- {n_pass}/{len(results)} cases PASS" + (", file-level errors above" if file_errs else ""))
    ok &= not file_errs and n_pass == len(results) and len(results) > 0

    if args.tests:
        out("")
        out(f"=== Rejection tests in {args.tests} ===")
        rejected = missed = 0
        for path in sorted(glob.glob(os.path.join(args.tests, "*.xlsx"))):
            name = os.path.basename(path)
            f_errs, res = validate_file(path, partial=True)
            all_errs = f_errs + [e for v in res.values() for e in v]
            if name.startswith("valid_"):
                good = not all_errs
                out(f"{'OK  ' if good else 'BAD '} {name}: " + ("PASS (as it should)" if good else f"should PASS but: {all_errs[0]}"))
                ok &= good
            else:
                m = re.match(r"broken_\w+?__(V\d)_", name)
                want = m.group(1) if m else None
                if all_errs:
                    rejected += 1
                    hit = any(e.startswith(want) for e in all_errs) if want else True
                    first = next((e for e in all_errs if want and e.startswith(want)), all_errs[0])
                    out(f"OK   {name}: REJECTED by {want if hit else '?'}  ->  {first[:110]}")
                else:
                    missed += 1
                    out(f"BAD  {name}: NOT REJECTED (expected {want})")
                    ok = False
        out(f"--- {rejected} broken copies rejected, {missed} not rejected")

    out("")
    out("OVERALL: " + ("PASS" if ok else "FAIL"))
    if args.report:
        with open(args.report, "w") as fh:
            fh.write("\n".join(lines) + "\n")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
