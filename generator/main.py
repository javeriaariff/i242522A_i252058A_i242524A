#!/usr/bin/env python3
"""LIFELINE generator runner.

    python generator/main.py --seed <GROUP_NUMBER> --out cases.xlsx

Order of work for every case k = 0..49:
  1. cfg = make_cfg(seed, k)                       (all sizes, common.py)
  2. network_cargo.generate(...)   Member 1: crates, locations, roads, waves
  3. strings_sched.generate(...)   Member 2: radio_*, windows, incidents
  4. hard_problems.generate(...)   Member 3: sites ... rations
  5. hard_problems.finish_case(...) Member 3: cases row and tier-S claims
All randomness comes from the seed and the case number (common.rng_for).
"""
import argparse
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import hard_problems
import network_cargo
import strings_sched
from common import (HEADERS, case_id, make_cfg, scenario_of, tier_of)
from excel_writer import write_workbook

MODULES = [network_cargo, strings_sched, hard_problems]


def build_case(seed, k):
    tier, scenario, cfg = tier_of(k), scenario_of(k), make_cfg(seed, k)
    rows = {}
    for mod in MODULES:
        produced = mod.generate(seed, k, tier, scenario, cfg)
        for sheet, data in produced.items():
            if sheet.startswith("_"):
                rows[sheet] = data
                continue
            if sheet not in HEADERS or sheet in rows:
                raise RuntimeError(f"{mod.__name__} returned unexpected/duplicate sheet {sheet!r}")
            rows[sheet] = data
    rows.update(hard_problems.finish_case(seed, k, tier, scenario, cfg, rows))
    cid = case_id(seed, k)
    for sheet, data in rows.items():
        if sheet.startswith("_"):
            continue
        for r in data:
            r["case_id"] = cid
    return {s: d for s, d in rows.items() if not s.startswith("_")}


def main():
    ap = argparse.ArgumentParser(description="Generate the LIFELINE cases workbook")
    ap.add_argument("--seed", type=int, required=True, help="group number")
    ap.add_argument("--out", default="cases.xlsx")
    args = ap.parse_args()

    tables = {s: [] for s in HEADERS}
    t0 = time.time()
    for k in range(50):
        case = build_case(args.seed, k)
        for sheet, data in case.items():
            tables[sheet].extend(data)
        print(f"case {case_id(args.seed, k)} tier {tier_of(k)} "
              f"scenario {scenario_of(k)} done ({time.time() - t0:.1f}s)")
    write_workbook(args.out, tables)
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
