# LIFELINE Relief-Command Engine — Phase 2

**Group:** 53  
**Members:**
- Zainab Tariq — 24i-2524
- Yusra Shehzad — 24i-2058
- Javeria Arif — 24i-2522

> This is a starter structure. Items marked TODO must be completed and verified by the group. Do not report placeholder modules or empty results as completed work.

## 1. Project overview

Implement and integrate the selected algorithms from the Phase 1 algorithm-selection proposal into a working LIFELINE relief-command engine. The engine should load and validate input data, execute decision modules, coordinate campaign decisions, and produce reproducible outputs and performance measurements.

## 2. Phase 1 materials retained

- `generator/`: Phase 1 data-generation code.
- `validator/`: Phase 1 validation code and existing validator test cases.
- `cases.xlsx`: Phase 1 generated cases.
- `algorithm report.pdf`: selected algorithms, rationale, and proposed member ownership.
- `approach.md`, `members.txt`, and `validation_report.txt`: supporting Phase 1 documentation.

The Phase 1 generator's small-instance routines are not substitutes for implementing the Phase 2 decision algorithms.

## 3. Dataset

The supplied dataset archive is stored at `data/phase2_datasets.zip`. Extract it before running the engine, for example:

```bash
python -m zipfile -e data/phase2_datasets.zip data/phase2_datasets
```

Dataset version: **master_release_v1** (2026-11-12); checksums are in `data/phase2_datasets/CHECKSUMS.txt`.
Member 1 modules use `cases`, `crates`, `locations`, `roads`, `waves` and (for tests) `claims`. The loader
(`src/data_loader.py`) streams each CSV and keeps only the requested `case_id`s, converts the integer columns,
and raises `DataError` for a missing file/column or a malformed number. Samples follow Section 4.3 (`sample_cases`:
positions `seed mod 7, +7, ...` of a tier, group seed 53); `pool_crates` and `synthetic_graph` implement the pooling rules.

## 4. Setup

Recommended: Python 3.10 or newer.

```bash
python -m venv .venv
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

## 5. Dependencies

Install dependencies from `requirements.txt`. Add every external dependency used by the final implementation and pin versions after testing.

## 6. Run command

```bash
python main.py campaign --cases 53-00 --compare                     # 7-day campaign, primary vs baseline
python main.py campaign --tier L --n 1 --seed 53 --compare --out results/sample_outputs/x.json
python main.py experiments                                          # Member 1 experiments -> results/
```
(The campaign currently chains the Member 1 modules B -> A -> F; other modules plug in through `extra_modules`.)

## 7. Problem definitions and selected algorithms

Use `algorithm report.pdf` as the authoritative Phase 1 selection record. Implement and document:

| Module | Problem | Primary algorithm | Baseline |
|---|---|---|---|
| A | Relief inventory | 0/1 Knapsack DP | Value/kg greedy |
| B | Route planning | BFS and Dijkstra | Bellman-Ford on small cases |
| C | Rescue scheduling | Weighted Interval Scheduling DP | Earliest-finish greedy |
| D | Emergency queue | Binary max-heap | Repeated maximum scan |
| E | Radio logs | KMP, edit-distance DP, Huffman coding | Naive matching; reference DP |
| F | Network planning | Kruskal with DSU | Prim |
| G | Chains and cuts | Matrix-chain DP and rod-cutting DP | Exhaustive search on small cases |
| H | Hard planning | DPLL, subset-sum DP / Meet-in-the-Middle, Held-Karp / heuristic TSP, parameterised Vertex Cover | Exhaustive search on small cases |
| I | Nearest sites and checksums | Closest-pair divide and conquer; Karatsuba | All-pairs scan; schoolbook multiplication |

TODO: For each module, specify input schema, output schema, constraints, edge cases, and exact-versus-heuristic guarantees.

## 7a. Member 1 — Modules A, B, F (Zainab Tariq)

**Files:** `src/decision_modules/module_a.py`, `module_b.py`, `module_f.py`, `src/structures.py` (own binary heap, DSU, merge sort),
`src/data_loader.py`, `src/validation.py`, `src/campaign_coordinator.py`, `experiments/member1_experiments.py`, tests under `tests/`.
No library routine performs a core algorithm: the heap, DSU and the sort used by Kruskal and the greedy baseline are our own (`src/structures.py`); `heapq` and `networkx` are not used. Python's built-in `sorted`/`list.sort` appear only for id-ordering and adjacency preprocessing.
`pytest`, `matplotlib`, `pandas`, `openpyxl` are used only for tests, plots and Excel I/O.

| Module | Input | Output | Constraints / edge cases | Guarantee |
|---|---|---|---|---|
| A `solve(crates, capacity, "dp"/"greedy")` | crate dicts (`crate_id, weight, value`), integer capacity | `selected` crate ids, `total_value`, `total_weight`, `status` (`OK`/`NOTHING_FITS`), `ops` | capacity >= 0 integer, weight > 0, value >= 0, unique ids, else `ValueError`; nothing fits -> `NOTHING_FITS`, never a fake load | DP exact; greedy (exact fraction ratio) is a heuristic |
| B `solve(graph, src, target, "dijkstra"/"bellman_ford")` | graph from `build_graph(locations, roads, blocked)` | `status` `OK`/`NO_ROUTE`, cheapest `route` + `cost`, `reachable` set, `fewest_roads_route` (BFS, ascending ids) | step cost = minutes + penalty of destination (directed); bad source/target -> `ValueError`; unreachable target -> `NO_ROUTE` | both exact (costs are positive) |
| F `solve(nodes, roads, blocked, "kruskal"/"prim")` | nodes to span (reachable set), roads, closed roads | `roads`, `total_cable`, `components`, `status` `OK`/`FOREST`/`EMPTY` | blocked roads never used; disconnected nodes give `FOREST` | both exact; the edge order (cable, road_no) makes the MST unique, so both return the same set |

Calendar helpers (Section 7.4): `module_a.apply_day_values` (x2 tools day 2, x2 food day 3, x3 medicine day 5, integer values so floor is exact),
`module_b.apply_day_world` (day 2 minutes x1.5 rounded up, day 4 penalties >= 2 doubled), `module_b.blocked_roads`
(day d in 2..5 -> wave index `(d-2) mod number_of_waves` of the sorted wave numbers; days 6, 7 -> union of all waves).

**Operation counts (ops column of `results.csv`):** A-DP = table cells computed; A-greedy = key comparisons + element moves of the sort;
B-BFS/Dijkstra = nodes visited + edges examined + relaxations + queue operations; B-Bellman-Ford = edges examined + relaxations;
F-Kruskal = edges examined + find steps + unions + sort comparisons; F-Prim = edges examined + queue operations + heap comparisons.
B `dijkstra` rows time `solve`, i.e. one BFS (reachability / fewest-roads route) plus Dijkstra.

**Tests:** `python -m pytest tests -q` -> unit (modules, structures, loader, validation), reference (Floyd-Warshall, subset enumeration,
edge-subset enumeration kept in `tests/reference/ref_impl.py`), integration on the master dataset (tier-S claims `cargo_opt`, traps 47 and 48),
and 5 fault-injection tests (wrong knapsack boundary, wrong tie rule, penalty on the wrong end, Kruskal order reversed, Dijkstra never relaxing)
where the check suite must fail on each mutant.

**Measured results (sandbox, 1 CPU, CPython 3.12 - re-run on your own machine):** see `results/results.csv`,
`results/comparison_tables/growth_fits.csv`, `results/plots/`, `prediction_log.md` (P01-P07).
Highlights: DP time slope 2.09 +- 0.07 in n; greedy loses 41-45 % of value on trap 47 and 5.4 % on average on 20 tier-S cases;
Bellman-Ford ~ Dijkstra on random sparse graphs but 215x slower on a 1600-node path with adversarial ids; Kruskal 1.0-2.0x faster than Prim.

### Recommendation for the lead designer (Member 1 modules; Problem N)
| Module | Ship | Evidence | Assumption | Wrong when ... measure that tells you |
|---|---|---|---|---|
| A | Knapsack DP (exact) | trap 47: greedy -41..45 % value; 20 tier-S cases: greedy -5.4 % on average (A_quality table) | integer weights, W up to a few 10^4 | n*W above ~5x10^7 cells (DP ~ 4 s per day in pure Python, ~70 ns/cell, `A_scale_n`): watch cells computed per day and switch to greedy + a DP on the leftover capacity |
| B | Dijkstra + BFS (exact) | `B_path_worst`: Bellman-Ford 215x slower at V=1600, slope 2.05 vs 1.01 | costs positive, map up to some thousand nodes | negative or time-varying costs appear, or V > ~10^5 where the pure-Python heap dominates: watch `queue_ops` and day runtime |
| F | Kruskal + DSU | `F_scale_V`: 1.0-2.0x faster than Prim, same tree | sparse map (E ~ 1.5 V), sorted once per day | dense maps (E >> V log V) or an already sorted/streamed edge list: Prim with a heap/array would win; watch E/V and the sort-comparison share of ops |

Top three failure modes of the whole engine (Member 1 view): (1) knapsack time explodes when capacity and crate count both grow (cells = n*W);
(2) an unreachable destination because closures cut the map (e.g. trap 48 day 2: trip skipped, no load) - the engine reports it but cannot plan a detour by air/boat;
(3) calendar rules interpreted differently by the staff (wave index convention, rounding) change every number - the convention is documented above and tested.

**Known limitations (Member 1):** pure-Python DP stores n*(W+1) bytes for reconstruction (~7 MB at n=800); the greedy baseline is the
"add if it fits" variant; Bellman-Ford is skipped in the campaign when V*E > 2x10^6 (Dijkstra used, noted in the output);
`A_scale_n` used W = 20n which the DP clips to the total weight; the measurements were taken in a 1-CPU sandbox.

## 8. Architecture

- `src/data_loader.py`: load source datasets.
- `src/validation.py`: validate schemas, values, and cross-file constraints.
- `src/decision_modules/`: algorithm implementations A–I.
- `src/campaign_coordinator.py`: coordinate module execution and combine decisions.
- `main.py`: command-line entry point.

## 9. Testing

```bash
pytest -q
```

Place tests in the matching `tests/` subdirectory:
- `unit/`: individual functions and edge cases.
- `integration/`: data loading, validation, module interaction, and end-to-end flow.
- `reference/`: compare results with trusted brute-force/reference solutions on small inputs.
- `fault_injection/`: malformed, missing, inconsistent, and failure-inducing inputs.

TODO: Add test coverage summary and verified test command/output.

## 10. Experiments and results

Store raw measurements in `results/results.csv` or `.xlsx`, plots in `results/plots/`, comparison tables in `results/comparison_tables/`, and representative outputs in `results/sample_outputs/`.

Measure runtime and memory across documented input sizes. Record hardware, Python version, repetitions, timing method, memory method, and whether preprocessing is included. Generate all reported results by running the submitted code.

## 11. Recommendation

TODO: Recommend the selected algorithms based on correctness, runtime, memory, scalability, and observed experiment results. Distinguish exact algorithms from heuristics.

## 12. Known limitations

TODO: List limitations supported by implementation and experiments, including input-size limits, worst-case behaviour, heuristic quality, and assumptions about input data.

## 13. Reproducibility

TODO: Provide exact commands to reproduce tests, experiments, plots, and sample outputs. Record random seeds wherever randomness is used.

## 14. Contributions

Each member should commit their own work using their own Git identity. Summarise contributions here and retain the repository history.
