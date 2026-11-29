# LIFELINE — Phase 2

## Project Overview

LIFELINE is a relief-campaign decision support system. It combines algorithmic decision modules to help coordinate daily relief operations, including cargo selection, route planning, infrastructure planning, incident scheduling, radio processing, and other computational tasks.

Phase 2 integrates the algorithms developed by three team members into a single campaign execution system. It supports dataset loading and validation, daily decision-making, baseline comparisons, reproducible experiments, and performance analysis.

## Team

| Member | Name | Student ID | Modules |
|---|---|---|---|
| Member 1 | Zainab Tariq | 24i-2524 | A, B, F |
| Member 2 | Yusra Shehzad | 24i-2058 | C, D, E |
| Member 3 | Javeria Arif | 24i-2522 | G, H, I |

## Dataset

The project uses the `master_release_v1` Phase 2 dataset.

The extracted dataset directory is:

`data/phase2_datasets/`

It contains the campaign input tables and the additional algorithm-specific tables used by Modules G, H, and I.

The dataset contains 3,622 cases across 75 groups:

| Tier | Number of cases |
|---|---:|
| S | 1,429 |
| M | 1,461 |
| L | 440 |
| X | 292 |
| **Total** | **3,622** |

The data loader reads CSV files, validates required columns, converts declared integer fields, and filters records by case ID. Large files are processed incrementally rather than loading entire tables into memory.

The dataset is not included in Git. Extract the supplied dataset archive into `data/phase2_datasets/` before running the project.

## Requirements

- Python 3.14.2 (tested environment)
- pip

Install the project dependencies:

```powershell
python -m pip install -r requirements.txt
```

The tested dependency versions are pinned in `requirements.txt`.

## Running the Integrated Campaign

Run commands from the project root.

### Run a specific case

```powershell
python main.py --cases 1-00 --compare --out results\sample_outputs\case_1-00.json
```

### Run multiple cases

```powershell
python main.py --cases 1-00,1-01 --compare
```

### Sample cases from a dataset tier

```powershell
python main.py --tier L --n 1 --seed 53 --compare --out results\sample_outputs\tier_L_test.json
```

Available tiers are S, M, L, and X.

### Run a Tier-X case

```powershell
python main.py --cases 2-46 --compare --out results\sample_outputs\tier_X_test.json
```

### CLI options

| Option | Description |
|---|---|
| `--cases` | Comma-separated case IDs |
| `--tier` | Dataset tier from which to sample cases |
| `--n` | Number of cases to sample |
| `--seed` | Sampling seed; default is 53 |
| `--data` | Dataset directory |
| `--compare` | Runs the baseline campaign and compares it with the primary campaign |
| `--out` | Optional JSON output path |

Use `python main.py --help` to see the available options.

## Algorithm Modules

### Module A — Cargo Selection

- Dynamic programming for the 0/1 Knapsack problem.
- Greedy value-to-weight ratio baseline.
- The dynamic programming solution provides the optimal cargo value for the given capacity.
- The greedy solution is a faster baseline but is not guaranteed to be optimal.

### Module B — Route Planning

- Breadth-First Search for minimum-hop routes.
- Dijkstra's algorithm for minimum-cost routes with non-negative edge weights.
- Bellman-Ford as a comparison algorithm.
- Blocked roads and destination penalties are considered in route planning.

BFS optimizes the number of edges, while Dijkstra and Bellman-Ford optimize route cost.

### Module C — Incident Scheduling

- Weighted interval scheduling using dynamic programming.
- Earliest-finish-time greedy baseline.

The dynamic programming algorithm handles weighted scheduling. Earliest-finish greedy is optimal for the unweighted interval scheduling problem and is not a general replacement for weighted scheduling.

### Module D — Priority Queue

- Binary max-heap.
- Repeated maximum-scan baseline.

The heap supports efficient priority selection compared with repeatedly scanning all remaining elements.

### Module E — Radio and Text Processing

- Knuth-Morris-Pratt (KMP) pattern matching.
- Naive pattern-matching comparison.
- Edit-distance dynamic programming.
- Huffman coding.

### Module F — Infrastructure Planning

- Kruskal's minimum spanning tree algorithm with Disjoint Set Union.
- Prim's minimum spanning tree algorithm as a comparison.

Both algorithms construct minimum spanning trees where the input graph permits one.

### Module G — Optimization

- Matrix Chain Multiplication using bottom-up dynamic programming.
- Top-down memoized reference implementation.
- Rod Cutting using bottom-up dynamic programming.
- Top-down memoized reference implementation.

The memoized implementations reuse previously computed subproblems; they are not naive exponential exhaustive searches.

### Module H — Decision and Combinatorial Problems

- DPLL for 3-SAT.
- Subset Sum using dynamic programming and meet-in-the-middle/exhaustive comparison.
- Travelling Salesperson Problem using Held-Karp for small instances.
- Nearest Neighbour and 2-opt heuristics for larger TSP instances.
- Parameterized branching for Vertex Cover.

Held-Karp is used for instances with at most 16 vertices in the integrated solver. Larger instances use heuristics rather than an exact TSP solution.

The Vertex Cover solver can return a valid cover within a supplied upper bound. Such a result does not necessarily prove that the cover is minimum.

### Module I — Computational Geometry and Multiplication

- Closest Pair of Points using divide and conquer.
- Brute-force closest-pair baseline.
- Karatsuba integer multiplication.
- Schoolbook multiplication baseline.

## Architecture

The integrated execution flow is:

1. Select campaign cases or sample a dataset tier.
2. Load the required input tables.
3. Validate campaign inputs.
4. Execute the primary campaign algorithms.
5. Execute baseline algorithms when comparison is enabled.
6. Run the additional decision modules.
7. Collect results and produce JSON output.

The campaign coordinator connects the primary Member 1 algorithms with Member 2's additional campaign modules. Modules G, H, and I are executed through their respective `solve()` interfaces.

## Testing

Run the test suite from the project root:

```powershell
$env:PYTHONPATH = "$PWD\tests\reference"
python -m pytest -q
```

The completed test run reported:

- 93 tests passed.
- 1 warning from the installed AnyIO pytest plugin concerning a deprecated pytest alias.

The tests cover:

- Individual algorithm correctness.
- Boundary cases and invalid inputs.
- Comparisons against reference or brute-force implementations.
- Dataset loading and validation.
- Campaign integration.
- Fault-injection checks.

## Experiments and Performance Analysis

Benchmark results were collected separately for all three team members.

### Member 1

```powershell
python -c "from experiments.member1_experiments import main; main('data/phase2_datasets', 'results', quick=True)"
```

### Member 2

```powershell
python experiments\bench_cde.py
python experiments\analyze_cde.py
```

### Member 3

```powershell
python experiments\member3_experiments.py
python experiments\analyze_ghi.py
```

The benchmark scripts record runtime, interquartile range, operation counts where available, memory measurements, and execution status.

### Combined benchmark results

The combined benchmark file is:

`results/results_all.csv`

It contains 229 successful benchmark rows:

| Module | Rows |
|---|---:|
| A | 26 |
| B | 31 |
| C | 12 |
| D | 12 |
| E | 22 |
| F | 16 |
| G | 30 |
| H | 48 |
| I | 26 |
| A+B+F campaign | 6 |
| **Total** | **229** |

The combined file was checked against the three individual result files and all 229 rows matched.

Other experiment outputs include:

- `results/results.csv`
- `results/results_cde.csv`
- `results/results_g_h_i.csv`
- `results/comparison_tables/`
- `results/plots/`
- `results/hardware.txt`

### Experimental environment

The recorded benchmark environment was:

- Windows 11
- Intel processor, 8 logical CPUs
- CPython 3.14.2
- Single-threaded benchmark execution
- One discarded warm-up run
- Median of five timed runs
- Inclusive-quartile IQR
- `time.perf_counter()` for timing
- `tracemalloc` for peak-memory measurements

Memory measurements represent traced peak allocations during the measured operation, excluding the pre-existing input data.

### Main observations

- Knapsack dynamic programming achieved better cargo values than the greedy baseline on the tested quality cases, but required more computation.
- Dijkstra was substantially faster than Bellman-Ford on the deliberately difficult path-graph experiment.
- The binary heap outperformed repeated maximum scanning as input size increased.
- The two-row edit-distance implementation reduced memory usage substantially compared with storing the complete DP table.
- KMP outperformed naive matching on the tested pattern-matching workload.
- Held-Karp scaled better than brute-force TSP on the tested small instances.
- Divide-and-conquer closest-pair search outperformed brute force as point counts increased.
- Karatsuba became faster than schoolbook multiplication on the larger tested operands.
- Kruskal and Prim did not have one consistent runtime winner across all tested graph sizes.

These observations describe the tested workloads and should not be interpreted as guarantees for every possible input.

## Campaign Comparison

The primary campaign uses:

- Knapsack dynamic programming.
- Dijkstra route planning.
- Kruskal infrastructure planning.

The baseline uses:

- Greedy cargo selection.
- Bellman-Ford route planning, with a Dijkstra fallback for sufficiently large workloads.
- Prim infrastructure planning.

Three Tier-L cases were compared:

| Case | Completed days | Primary cargo value | Baseline cargo value |
|---|---:|---:|---:|
| 1-44 | 7 | 267,411 | 267,395 |
| 2-45 | 7 | 175,963 | 175,940 |
| 4-40 | 2 | 52,852 | 52,810 |
| **Total** | **16** | **496,226** | **496,145** |

Across the completed days, route costs and cable totals were identical between the two approaches. The primary campaign achieved 81 more units of cargo value across these cases.

The primary campaign took longer in the measured runs. This is consistent with the additional computation required by exact optimization, but the campaign timing difference should not be attributed to one algorithm alone.

## Limitations

- Exact TSP is limited to small instances because Held-Karp has exponential time and space requirements.
- Larger TSP instances use heuristics and do not guarantee an optimal tour.
- The Vertex Cover solver may return a valid upper-bound solution without proving minimum cardinality.
- Greedy knapsack can produce suboptimal cargo selections.
- Earliest-finish greedy scheduling does not solve the general weighted interval scheduling problem.
- Benchmark timings depend on hardware, Python version, input characteristics, and system load.
- The experimental results cover selected workloads and do not establish universal performance guarantees.

## Reproducibility

To reproduce the project:

1. Clone the repository.
2. Install dependencies from `requirements.txt`.
3. Extract the supplied dataset into `data/phase2_datasets/`.
4. Run the integrated campaign using `main.py`.
5. Run the relevant benchmark and analysis scripts.
6. Run the test suite using the command in the Testing section.

The sampling seed defaults to 53. Specify the same seed and input cases to reproduce campaign selections.

## Repository Structure

```text
lifeline/
├── data/
│   └── phase2_datasets/
├── docs/
├── experiments/
│   ├── analyze_cde.py
│   ├── analyze_ghi.py
│   ├── bench_cde.py
│   ├── member1_experiments.py
│   └── member3_experiments.py
├── results/
│   ├── comparison_tables/
│   ├── plots/
│   ├── sample_outputs/
│   ├── results.csv
│   ├── results_cde.csv
│   ├── results_g_h_i.csv
│   └── results_all.csv
├── src/
├── tests/
├── main.py
└── requirements.txt
```

## License and Dataset

Refer to the supplied project and dataset materials for applicable usage and distribution conditions.