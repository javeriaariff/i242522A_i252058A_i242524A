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

TODO: Document the exact dataset files, expected columns, and any preprocessing performed by the loader.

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

TODO: Implement the command-line entry point and replace this example with the verified command.

```bash
python main.py
```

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
