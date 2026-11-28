"""Timing for modules C, D, E. Run: python experiments/bench_cde.py
Writes rows to results/results_cde.csv (columns from the brief, Sec 7.3).
Method: 1 discarded warm-up, median of 5, IQR; single thread; data loading excluded."""
import csv, os, random, statistics, sys, time, tracemalloc
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.decision_modules.module_c import weighted_interval_dp, earliest_finish_greedy
from src.decision_modules.module_d import process_heap, process_scan
from src.decision_modules.module_e import kmp_search, naive_search, edit_distance, edit_distance_reference

def measure(fn, *args):
    fn(*args)
    ts = []
    for _ in range(5):
        t0 = time.perf_counter(); fn(*args); ts.append(time.perf_counter() - t0)
    q = statistics.quantiles(ts, n=4)
    tracemalloc.start(); fn(*args); mem = tracemalloc.get_traced_memory()[1]; tracemalloc.stop()
    return statistics.median(ts), q[2] - q[0], mem

def main():
    rnd = random.Random(53)
    rows = []
    def add(mod, exp, alg, inst, size, size2, res, ops="", note=""):
        rows.append([mod, exp, alg, inst, size, size2, res[0], res[1], ops, res[2], "OK", note])
    for n in [250, 500, 1000, 2000, 4000, 8000]:
        W = [dict(window_id=i, start=(s := rnd.randint(0, 1400)), finish=s + rnd.randint(5, 120), value=rnd.randint(1, 100)) for i in range(1, n + 1)]
        add("C", "scaling", "weighted_interval_dp", f"n={n}", n, "", measure(weighted_interval_dp, W))
        add("C", "scaling", "earliest_finish_greedy", f"n={n}", n, "", measure(earliest_finish_greedy, W))
        I = [dict(alarm_id=i, tick=rnd.randint(0, n // 2), priority=rnd.randint(1, 10)) for i in range(1, n + 1)]
        st = {}; process_heap(I, st); add("D", "scaling", "heap", f"n={n}", n, "", measure(process_heap, I), st["comparisons"])
        st = {}; process_scan(I, st); add("D", "scaling", "scan", f"n={n}", n, "", measure(process_scan, I), st["comparisons"])
        text = "a" * (n * 10 - 1) + "b"; pat = "a" * 39 + "b"
        st = {}; kmp_search(text, pat, st); add("E", "kmp_vs_naive_trap49", "kmp", f"N={len(text)}", len(text), len(pat), measure(kmp_search, text, pat), st["char_comparisons"])
        st = {}; naive_search(text, pat, st); add("E", "kmp_vs_naive_trap49", "naive", f"N={len(text)}", len(text), len(pat), measure(naive_search, text, pat), st["char_comparisons"])
    for n in [50, 100, 200, 400, 800]:
        a = "".join(rnd.choice("ABCDEFGH") for _ in range(n)); b = "".join(rnd.choice("ABCDEFGH") for _ in range(n))
        add("E", "edit_scaling", "edit_distance_table", f"len={n}", n, n, measure(edit_distance, a, b), n * n)
        add("E", "edit_scaling", "edit_distance_two_rows", f"len={n}", n, n, measure(edit_distance_reference, a, b), n * n)
    os.makedirs("results", exist_ok=True)
    with open("results/results_cde.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow("module experiment algorithm instance size size2 time_s time_iqr_s ops mem_bytes status note".split())
        w.writerows(rows)
    print("wrote", len(rows), "rows")

if __name__ == "__main__":
    main()
