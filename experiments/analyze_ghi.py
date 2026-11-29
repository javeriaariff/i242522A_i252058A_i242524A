"""Analyse Member 3 benchmark results for Modules G, H and I.

Run from the project root:
    python experiments/analyze_ghi.py

Fits log2(median time) against log2(input size).
Writes growth-fit tables and log-log plots.
"""

import csv
import math
import os
from collections import defaultdict


T975 = {
    1: 12.706,
    2: 4.303,
    3: 3.182,
    4: 2.776,
    5: 2.571,
    6: 2.447,
    7: 2.365,
    8: 2.306,
    9: 2.262,
    10: 2.228,
}


THEORY = {
    ("G", "matrix_chain_scaling", "bottom_up_dp"): "O(n^3)",
    ("G", "matrix_chain_comparison", "bottom_up_dp"): "O(n^3)",
    ("G", "matrix_chain_comparison", "top_down_memoised"): "O(n^3)",

    ("G", "rod_cutting_scaling", "bottom_up_dp"): "O(n^2)",
    ("G", "rod_cutting_comparison", "bottom_up_dp"): "O(n^2)",
    ("G", "rod_cutting_comparison", "top_down_memoised"): "O(n^2)",

    ("H", "dpll_scaling", "dpll_3sat"): "Exponential worst case",

    ("H", "subset_sum_scaling", "subset_sum_dp"): "O(n*T)",
    ("H", "subset_sum_comparison", "subset_sum_dp"): "O(n*T)",
    ("H", "subset_sum_comparison", "exhaustive"): "O(2^n)",

    ("H", "tsp_exact_scaling", "held_karp"): "O(n^2 * 2^n)",
    ("H", "tsp_exact_comparison", "held_karp"): "O(n^2 * 2^n)",
    ("H", "tsp_exact_comparison", "brute_force"): "O(n!)",

    ("H", "tsp_heuristic_scaling", "nearest_neighbour"): "O(n^2)",
    ("H", "tsp_heuristic_scaling", "nearest_neighbour_plus_2opt"): "O(n^2) per pass; repeated passes",

    ("H", "vertex_cover_parameter", "parameterised_branching"): "O(2^k * polynomial(n))",

    ("I", "closest_pair_scaling", "divide_and_conquer"): "O(n log n)",
    ("I", "closest_pair_comparison", "divide_and_conquer"): "O(n log n)",
    ("I", "closest_pair_comparison", "brute_force"): "O(n^2)",

    ("I", "multiplication_comparison", "karatsuba"): "O(n^log2(3))",
    ("I", "multiplication_comparison", "schoolbook"): "O(n^2)",
}


def fit(xs, ys):
    """Return slope, 95% CI, R-squared and mean relative error."""

    lx = [math.log2(x) for x in xs]
    ly = [math.log2(y) for y in ys]

    n = len(lx)
    mx = sum(lx) / n
    my = sum(ly) / n

    sxx = sum((x - mx) ** 2 for x in lx)
    sxy = sum(
        (x - mx) * (y - my)
        for x, y in zip(lx, ly)
    )

    slope = sxy / sxx
    intercept = my - slope * mx

    residuals = [
        y - (intercept + slope * x)
        for x, y in zip(lx, ly)
    ]

    residual_sum = sum(r * r for r in residuals)
    total_sum = sum((y - my) ** 2 for y in ly)

    r2 = (
        1 - residual_sum / total_sum
        if total_sum
        else 1.0
    )

    if n > 2:
        standard_error = math.sqrt(
            residual_sum / (n - 2) / sxx
        )
    else:
        standard_error = float("nan")

    t_value = T975.get(n - 2, 1.96)

    low = slope - t_value * standard_error
    high = slope + t_value * standard_error

    predicted = [
        2 ** (intercept + slope * x)
        for x in lx
    ]

    relative_errors = [
        abs(pred - actual) / actual
        for pred, actual in zip(predicted, ys)
    ]

    mean_relative_error = (
        sum(relative_errors) / len(relative_errors)
    )

    return slope, low, high, r2, mean_relative_error


def main():

    source = "results/results_g_h_i.csv"

    if not os.path.exists(source):
        raise SystemExit(
            "Benchmark CSV not found. "
            "Run experiments/member3_experiments.py first."
        )

    groups = defaultdict(list)

    with open(source, newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:

            if row["status"] != "OK":
                continue

            size = float(row["size"])
            time_s = float(row["time_s"])

            if size <= 0 or time_s <= 0:
                continue

            groups[
                (
                    row["module"],
                    row["experiment"],
                    row["algorithm"],
                )
            ].append(
                (
                    size,
                    time_s,
                    row["ops"],
                    float(row["mem_bytes"]),
                )
            )

    os.makedirs(
        "results/comparison_tables",
        exist_ok=True,
    )

    os.makedirs(
        "results/plots",
        exist_ok=True,
    )

    output = [[
        "module",
        "experiment",
        "algorithm",
        "sizes",
        "slope",
        "ci95_low",
        "ci95_high",
        "r2",
        "mean_rel_error",
        "theory",
    ]]

    print("\n========== MEMBER 3 GROWTH FITS ==========\n")

    for (module, experiment, algorithm), points in sorted(groups.items()):

        points.sort(key=lambda p: p[0])

        # At least three distinct input sizes are required.
        unique_sizes = {point[0] for point in points}

        if len(unique_sizes) < 3:
            continue

        xs = [point[0] for point in points]
        ys = [point[1] for point in points]

        slope, low, high, r2, error = fit(xs, ys)

        theory = THEORY.get((module, experiment, algorithm), "Empirical growth")

        row = [
            module,
            experiment,
            algorithm,
            len(points),
            f"{slope:.3f}",
            f"{low:.3f}",
            f"{high:.3f}",
            f"{r2:.4f}",
            f"{error:.3f}",
            theory,
        ]

        output.append(row)

        print(
            f"Module {module} | {experiment} | {algorithm}"
        )
        print(
            f"  Slope: {slope:.3f} "
            f"(95% CI: {low:.3f} to {high:.3f})"
        )
        print(
            f"  R2: {r2:.4f} | "
            f"Mean relative error: {error:.3f}"
        )
        print(f"  Theory: {theory}\n")

    destination = (
        "results/comparison_tables/ghi_growth_fits.csv"
    )

    with open(destination, "w", newline="") as file:
        csv.writer(file).writerows(output)

    print(f"Growth-fit table saved: {destination}")

    # Generate plots.
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

    except ImportError:
        print("matplotlib is not installed. Plots skipped.")
        return

    experiments = sorted({
        (module, experiment)
        for module, experiment, algorithm in groups
    })

    for module, experiment in experiments:

        plt.figure(figsize=(7, 4.5))

        for (m, exp, algorithm), points in sorted(groups.items()):

            if (m, exp) != (module, experiment):
                continue

            points.sort(key=lambda p: p[0])

            xs = [point[0] for point in points]
            ys = [point[1] for point in points]

            plt.loglog(
                xs,
                ys,
                "o-",
                label=algorithm,
            )

        plt.xlabel("Input size")
        plt.ylabel("Median runtime (seconds)")
        plt.title(f"Module {module}: {experiment}")
        plt.legend()
        plt.grid(True, which="both", alpha=0.3)
        plt.tight_layout()

        filename = (
            f"results/plots/{module}_{experiment}.png"
        )

        plt.savefig(filename, dpi=150)
        plt.close()

    print("Plots saved in results/plots/")


if __name__ == "__main__":
    main()
