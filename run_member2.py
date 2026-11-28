"""Run Member 2's modules (C, D, E) on one case of the master dataset.

Example (from the project root):
    python run_member2.py --case 1-04
    python run_member2.py --case 1-49 --data data/phase2_datasets
"""
import argparse
import time

from src.data_loader import load_windows, load_incidents, load_radio, load_claims, list_cases
from src.decision_modules.module_c import (weighted_interval_dp, earliest_finish_greedy,
                                           is_compatible, total_value)
from src.decision_modules.module_d import process_heap, process_scan
from src.decision_modules.module_e import (kmp_search, naive_search, edit_distance,
                                           edit_distance_reference, apply_script, script_cost,
                                           huffman, encode, is_prefix_free)


def main():
    ap = argparse.ArgumentParser(description="LIFELINE Member 2: modules C, D, E")
    ap.add_argument("--data", default="data/phase2_datasets", help="folder with the master CSVs")
    ap.add_argument("--case", required=True, help="case id, e.g. 1-04")
    a = ap.parse_args()

    info = next((c for c in list_cases(a.data) if c["case_id"] == a.case), None)
    if info is None:
        raise SystemExit(f"Case {a.case!r} not found in {a.data}/cases.csv")
    print("=" * 66)
    print(f"LIFELINE / MEMBER 2: case {a.case} (tier {info['tier']}, case_no {info['case_no']})")
    print("=" * 66)

    # ---- Module C
    W = load_windows(a.data, [a.case])[a.case]
    print(f"\nMODULE C: RESCUE SCHEDULING ({len(W)} windows)")
    if not W:
        print("  no windows: nothing to schedule")
    else:
        v, ids = weighted_interval_dp(W, "value")
        n, ids_n = weighted_interval_dp(W, "count")
        gc, gids = earliest_finish_greedy(W)
        print(f"  DP best total value : {v}  ({len(ids)} windows)  compatible={is_compatible(W, ids)}")
        print(f"  DP most windows     : {n}  compatible={is_compatible(W, ids_n)}")
        print(f"  Greedy (count only) : {gc} windows, their total value = {total_value(W, gids)}")
        if info["tier"] == "S":
            cl = load_claims(a.data, [a.case])[a.case]
            print(f"  Claims              : value {cl['window_value_opt']}, count {cl['window_count_opt']}"
                  f"  -> {'MATCH' if (v, n) == (cl['window_value_opt'], cl['window_count_opt']) else 'MISMATCH'}")

    # ---- Module D
    I = load_incidents(a.data, [a.case])[a.case]
    print(f"\nMODULE D: EMERGENCY QUEUE ({len(I)} alarms)")
    if not I:
        print("  empty queue: nothing to release")
    else:
        t0 = time.perf_counter(); st = {}; out = process_heap(I, st); t1 = time.perf_counter() - t0
        t0 = time.perf_counter(); sc = {}; ref = process_scan(I, sc); t2 = time.perf_counter() - t0
        print(f"  First 8 releases (tick, alarm_id): {out[:8]}")
        print(f"  Heap == scan baseline: {out == ref}")
        print(f"  Heap: {st['comparisons']} comparisons, {t1*1000:.2f} ms | "
              f"Scan: {sc['comparisons']} comparisons, {t2*1000:.2f} ms")

    # ---- Module E
    R = load_radio(a.data, [a.case])[a.case]
    print(f"\nMODULE E: RADIO LOGS (log length {len(R['log'])})")
    for p, expected in R["patterns"]:
        s1, s2 = {}, {}
        pos = kmp_search(R["log"], p, s1)
        naive = naive_search(R["log"], p, s2)
        print(f"  pattern {p[:20]!r:24} len={len(p):2} found={len(pos):6} stored={expected:6} "
              f"agree={pos == naive and len(pos) == expected}  "
              f"comparisons KMP={s1['char_comparisons']} naive={s2['char_comparisons']}")
    if R["report_a"] or R["report_b"]:
        d, script = edit_distance(R["report_a"], R["report_b"])
        ok = apply_script(R["report_a"], script) == R["report_b"] and script_cost(script) == d
        print(f"  Edit distance: {d} (reference {edit_distance_reference(R['report_a'], R['report_b'])}, "
              f"edit_bound {info['edit_bound']}), script valid={ok}")
    if R["log"]:
        codes, bits = huffman(R["log"])
        print(f"  Huffman: {len(codes)} symbols, {bits} bits "
              f"(fixed 6-bit code: {6*len(R['log'])}), prefix-free={is_prefix_free(codes)}, "
              f"length check={len(encode(R['log'], codes)) == bits}")


if __name__ == "__main__":
    main()
