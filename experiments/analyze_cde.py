"""Fit growth curves and draw plots from results/results_cde.csv.
Run after experiments/bench_cde.py:  python experiments/analyze_cde.py
Least squares on log2(time) vs log2(size): slope = empirical exponent, 95% CI, R^2."""
import csv, math, os
from collections import defaultdict

T975 = {1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365, 8: 2.306, 9: 2.262, 10: 2.228}
THEORY = {"weighted_interval_dp": "n log n", "earliest_finish_greedy": "n log n", "heap": "n log n",
          "scan": "n^2", "kmp": "N (linear)", "naive": "N*M worst case (linear here: M fixed)",
          "edit_distance_table": "n^2", "edit_distance_two_rows": "n^2"}


def fit(xs, ys):
    lx, ly = [math.log2(x) for x in xs], [math.log2(y) for y in ys]
    n = len(lx); mx, my = sum(lx) / n, sum(ly) / n
    sxx = sum((x - mx) ** 2 for x in lx); sxy = sum((x - mx) * (y - my) for x, y in zip(lx, ly))
    slope = sxy / sxx; icpt = my - slope * mx
    res = sum((y - (icpt + slope * x)) ** 2 for x, y in zip(lx, ly))
    tot = sum((y - my) ** 2 for y in ly)
    r2 = 1 - res / tot if tot else 1.0
    se = math.sqrt(res / (n - 2) / sxx) if n > 2 else float("nan")
    t = T975.get(n - 2, 1.96)
    rel = [abs(2 ** (icpt + slope * x) - y) / y for x, y in zip(lx, [2 ** v for v in ly])]
    return slope, slope - t * se, slope + t * se, r2, sum(rel) / len(rel)


def main():
    src = "results/results_cde.csv"
    if not os.path.exists(src):
        raise SystemExit("Run experiments/bench_cde.py first (from the project root).")
    groups = defaultdict(list)
    for r in csv.DictReader(open(src)):
        if r["status"] == "OK":
            groups[(r["module"], r["experiment"], r["algorithm"])].append((float(r["size"]), float(r["time_s"]), r["ops"], float(r["mem_bytes"])))
    os.makedirs("results/comparison_tables", exist_ok=True); os.makedirs("results/plots", exist_ok=True)
    out = [["module", "experiment", "algorithm", "sizes", "slope", "ci95_low", "ci95_high", "r2", "mean_rel_error", "theory"]]
    for (mod, exp, alg), pts in sorted(groups.items()):
        pts.sort()
        if len(pts) < 3:
            continue
        s, lo, hi, r2, rel = fit([p[0] for p in pts], [p[1] for p in pts])
        out.append([mod, exp, alg, len(pts), f"{s:.3f}", f"{lo:.3f}", f"{hi:.3f}", f"{r2:.4f}", f"{rel:.3f}", THEORY.get(alg, "")])
    with open("results/comparison_tables/cde_growth_fits.csv", "w", newline="") as f:
        csv.writer(f).writerows(out)
    for row in out:
        print(row)
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib not installed: tables written, plots skipped"); return
    exps = sorted({(m, e) for (m, e, _) in groups})
    for mod, exp in exps:
        plt.figure(figsize=(6, 4))
        for (m, e, alg), pts in sorted(groups.items()):
            if (m, e) == (mod, exp):
                pts.sort(); plt.loglog([p[0] for p in pts], [p[1] for p in pts], "o-", label=alg)
        plt.xlabel("input size (elements / characters)"); plt.ylabel("median time (seconds)")
        plt.title(f"Module {mod}: {exp}"); plt.legend(); plt.grid(True, which="both", alpha=.3); plt.tight_layout()
        plt.savefig(f"results/plots/{mod}_{exp}.png", dpi=150); plt.close()
    print("plots written to results/plots/")


if __name__ == "__main__":
    main()
