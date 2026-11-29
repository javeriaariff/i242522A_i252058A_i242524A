
"""Member 1 experiments: modules A (knapsack), B (routes), F (MST).

Protocol (Section 7.3): one discarded warm-up run, then the median of 5 runs
and the inter-quartile range, single thread, data loading excluded. Memory =
peak tracemalloc bytes of one separate run (beyond the input).

A run that exceeds 300 s is recorded as DNF on Linux/macOS using SIGALRM.
On Windows, the signal-based timeout is unavailable, so runs proceed without
that timeout.

Output: results/results.csv (rows of modules A, B, F are replaced),
results/comparison_tables/*.csv, results/plots/*.png, results/hardware.txt
"""

import csv
import math
import os
import platform
import signal
import statistics
import sys
import time
import tracemalloc

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from src import data_loader as dl  # noqa: E402
from src.decision_modules import module_a as A, module_b as B, module_f as F  # noqa: E402

COLUMNS = [
    "module", "experiment", "algorithm", "instance", "size", "size2",
    "time_s", "time_iqr_s", "ops", "mem_bytes", "status", "note"
]

DNF_SECONDS = 300

T975 = {
    1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776,
    5: 2.571, 6: 2.447, 7: 2.365, 8: 2.306
}


class Timeout(Exception):
    pass


def _alarm(_s, _f):
    raise Timeout()


def measure(fn, runs=5):
    """Return median runtime, IQR, result and status.

    Uses SIGALRM timeout on Linux/macOS.
    On Windows, runs without the signal-based timeout.
    """
    use_timeout = hasattr(signal, "SIGALRM")

    if use_timeout:
        signal.signal(signal.SIGALRM, _alarm)
        signal.alarm(DNF_SECONDS)

    try:
        fn()  # warm-up, discarded

        ts, res = [], None

        for _ in range(runs):
            t = time.perf_counter()
            res = fn()
            ts.append(time.perf_counter() - t)

        if use_timeout:
            signal.alarm(0)

    except Timeout:
        return None, None, None, "DNF"

    finally:
        if use_timeout:
            signal.alarm(0)

    q = statistics.quantiles(ts, n=4, method="inclusive")

    return statistics.median(ts), q[2] - q[0], res, "OK"


def peak_memory(fn):
    tracemalloc.start()
    base = tracemalloc.get_traced_memory()[0]
    fn()
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    return peak - base


def ops_of(module, algo, res):
    o = res["ops"] if "ops" in res else res
    g = lambda k: o.get(k, 0)

    if module == "A":
        return (
            g("cells_computed")
            if algo == "knapsack_dp"
            else g("key_comparisons") + g("element_moves")
        )

    if module == "A+B+F":
        return g("days_done")

    if module == "B":
        return (
            g("nodes_visited")
            + g("edges_examined")
            + g("relaxations")
            + g("queue_ops")
            if algo != "bellman_ford"
            else g("edges_examined") + g("relaxations")
        )

    if algo == "kruskal":
        return (
            g("edges_examined")
            + g("find_steps")
            + g("unions")
            + g("sort_comparisons")
        )

    return (
        g("edges_examined")
        + g("queue_ops")
        + g("heap_comparisons")
    )


def fit_loglog(xs, ys):
    """Least squares of log2 y on log2 x -> slope, 95% CI half width, R^2, intercept."""
    lx = [math.log2(x) for x in xs]
    ly = [math.log2(y) for y in ys]

    n = len(lx)
    mx, my = sum(lx) / n, sum(ly) / n

    sxx = sum((a - mx) ** 2 for a in lx)
    sxy = sum(
        (a - mx) * (b - my)
        for a, b in zip(lx, ly)
    )

    slope = sxy / sxx
    icpt = my - slope * mx

    ss_res = sum(
        (b - (icpt + slope * a)) ** 2
        for a, b in zip(lx, ly)
    )
    ss_tot = sum((b - my) ** 2 for b in ly)

    r2 = 1 - ss_res / ss_tot if ss_tot else 1.0

    df = n - 2
    se = math.sqrt(ss_res / df / sxx) if df > 0 else float("nan")
    ci = T975.get(df, 1.96) * se

    return slope, ci, r2, icpt


def main(data_dir, out_dir, quick=False):
    rows, store = [], {}

    sizes_a = (
        [50, 100, 200, 400, 800]
        if not quick
        else [25, 50, 100, 200, 400]
    )

    sizes_g = (
        [100, 200, 400, 800, 1600, 3200]
        if not quick
        else [50, 100, 200, 400, 800]
    )

    def record(
        module, exp, algo, inst, size, size2, fn,
        note="", runs=5, x=None
    ):
        med, iqr, res, st = measure(fn, runs)

        if st == "DNF":
            rows.append([
                module, exp, algo, inst, size, size2,
                "", "", "", "", "DNF", note
            ])
            print(
                f"  {module} {exp} {algo} size={size}: DNF"
            )
            return None

        mem = peak_memory(fn)
        ops = ops_of(module, algo, res)

        rows.append([
            module, exp, algo, inst, size, size2,
            f"{med:.6f}", f"{iqr:.6f}",
            ops, mem, "OK", note
        ])

        store.setdefault(
            (module, exp, algo), []
        ).append((size if x is None else x, med))

        print(
            f"  {module} {exp:14s} {algo:12s} "
            f"size={size:<6} {med * 1000:10.2f} ms  ops={ops}"
        )

        return res

    # ---- Real data pool for crates (master dataset, tier M cases appended)
    mcases = [
        c["case_id"]
        for c in dl.sample_cases(data_dir, "M", 60, 53)
    ]

    pool_src = dl.load_cases(
        data_dir, mcases, tables=("crates",)
    )

    pool = dl.pool_crates([
        pool_src[c] for c in mcases
    ])

    assert len(pool) >= max(sizes_a), "not enough pooled crates"

    print("A: knapsack, n grows, W = 20 n (capacity clips at total weight)")

    for n in sizes_a:
        cs, W = pool[:n], 20 * n

        for algo, key in (
            ("knapsack_dp", "dp"),
            ("greedy_ratio", "greedy")
        ):
            record(
                "A", "A_scale_n", algo, "pool-M", n, W,
                lambda cs=cs, W=W, key=key: A.solve(cs, W, key)
            )

    print("A: knapsack, n = 200, W grows")

    for W in (
        [100, 200, 400, 800, 1600]
        if not quick
        else [50, 100, 200, 400, 800]
    ):
        cs = pool[:200]

        for algo, key in (
            ("knapsack_dp", "dp"),
            ("greedy_ratio", "greedy")
        ):
            record(
                "A", "A_scale_W", algo, "pool-M", 200, W,
                lambda cs=cs, W=W, key=key: A.solve(cs, W, key),
                x=W
            )

    print("A: solution quality, tier S sample + trap 47")

    s_ids = [
        c["case_id"]
        for c in dl.sample_cases(data_dir, "S", 20, 53)
    ]

    s_data = dl.load_cases(
        data_dir, s_ids, tables=("crates",)
    )

    gaps = []

    for cid in s_ids:
        c = s_data[cid]

        d = A.knapsack_dp(
            c["crates"], c["case"]["capacity"]
        )
        g = A.greedy_ratio(
            c["crates"], c["case"]["capacity"]
        )

        gaps.append(
            1 - g["total_value"] / d["total_value"]
            if d["total_value"]
            else 0
        )

    x_ids = [
        c["case_id"]
        for c in dl.sample_cases(data_dir, "X", 20, 53)
        if c["case_no"] == 47
    ][:3]

    x_data = (
        dl.load_cases(data_dir, x_ids, tables=("crates",))
        if x_ids
        else {}
    )

    tbl = [[
        "case_id", "case_group",
        "dp_value", "greedy_value", "greedy_gap_percent"
    ]]

    for cid in s_ids + x_ids:
        c = s_data.get(cid) or x_data.get(cid)

        d = A.knapsack_dp(
            c["crates"], c["case"]["capacity"]
        )
        g = A.greedy_ratio(
            c["crates"], c["case"]["capacity"]
        )

        gap = (
            100 * (1 - g["total_value"] / d["total_value"])
            if d["total_value"]
            else 0
        )

        tbl.append([
            cid,
            "S" if cid in s_data else "trap47",
            d["total_value"],
            g["total_value"],
            f"{gap:.2f}"
        ])

    os.makedirs(
        os.path.join(out_dir, "comparison_tables"),
        exist_ok=True
    )

    with open(
        os.path.join(
            out_dir,
            "comparison_tables",
            "A_quality_dp_vs_greedy.csv"
        ),
        "w",
        newline=""
    ) as fh:
        csv.writer(fh).writerows(tbl)

    print("B and F: synthetic connected graphs (seed 53), E ~ 1.5 V")

    for V in sizes_g:
        locs, roads = dl.synthetic_graph(
            V, seed=53, extra_ratio=0.5
        )

        g = B.build_graph(locs, roads)
        inst = f"synthetic-V{V}-E{len(roads)}"

        record(
            "B", "B_scale_V", "bfs", inst, V, len(roads),
            lambda g=g: _bfs_wrap(g)
        )

        record(
            "B", "B_scale_V", "dijkstra", inst, V, len(roads),
            lambda g=g, V=V: B.solve(g, 0, V - 1, "dijkstra")
        )

        record(
            "B", "B_scale_V", "bellman_ford", inst, V, len(roads),
            lambda g=g, V=V: B.solve(g, 0, V - 1, "bellman_ford")
        )

        nodes = list(range(V))

        record(
            "F", "F_scale_V", "kruskal", inst, V, len(roads),
            lambda n=nodes, r=roads: F.kruskal(n, r)
        )

        record(
            "F", "F_scale_V", "prim", inst, V, len(roads),
            lambda n=nodes, r=roads: F.prim(n, r)
        )

    print("B: path graph with reversed ids (Bellman-Ford worst shape)")

    for V in (
        [100, 200, 400, 800, 1600]
        if not quick
        else [50, 100, 200, 400, 800]
    ):
        locs, roads = _path_graph(V, 53)
        g = B.build_graph(locs, roads)
        inst = f"path-V{V}"

        for algo in ("dijkstra", "bellman_ford"):
            record(
                "B", "B_path_worst", algo, inst, V, len(roads),
                lambda g=g, algo=algo: B.solve(g, 0, 1, algo)
            )

    print("campaign timing on tier-L cases (days 1-7, modules B+A+F)")

    from src import campaign_coordinator as cc

    for cid in l_ids_for_campaign(data_dir):
        c = dl.load_case(data_dir, cid)
        c["case_id"] = cid

        for mode in ("primary", "baseline"):
                record(
                    "A+B+F", "campaign_L", mode,
                    cid, len(c["crates"]), len(c["roads"]),
                    lambda c=c, mode=mode: _campaign_wrap(
                        cc, c, mode
                    ),
                    runs=3
                )

    print("B and F: real tier-L cases from the master dataset")

    l_ids = [
        c["case_id"]
        for c in dl.sample_cases(data_dir, "L", 3, 53)
    ]

    l_data = dl.load_cases(data_dir, l_ids)

    for cid in l_ids:
        c = l_data[cid]
        V = len(c["locations"])

        g = B.build_graph(
            c["locations"],
            c["roads"],
            B.blocked_roads(c["waves"], 2)
        )

        t = c["case"]["target_0"]
        inst = f"{cid}-V{V}-E{len(c['roads'])}"

        for algo in ("dijkstra", "bellman_ford"):
            record(
                "B", "B_real_L", algo, inst,
                V, len(c["roads"]),
                lambda g=g, t=t, algo=algo: B.solve(
                    g, 0, t, algo
                ),
                note="day-2 closures"
            )

        nodes = list(range(V))

        for algo in ("kruskal", "prim"):
            record(
                "F", "F_real_L", algo, inst,
                V, len(c["roads"]),
                lambda n=nodes, r=c["roads"], algo=algo: F.solve(
                    n, r, algorithm=algo
                )
            )

        record(
            "A", "A_real_L", "knapsack_dp", inst,
            len(c["crates"]), c["case"]["capacity"],
            lambda c=c: A.solve(
                c["crates"], c["case"]["capacity"], "dp"
            )
        )

        record(
            "A", "A_real_L", "greedy_ratio", inst,
            len(c["crates"]), c["case"]["capacity"],
            lambda c=c: A.solve(
                c["crates"], c["case"]["capacity"], "greedy"
            )
        )

    _write_results(out_dir, rows)

    fits = _fits(store, out_dir)
    _plots(store, out_dir)
    _hardware(out_dir)

    print("done; rows:", len(rows), " fits:", len(fits))


def l_ids_for_campaign(data_dir):
    return [
        c["case_id"]
        for c in dl.sample_cases(data_dir, "L", 3, 53)
    ]


def _campaign_wrap(cc, case, mode):
    days = cc.run_campaign(case, mode)

    return {
        "ops": {
            "days_done": sum(
                d["status"] == "DONE" for d in days
            )
        }
    }


def _path_graph(V, seed):
    import random

    rng = random.Random(seed)
    order = [0] + list(range(V - 1, 0, -1))

    locs = [
        {
            "loc_id": i,
            "type": "J",
            "penalty": 0 if i == 0 else rng.choice(dl.PENALTIES)
        }
        for i in range(V)
    ]

    roads = [
        {
            "road_no": i,
            "u": order[i],
            "v": order[i + 1],
            "minutes": rng.randint(1, 60),
            "cable": rng.randint(1, 100)
        }
        for i in range(V - 1)
    ]

    return locs, roads


def _bfs_wrap(g):
    r = B.bfs(g, 0)
    return {"ops": r["ops"]}


def _write_results(out_dir, rows):
    path = os.path.join(out_dir, "results.csv")
    keep = []

    if os.path.isfile(path):
        with open(path, newline="") as fh:
            rd = list(csv.reader(fh))

        if rd and rd[0] == COLUMNS:
            keep = [
                r for r in rd[1:]
                if r and r[0] not in ("A", "B", "F", "A+B+F")
            ]

    os.makedirs(out_dir, exist_ok=True)

    with open(path, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(COLUMNS)
        w.writerows(keep + rows)


def _fits(store, out_dir):
    out = [[
        "module", "experiment", "algorithm", "n_points",
        "slope", "ci95_halfwidth", "r_squared",
        "predicted_last_ms_from_first_points",
        "measured_last_ms", "relative_error"
    ]]

    for (mod, exp, algo), pts in store.items():
        pts = [p for p in pts if p[1] > 0]

        if len(pts) < 5:
            continue

        xs, ys = zip(*pts)
        s, ci, r2, ic = fit_loglog(xs, ys)

        if len(pts) > 5:
            s2, _, _, ic2 = fit_loglog(xs[:-1], ys[:-1])
            pred = 2 ** (ic2 + s2 * math.log2(xs[-1]))
            rel = abs(pred - ys[-1]) / ys[-1]
        else:
            pred = float("nan")
            rel = float("nan")

        out.append([
            mod, exp, algo, len(pts),
            f"{s:.3f}", f"{ci:.3f}", f"{r2:.4f}",
            f"{pred * 1000:.3f}",
            f"{ys[-1] * 1000:.3f}",
            f"{rel:.3f}"
        ])

    with open(
        os.path.join(
            out_dir, "comparison_tables", "growth_fits.csv"
        ),
        "w",
        newline=""
    ) as fh:
        csv.writer(fh).writerows(out)

    return out


def _plots(store, out_dir):
    import matplotlib

    matplotlib.use("Agg")

    import matplotlib.pyplot as plt

    os.makedirs(
        os.path.join(out_dir, "plots"),
        exist_ok=True
    )

    specs = [
        (
            "A_scale_n",
            "Number of crates n (W = 20 n)",
            "fig_A_time_vs_n.png"
        ),
        (
            "A_scale_W",
            "Truck capacity W (kg), n = 200",
            "fig_A_time_vs_W.png"
        ),
        (
            "B_scale_V",
            "Number of locations V (E ~ 1.5 V)",
            "fig_B_time_vs_V.png"
        ),
        (
            "F_scale_V",
            "Number of locations V (E ~ 1.5 V)",
            "fig_F_time_vs_V.png"
        ),
        (
            "B_path_worst",
            "Number of locations V (path graph, reversed ids)",
            "fig_B_path_worst.png"
        )
    ]

    caps = []

    for exp, xl, fn in specs:
        plt.figure(figsize=(6, 4))

        for (m, e, algo), pts in sorted(store.items()):
            if e != exp:
                continue

            xs, ys = zip(*pts)

            if exp == "A_scale_W":
                xs = [x for x in xs]

            plt.plot(
                xs,
                [y * 1000 for y in ys],
                marker="o",
                label=algo
            )

        plt.xscale("log")
        plt.yscale("log")
        plt.xlabel(xl)
        plt.ylabel("Median runtime (ms)")
        plt.grid(True, which="both", alpha=.3)
        plt.legend()
        plt.tight_layout()

        plt.savefig(
            os.path.join(out_dir, "plots", fn),
            dpi=140
        )

        plt.close()

        caps.append(
            f"- `{fn}`: median of 5 runs (after 1 warm-up), "
            f"log-log axes, experiment `{exp}`; "
            f"x = {xl}, y = runtime in milliseconds; "
            f"series are the group's own implementations."
        )

    with open(
        os.path.join(out_dir, "plots", "CAPTIONS.md"),
        "w"
    ) as fh:
        fh.write(
            "# Figure captions (Member 1)\n\n"
            + "\n".join(caps)
            + "\n"
        )


def _hardware(out_dir):
    with open(
        os.path.join(out_dir, "hardware.txt"),
        "w"
    ) as fh:
        fh.write(
            f"machine: {platform.platform()}\n"
            f"processor: {platform.processor() or 'n/a'}\n"
            f"cpu_count: {os.cpu_count()}\n"
            f"python: {platform.python_version()} "
            f"({platform.python_implementation()})\n"
            f"threads: 1 (single-threaded)\n"
            f"timing: time.perf_counter, 1 warm-up discarded, "
            f"median of 5, IQR (inclusive quartiles)\n"
            f"memory: tracemalloc peak of one separate run, "
            f"beyond the input\n"
            f"dataset: master_release_v1\n"
            f"run at: {time.strftime('%Y-%m-%d %H:%M:%S UTC', time.gmtime())}\n"
        )


if __name__ == "__main__":
    main(
        os.path.join(ROOT, "data", "phase2_datasets"),
        os.path.join(ROOT, "results")
    )
