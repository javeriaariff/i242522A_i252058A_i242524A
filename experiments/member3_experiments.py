
"""Reproducible benchmarks for Member 3: Modules G, H and I.

Run from the project root:
    python experiments/member3_experiments.py

Method:
    1 warm-up, 5 timed runs, median and IQR,
    peak memory via tracemalloc, fixed random seed (53).

Paired comparisons use identical input instances.
"""

import csv
import os
import random
import statistics
import sys
import time
import tracemalloc

sys.path.insert(
    0,
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)

from src.decision_modules.module_g import (
    matrix_chain_order,
    matrix_chain_exhaustive,
    rod_cutting,
    rod_cutting_exhaustive,
)

from src.decision_modules.module_h import (
    dpll_3sat,
    subset_sum,
    subset_sum_exhaustive,
    tsp_held_karp,
    tsp_bruteforce,
    tsp_nearest_neighbour,
    tsp_two_opt,
    minimum_vertex_cover,
)

from src.decision_modules.module_i import (
    closest_pair,
    closest_pair_bruteforce,
    karatsuba_multiply,
    schoolbook_multiply,
)


COLUMNS = [
    "module", "experiment", "algorithm", "instance",
    "size", "size2", "time_s", "time_iqr_s",
    "ops", "mem_bytes", "status", "note"
]


def measure(fn, *args):
    """Return median runtime, IQR, peak memory and result."""

    fn(*args)  # warm-up

    timings = []

    for _ in range(5):
        start = time.perf_counter()
        result = fn(*args)
        timings.append(time.perf_counter() - start)

    quartiles = statistics.quantiles(
        timings,
        n=4,
        method="inclusive"
    )

    tracemalloc.start()

    try:
        fn(*args)
        memory = tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()

    return (
        statistics.median(timings),
        quartiles[2] - quartiles[0],
        memory,
        result,
    )


def same_value(a, b):
    """Compare algorithm outputs using their principal result."""

    if isinstance(a, dict) and isinstance(b, dict):

        for key in (
            "minimum_cost",
            "maximum_revenue",
            "revenue",
            "distance",
            "length",
            "found",
            "satisfiable",
        ):
            if key in a and key in b:
                return a[key] == b[key]

        return a == b

    return a == b


def main():

    rnd = random.Random(53)
    rows = []

    def add(module, experiment, algorithm, instance,
            size, size2, fn, *args, note=""):

        try:
            result = measure(fn, *args)

            rows.append([
                module,
                experiment,
                algorithm,
                instance,
                size,
                size2,
                result[0],
                result[1],
                "",
                result[2],
                "OK",
                note,
            ])

            return result[3]

        except Exception as exc:

            rows.append([
                module,
                experiment,
                algorithm,
                instance,
                size,
                size2,
                "",
                "",
                "",
                "",
                "ERROR",
                str(exc),
            ])

            print(
                f"ERROR: Module {module}, "
                f"{algorithm}, size={size}: {exc}"
            )

            return None

    def add_pair(module, experiment, algorithm_a, fn_a,
                 algorithm_b, fn_b, instance, size, size2,
                 args, note=""):

        """Benchmark two algorithms on exactly the same input."""

        try:
            result_a = fn_a(*args)
            result_b = fn_b(*args)

            if not same_value(result_a, result_b):
                raise ValueError(
                    "Algorithms returned different principal results."
                )

            add(
                module, experiment, algorithm_a,
                instance, size, size2, fn_a, *args,
                note=note
            )

            add(
                module, experiment, algorithm_b,
                instance, size, size2, fn_b, *args,
                note=note
            )

        except Exception as exc:

            print(
                f"PAIR CHECK FAILED: {module}, "
                f"{experiment}, {instance}: {exc}"
            )

            for algorithm in (algorithm_a, algorithm_b):

                rows.append([
                    module, experiment, algorithm,
                    instance, size, size2,
                    "", "", "", "",
                    "ERROR", str(exc)
                ])

    # ========================================================
    # MODULE G: MATRIX CHAIN MULTIPLICATION
    # ========================================================

    print("Benchmarking Module G: Matrix Chain...")

    # Scaling: bottom-up DP.
    for n in [5, 10, 20, 40, 80]:

        dimensions = [
            rnd.randint(5, 100)
            for _ in range(n + 1)
        ]

        add(
            "G", "matrix_chain_scaling",
            "bottom_up_dp", f"matrices={n}",
            n, "", matrix_chain_order, dimensions
        )

    # Paired comparison: same dimensions for both algorithms.
    for n in [5, 8, 12, 16, 20]:

        dimensions = [
            rnd.randint(5, 100)
            for _ in range(n + 1)
        ]

        add_pair(
            "G", "matrix_chain_comparison",
            "bottom_up_dp", matrix_chain_order,
            "top_down_memoised", matrix_chain_exhaustive,
            f"matrices={n}", n, "",
            (dimensions,),
            note="Same dimensions; reference uses lru_cache"
        )

    # ========================================================
    # MODULE G: ROD CUTTING
    # ========================================================

    print("Benchmarking Module G: Rod Cutting...")

    for n in [50, 100, 200, 400, 800]:

        prices = [
            rnd.randint(1, 100)
            for _ in range(n)
        ]

        add(
            "G", "rod_cutting_scaling",
            "bottom_up_dp", f"length={n}",
            n, "", rod_cutting, prices
        )

    # Paired comparison: same prices and rod length.
    for n in [10, 20, 40, 80, 120]:

        prices = [
            rnd.randint(1, 100)
            for _ in range(n)
        ]

        add_pair(
            "G", "rod_cutting_comparison",
            "bottom_up_dp", rod_cutting,
            "top_down_memoised", rod_cutting_exhaustive,
            f"length={n}", n, "",
            (prices,),
            note="Same prices; reference uses lru_cache"
        )

    # ========================================================
    # MODULE H: DPLL 3-SAT
    # ========================================================

    print("Benchmarking Module H: DPLL...")

    for n in [8, 12, 16, 20, 24]:

        assignment = {
            i: bool(rnd.getrandbits(1))
            for i in range(1, n + 1)
        }

        clauses = []

        for _ in range(4 * n):

            variables = rnd.sample(
                range(1, n + 1), 3
            )

            # Exactly one literal is true under the
            # planted satisfying assignment.
            true_position = rnd.randrange(3)

            clause = []

            for position, variable in enumerate(variables):

                value = assignment[variable]

                if position == true_position:
                    literal = variable if value else -variable
                else:
                    literal = -variable if value else variable

                clause.append(literal)

            rnd.shuffle(clause)
            clauses.append(tuple(clause))

        add(
            "H", "dpll_scaling",
            "dpll_3sat", f"variables={n}",
            n, len(clauses), dpll_3sat,
            clauses, n,
            note=(
                "Planted satisfiable 3-SAT; exactly one "
                "literal per clause is true under planted assignment"
            )
        )

    # ========================================================
    # MODULE H: SUBSET SUM
    # ========================================================

    print("Benchmarking Module H: Subset Sum...")

    for n in [50, 100, 200, 400, 800]:

        values = [
            rnd.randint(10, 100)
            for _ in range(n)
        ]

        target = sum(values) + 1

        add(
            "H", "subset_sum_scaling",
            "subset_sum_dp", f"n={n}",
            n, target, subset_sum,
            values, target,
            note="Unreachable target; forces full DP scan"
        )

    # Paired comparison on identical inputs.
    for n in [8, 10, 12, 14, 16, 18]:

        values = [
            rnd.randint(1, 100)
            for _ in range(n)
        ]

        target = sum(values) // 2

        add_pair(
            "H", "subset_sum_comparison",
            "subset_sum_dp", subset_sum,
            "exhaustive", subset_sum_exhaustive,
            f"n={n}", n, target,
            (values, target),
            note="Same values and target"
        )

    # ========================================================
    # MODULE H: EXACT TSP
    # ========================================================

    print("Benchmarking Module H: Exact TSP...")

    tsp_points = {}

    for n in [5, 8, 10, 12, 14, 16]:

        points = [
            (rnd.randint(0, 10000), rnd.randint(0, 10000))
            for _ in range(n)
        ]

        tsp_points[n] = points

        add(
            "H", "tsp_exact_scaling",
            "held_karp", f"vertices={n}",
            n, "", tsp_held_karp, points
        )

    # Exact comparison on identical point sets.
    for n in [5, 7, 9, 10]:

        if n not in tsp_points:

            tsp_points[n] = [
                (rnd.randint(0, 10000), rnd.randint(0, 10000))
                for _ in range(n)
            ]

        points = tsp_points[n]

        add_pair(
            "H", "tsp_exact_comparison",
            "held_karp", tsp_held_karp,
            "brute_force", tsp_bruteforce,
            f"vertices={n}", n, "",
            (points,),
            note="Same points; both algorithms exact"
        )

    # ========================================================
    # MODULE H: TSP HEURISTICS
    # ========================================================

    print("Benchmarking Module H: TSP Heuristics...")

    for n in [25, 50, 100, 200]:

        points = [
            (rnd.randint(0, 10000), rnd.randint(0, 10000))
            for _ in range(n)
        ]

        add(
            "H", "tsp_heuristic_scaling",
            "nearest_neighbour", f"vertices={n}",
            n, "", tsp_nearest_neighbour, points
        )

        add(
            "H", "tsp_heuristic_scaling",
            "nearest_neighbour_plus_2opt", f"vertices={n}",
            n, "", tsp_two_opt, points,
            note="Heuristic; optimality not guaranteed"
        )

    # ========================================================
    # MODULE H: PARAMETERISED VERTEX COVER
    # ========================================================

    print("Benchmarking Module H: Vertex Cover...")

    for k in [5, 10, 15, 20]:

        n = 2 * k
        planted_cover = set(range(k))
        edges = set()

        for u in planted_cover:

            for v in range(k, n):

                if rnd.random() < 0.20:
                    edges.add((u, v))

        # Ensure every planted-cover vertex participates.
        for u in planted_cover:

            v = rnd.randrange(k, n)
            edges.add((u, v))

        edges = sorted(edges)

        add(
            "H", "vertex_cover_parameter",
            "parameterised_branching",
            f"vertices={n}",
            n, len(edges), minimum_vertex_cover,
            n, edges, k,
            note=(
                f"Decision parameter k={k}; a successful result "
                "proves a cover <= k exists, not minimum optimality"
            )
        )

    # ========================================================
    # MODULE I: CLOSEST PAIR
    # ========================================================

    print("Benchmarking Module I: Closest Pair...")

    closest_points = {}

    for n in [100, 250, 500, 1000, 2000, 4000]:

        points = [
            (rnd.randint(0, 100000), rnd.randint(0, 100000))
            for _ in range(n)
        ]

        closest_points[n] = points

        add(
            "I", "closest_pair_scaling",
            "divide_and_conquer", f"points={n}",
            n, "", closest_pair, points
        )

    # Paired comparison on identical points.
    for n in [50, 100, 200, 400, 600]:

        points = [
            (rnd.randint(0, 100000), rnd.randint(0, 100000))
            for _ in range(n)
        ]

        add_pair(
            "I", "closest_pair_comparison",
            "divide_and_conquer", closest_pair,
            "brute_force", closest_pair_bruteforce,
            f"points={n}", n, "",
            (points,),
            note="Same points; both algorithms exact"
        )

    # ========================================================
    # MODULE I: KARATSUBA
    # ========================================================

    print("Benchmarking Module I: Karatsuba...")

    for digits in [16, 32, 64, 128, 256]:

        lower = 10 ** (digits - 1)
        upper = 10 ** digits - 1

        x = rnd.randint(lower, upper)
        y = rnd.randint(lower, upper)

        add_pair(
            "I", "multiplication_comparison",
            "karatsuba", karatsuba_multiply,
            "schoolbook", schoolbook_multiply,
            f"digits={digits}", digits, digits,
            (x, y),
            note="Same integer operands"
        )

    # ========================================================
    # SAVE RESULTS
    # ========================================================

    os.makedirs("results", exist_ok=True)

    output = "results/results_g_h_i.csv"

    with open(output, "w", newline="", encoding="utf-8") as file:

        writer = csv.writer(file)
        writer.writerow(COLUMNS)
        writer.writerows(rows)

    print()
    print("========================================")
    print("MEMBER 3 BENCHMARK COMPLETED")
    print("========================================")
    print("Rows:", len(rows))
    print("Output:", output)

    for module in ("G", "H", "I"):

        count = sum(
            1 for row in rows
            if row[0] == module
        )

        print(f"Module {module}: {count} rows")

    print()
    print("========== STATUS ==========")

    for status in ("OK", "ERROR"):

        count = sum(
            1 for row in rows
            if row[10] == status
        )

        print(f"{status}: {count}")


if __name__ == "__main__":
    main()
