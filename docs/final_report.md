# LIFELINE — Phase 2 Final Project Report

**Group:** 53  
**Course:** Algorithm Design and Analysis  
**Institution:** FAST-NUCES, Islamabad  
**Iteration:** 2

## Team Members

| Member | Name | Student ID | Modules |
|---|---|---|---|
| 1 | Zainab Tariq | 24i-2524 | A, B, F |
| 2 | Yusra Shehzad | 24i-2058 | C, D, E |
| 3 | Javeria Arif | 24i-2522 | G, H, I |

---

## 1. Introduction and Objectives

LIFELINE is a relief-campaign decision support system designed to coordinate computational tasks involved in emergency response. These tasks include selecting cargo under capacity constraints, planning routes, constructing infrastructure networks, scheduling rescue operations, processing radio messages, and solving additional optimization and decision problems.

The objective of Phase 2 was to implement and integrate the algorithms selected in the Phase 1 proposal into a working system. The project also aimed to evaluate the algorithms through correctness tests, reference comparisons, campaign execution, and performance experiments.

The main objectives were:

- Implement the selected algorithms for Modules A through I.
- Integrate the modules into a common execution system.
- Load and validate the supplied Phase 2 dataset.
- Compare selected primary algorithms against alternative or baseline implementations.
- Test correctness using unit tests, reference implementations, integration tests, and fault injection.
- Measure runtime, memory usage, and scaling behaviour.
- Document the guarantees and limitations of exact and heuristic approaches.

The completed implementation includes nine algorithm modules, a campaign coordinator, dataset loaders, test suites, and separate benchmark and analysis scripts.

## 2. Problem Definitions and Constraints

The project contains nine modules representing different algorithmic problems.

| Module | Problem | Main algorithm |
|---|---|---|
| A | Select indivisible cargo crates under a weight limit while maximizing value | 0/1 Knapsack DP |
| B | Find minimum-cost routes and minimum-hop routes | Dijkstra and BFS |
| C | Select compatible rescue windows while maximizing total value | Weighted Interval Scheduling DP |
| D | Select the highest-priority available alarm | Binary Max-Heap |
| E | Search radio logs, calculate edit distance, and encode messages | KMP, Edit-Distance DP, Huffman |
| F | Connect required locations at minimum total cable cost | Kruskal with DSU |
| G | Optimize matrix multiplication order and drum cutting | Matrix Chain DP and Rod Cutting DP |
| H | Solve SAT, Subset Sum, TSP, and Vertex Cover | DPLL, Subset Sum DP, Held-Karp/heuristics, parameterized branching |
| I | Find the closest pair of points and multiply large integers | Divide and Conquer, Karatsuba |

The input constraints differ by problem. Some algorithms are practical only for relatively small instances, while others are designed to scale to larger inputs.

Important constraints include:

- Cargo crates are indivisible and total weight cannot exceed capacity.
- Route costs are non-negative, allowing Dijkstra's algorithm.
- Rescue windows may touch at endpoints and compatibility must be handled consistently.
- Radio matching must include overlapping occurrences.
- Matrix-chain multiplication must minimize scalar multiplication cost.
- Rod cutting must maximize revenue for the specified length.
- TSP requires a closed tour through the supplied sites.
- Vertex Cover must cover every edge while respecting a supplied parameter or upper bound.
- Closest-pair calculations use two-dimensional integer coordinates.
- Large integer multiplication must return the exact product.

The implementation uses exact algorithms where the input size and problem structure make them practical, and clearly identifies heuristic results where exact computation is too expensive.

## 3. System Architecture and Implementation

### 3.1 Dataset and loading layer

The project uses the `master_release_v1` Phase 2 dataset. The extracted files are stored under:

`data/phase2_datasets/`

The dataset contains 3,622 cases distributed across 75 groups.

| Tier | Number of cases |
|---|---:|
| S | 1,429 |
| M | 1,461 |
| L | 440 |
| X | 292 |
| **Total** | **3,622** |

The data loader reads CSV tables, checks required headers, converts declared numeric columns, and filters records by case ID.

Large CSV files are processed incrementally rather than loading entire files into memory. This is important because some source tables contain millions of rows.

The Member 3 loader supports the following additional tables:

- `pipeline_dims`
- `drum_prices`
- `safety_rules`
- `safety_planted`
- `rations`
- `sites`
- `tour`
- `sensor_edges`
- `sensor_cover`

The existing `claims` table is also retained.

### 3.2 Campaign coordinator

The integrated campaign runner loads a selected case, validates its inputs, and executes the campaign decision modules.

The primary campaign combines:

- Module A: dynamic programming for cargo selection.
- Module B: Dijkstra for weighted route planning.
- Module F: Kruskal for infrastructure planning.

Member 2's campaign modules are integrated through the campaign coordinator's additional-module interface.

The baseline campaign uses alternative algorithms for comparison:

- Greedy cargo selection.
- Bellman-Ford route planning, with a Dijkstra fallback for sufficiently large workloads.
- Prim for infrastructure planning.

The runner can execute individual cases or sample cases from a selected tier. It can also run the baseline campaign and save the results as JSON.

### 3.3 Additional decision modules

Modules G, H, and I are executed through their respective `solve()` interfaces using the data loaded for each case.

The results are included in the integrated output alongside the campaign decisions.

### 3.4 Execution output

The main runner supports:

- Selecting individual case IDs.
- Sampling a tier with a specified seed.
- Running primary and baseline campaigns.
- Saving structured JSON output.

This provides a common execution path for testing individual cases and larger dataset samples.

## 4. Algorithm Design and Correctness

### 4.1 Module A — Cargo Selection

The primary implementation uses 0/1 Knapsack dynamic programming.

Each crate is either selected or not selected. The algorithm computes the maximum achievable cargo value without exceeding the available capacity.

The greedy value-to-weight ratio implementation is retained as a baseline.

The DP algorithm provides an optimal solution for the modeled 0/1 Knapsack instance, with pseudo-polynomial complexity \(O(nW)\), where \(n\) is the number of crates and \(W\) is the capacity.

The greedy algorithm is faster but does not guarantee an optimal solution.

### 4.2 Module B — Route Planning

The module provides:

- BFS for minimum-hop routes.
- Dijkstra for minimum-cost routes.
- Bellman-Ford as an alternative comparison algorithm.

BFS minimizes the number of edges, not total travel cost. Dijkstra is used for weighted shortest paths because route costs are non-negative.

Bellman-Ford provides an independent shortest-path comparison but has \(O(VE)\) time complexity.

The tests cover blocked roads, unreachable destinations, directed destination penalties, and cases where the cheapest route differs from the route with the fewest roads.

### 4.3 Module C — Rescue Scheduling

Weighted interval scheduling is solved using dynamic programming.

The algorithm sorts intervals, computes compatible predecessors, and uses a recurrence to decide whether including an interval produces a better result.

Its time complexity is \(O(n\log n)\), including sorting and predecessor lookup.

Earliest-finish-time greedy is retained as a baseline for the unweighted maximum-count problem. It is not a general replacement for weighted interval scheduling because it does not necessarily maximize arbitrary interval values.

### 4.4 Module D — Emergency Queue

The primary implementation uses a binary max-heap to select the highest-priority available alarm.

Heap insertion and removal take \(O(\log n)\) time.

Repeated maximum scanning is used as a baseline. It requires \(O(n)\) time for each selection and becomes less efficient as the number of alarms increases.

### 4.5 Module E — Radio and Text Processing

The module includes three algorithmic components:

**KMP pattern matching:** Finds occurrences of a pattern in a text, including overlapping occurrences. Its time complexity is \(O(N+M)\) for text length \(N\) and pattern length \(M\).

**Edit distance:** Dynamic programming computes the minimum number of insertions, deletions, and substitutions needed to transform one string into another. The full-table implementation uses \(O(ab)\) time and space for strings of lengths \(a\) and \(b\).

**Huffman coding:** Constructs a binary prefix-free code using symbol frequencies. The implementation records the resulting codes and encoded size.

The project also includes naive pattern matching and alternative edit-distance implementations for comparison.

### 4.6 Module F — Infrastructure Planning

Kruskal's algorithm with Disjoint Set Union constructs a minimum spanning tree by selecting edges in increasing weight order while avoiding cycles.

Prim's algorithm is retained as an independent comparison.

Both algorithms solve the minimum spanning tree problem when the required graph is connected. If the graph is disconnected, the result is a spanning forest.

### 4.7 Module G — Matrix Chain and Rod Cutting

**Matrix Chain Multiplication**

The bottom-up dynamic programming implementation computes the minimum scalar multiplication cost and the corresponding split structure.

Its complexity is \(O(n^3)\) time and \(O(n^2)\) space.

A top-down memoized implementation is used for comparison. Since repeated subproblems are cached, this implementation also has polynomial complexity rather than behaving like an uncached exponential search.

**Rod Cutting**

The bottom-up DP computes the maximum revenue obtainable for a given rod length and records the selected cuts.

Its time complexity is \(O(L^2)\), with \(O(L)\) auxiliary space.

A top-down memoized implementation is used as a reference.

Both implementations were compared on identical inputs and produced matching maximum-revenue results in the paired experiments.

### 4.8 Module H — Hard Planning Problems

Module H contains four distinct problems.

**3-SAT**

DPLL uses recursive branching and propagation to determine whether an assignment satisfies the supplied clauses.

Its worst-case complexity is exponential. The implementation is tested on satisfiable and unsatisfiable formulas, and planted assignments are checked against the generated rules.

**Subset Sum**

The primary approach uses dynamic programming for manageable targets. A meet-in-the-middle or exhaustive comparison is used for smaller instances.

The DP approach has pseudo-polynomial complexity \(O(nT)\), where \(T\) is the target.

**Travelling Salesperson Problem**

Held-Karp provides an exact solution for small instances. The integrated solver uses it for at most 16 sites.

For larger instances, the implementation uses Nearest Neighbour followed by 2-opt for instances up to 500 sites. Above that threshold, it uses Nearest Neighbour.

These larger-instance methods are heuristics and do not guarantee an optimal tour.

**Vertex Cover**

The implementation uses parameterized branching to find a cover within a supplied upper bound.

A valid returned cover demonstrates that every edge is covered. However, the integrated solver does not always prove that the returned cover has minimum cardinality. Such results are therefore reported as valid upper-bound solutions rather than proven optima.

### 4.9 Module I — Closest Pair and Multiplication

**Closest Pair**

The divide-and-conquer implementation finds the minimum-distance pair of points.

For Euclidean distance, the expected complexity is \(O(n\log n)\). A brute-force implementation with \(O(n^2)\) complexity is retained as a comparison.

Correctness comparisons use the resulting distance rather than requiring identical point-pair identities, since multiple pairs may share the same minimum distance.

**Karatsuba Multiplication**

Karatsuba recursively splits large integers and reduces the number of recursive multiplications.

Its asymptotic complexity is \(O(n^{\log_2 3})\), compared with \(O(n^2)\) for schoolbook multiplication.

Schoolbook multiplication is retained because it can be faster for smaller operands due to lower overhead.

## 5. Testing Strategy and Results

The project uses several levels of testing.

### 5.1 Unit tests

Unit tests check individual algorithm behaviour, including:

- Empty inputs and boundary conditions.
- Invalid inputs.
- Tie-breaking behaviour.
- Reconstruction of selected solutions.
- Deterministic outputs.
- Comparison against alternative implementations.

### 5.2 Reference tests

Reference tests compare selected algorithms with independent implementations or known reference results.

Examples include:

- Dijkstra against Floyd-Warshall.
- Minimum spanning tree results against enumeration.
- Knapsack against exhaustive subset evaluation.
- Matrix Chain and Rod Cutting against memoized references.
- Held-Karp against brute-force TSP on small instances.
- Closest Pair against brute-force distance calculations.
- Karatsuba against schoolbook multiplication.

### 5.3 Integration tests

Integration tests exercise the dataset loader and campaign execution path.

They verify that selected cases load successfully, validation passes, and integrated modules preserve their expected invariants.

### 5.4 Fault-injection tests

Fault-injection tests introduce deliberate algorithmic faults to check whether the test suite detects them.

The tested faults include knapsack boundary handling, greedy tie rules, route penalties, Kruskal ordering, and shortest-path relaxation.

### 5.5 Test results

The completed test run reported:

| Result | Count |
|---|---:|
| Passed | 93 |
| Failed | 0 |
| Warnings | 1 |

The warning originated from the installed AnyIO pytest plugin, which uses a deprecated pytest alias. It was not a failure in the project tests.

Additional dataset checks included:

- Tier S: 50 sampled cases, with 300 of 300 available reference checks passing.
- Tier M: 10 sampled cases, with 30 of 30 available checks passing.
- Tier L: 10 sampled cases completed with the available planted-reference and validity checks passing.
- Tier X: case `2-46` completed successfully through the integrated runner.

Some reference comparisons are not available for every tier. For example, Tier M cases do not contain the same claims as Tier S, and exact TSP comparison is not practical for large site counts. These unavailable checks are not counted as failures.

## 6. Experimental Setup

### 6.1 Hardware and software

The recorded experimental environment was:

| Property | Value |
|---|---|
| Operating system | Windows 11 |
| Processor identifier | Intel64 Family 6 Model 142 Stepping 12 |
| Logical CPU count | 8 |
| Python implementation | CPython |
| Python version | 3.14.2 |
| Benchmark threading | Single-threaded |

The dependency versions used were:

- pytest 9.2.0
- pandas 3.0.0
- openpyxl 3.1.5
- matplotlib 3.10.8

### 6.2 Measurement methodology

The benchmark scripts use:

- One discarded warm-up run.
- Five timed runs.
- Median runtime as the reported central measurement.
- Inclusive-quartile interquartile range.
- `time.perf_counter()` for timing.
- `tracemalloc` for peak traced memory.

Memory is measured in a separate run and represents traced allocations during the operation, excluding the input data that already existed before measurement.

The experiments include synthetic scaling inputs, selected real dataset cases, and paired algorithm comparisons using identical inputs.

The results are environment-dependent and should be interpreted as measurements of the tested workloads rather than universal runtime guarantees.

## 7. Performance Results

The three members generated separate benchmark files and analysis outputs.

The combined file `results/results_all.csv` contains 229 successful rows.

| Module | Benchmark rows |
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

All 229 rows reported status `OK`.

### 7.1 Module A — Knapsack

For the scaling experiment, DP runtime increased as the number of crates increased.

| Crates | DP median (ms) | Greedy median (ms) |
|---:|---:|---:|
| 25 | 0.517 | 0.073 |
| 50 | 3.011 | 0.138 |
| 100 | 9.974 | 0.321 |
| 200 | 38.076 | 0.725 |
| 400 | 153.447 | 1.758 |

The greedy algorithm was substantially faster, but its solution quality varied.

On 23 tested quality cases:

- 7 cases produced identical DP and greedy values.
- Median greedy quality gap was 1.22%.
- Mean gap was 10.41%.
- Maximum gap was 45%.

The large mean relative to the median reflects a small number of cases where greedy performed substantially worse. The results support using DP when solution quality is important and capacity is manageable.

### 7.2 Module B — Shortest Paths

On the deliberately difficult path-graph experiment:

| Vertices | Dijkstra (ms) | Bellman-Ford (ms) |
|---:|---:|---:|
| 50 | 0.093 | 0.613 |
| 100 | 0.209 | 2.310 |
| 200 | 0.362 | 10.268 |
| 400 | 1.488 | 35.287 |
| 800 | 1.417 | 127.844 |

Bellman-Ford became substantially slower as graph size increased on this workload.

BFS was faster in the unweighted graph experiment, but it optimizes hop count rather than weighted route cost and therefore solves a different objective.

### 7.3 Module C — Scheduling

The weighted interval scheduling DP was compared with earliest-finish greedy across increasing input sizes.

At 8,000 intervals:

- Weighted DP: 26.110 ms.
- Greedy: 6.088 ms.

The greedy algorithm is suitable for unweighted maximum-count scheduling, but its runtime advantage does not make it a correct replacement for weighted scheduling.

### 7.4 Module D — Priority Queue

The heap and repeated-scan implementations showed increasing performance differences.

| Alarms | Heap (ms) | Repeated scan (ms) |
|---:|---:|---:|
| 250 | 1.065 | 1.526 |
| 500 | 2.011 | 5.157 |
| 1,000 | 4.480 | 21.642 |
| 2,000 | 13.657 | 100.830 |
| 4,000 | 25.794 | 512.616 |
| 8,000 | 74.441 | 1,985.139 |

At 8,000 alarms, repeated scanning took approximately 26.7 times as long as the heap implementation.

### 7.5 Module E — Text Processing

The two-row edit-distance implementation reduced memory usage compared with the full table.

At string length 800:

| Implementation | Runtime | Peak memory |
|---|---:|---:|
| Full table | 320.716 ms | 21,141.66 KB |
| Two rows | 203.929 ms | 62.73 KB |

The two-row method reduces auxiliary space to linear memory, but it does not directly retain the full DP table needed for straightforward edit-script reconstruction.

For KMP versus naive matching on the tested repetitive-pattern workload, at text length 80,000:

- KMP: 26.243 ms.
- Naive: 469.785 ms.

The experiment demonstrates the advantage of KMP on this workload. It does not establish empirical behaviour for every possible pattern and text combination.

### 7.6 Module F — Minimum Spanning Tree

Kruskal and Prim were compared on synthetic graphs.

There was no consistent winner across all tested graph sizes. The relative performance depended on graph size, density, and implementation overhead.

Both algorithms remain valid MST approaches for connected graphs.

### 7.7 Module G — Matrix Chain and Rod Cutting

The paired experiments used identical inputs for both implementations.

For Matrix Chain at 20 matrices:

- Bottom-up DP: 0.282 ms.
- Top-down memoized: 0.821 ms.

For Rod Cutting at length 120:

- Bottom-up DP: 0.543 ms.
- Top-down memoized: 2.297 ms.

The bottom-up implementations were faster and used less memory in the tested cases. Both approaches returned matching principal results.

### 7.8 Module H — Decision Problems

For Subset Sum, at 18 values:

- DP: 0.177 ms.
- Exhaustive comparison: 54.585 ms.

For exact TSP, at 10 sites:

- Held-Karp: 9.080 ms.
- Brute force: 1,595.227 ms.

The experiment illustrates why Held-Karp is preferable to brute-force permutation enumeration for small exact TSP instances.

For larger TSP cases, the integrated solver uses heuristics.

In Tier-X case `2-46`, involving 234 sites:

| Method | Tour length |
|---|---:|
| Nearest Neighbour | 3,746 |
| Nearest Neighbour + 2-opt | 2,986 |
| Planted reference tour | 3,384 |

The 2-opt result was 760 units shorter than the Nearest Neighbour tour and 398 units shorter than the planted reference tour.

This is evidence that the heuristic improved the tested route. It is not proof that the resulting tour is globally optimal.

Vertex Cover experiments also demonstrated that the solver can find valid covers within supplied bounds. The implementation does not claim minimum cardinality unless optimality is separately established.

### 7.9 Module I — Closest Pair and Multiplication

For 600 points:

- Divide and conquer closest pair: 2.852 ms.
- Brute force: 44.137 ms.

For 256-digit multiplication:

- Karatsuba: 7.179 ms.
- Schoolbook: 17.999 ms.

For short operands, schoolbook multiplication could be faster because Karatsuba has additional recursive overhead. The results support using Karatsuba for larger operands.

### 7.10 Campaign Comparison

Three Tier-L cases were used to compare the primary and baseline campaigns.

| Case | Completed days | Primary cargo value | Baseline cargo value |
|---|---:|---:|---:|
| 1-44 | 7 | 267,411 | 267,395 |
| 2-45 | 7 | 175,963 | 175,940 |
| 4-40 | 2 | 52,852 | 52,810 |
| **Total** | **16** | **496,226** | **496,145** |

Across the 16 completed days:

- Primary cargo value was 81 units higher.
- Route costs were identical.
- Cable totals were identical.
- Both approaches had the same completion status for the compared days.

The primary campaign was slower in the measured runs. The primary configuration uses exact cargo optimization and different route and network algorithms, so the overall difference reflects the combined campaign workload rather than one isolated algorithm.

The separate isolated knapsack experiment on 18 daily crate inputs showed a median DP-to-greedy runtime ratio of approximately 50.86. DP produced a higher cargo value in 15 inputs and tied in 3. Some tested inputs belonged to days that were skipped in the integrated campaign, so this isolated experiment should not be interpreted as a direct measurement of all completed campaign days.

### 7.11 Generated Results

The benchmark and analysis artifacts are stored in:

- `results/results.csv`
- `results/results_cde.csv`
- `results/results_g_h_i.csv`
- `results/results_all.csv`
- `results/comparison_tables/`
- `results/plots/`
- `results/hardware.txt`

The plots provide visual comparisons of runtime and scaling behaviour for the implemented algorithms.

## 8. Recommendations

Based on the correctness tests and measured experiments, the following choices are recommended.

1. **Cargo selection:** Retain 0/1 Knapsack DP as the primary approach when capacity is manageable. Greedy is useful when speed is more important than exact cargo value, but it should remain a baseline.
2. **Route planning:** Use Dijkstra for weighted non-negative routes and BFS only when minimum hop count is the actual objective.
3. **Scheduling:** Retain weighted interval scheduling DP for value maximization. Use earliest-finish greedy only for the unweighted maximum-count problem.
4. **Priority queue:** Use the binary max-heap for larger alarm workloads.
5. **Radio processing:** Retain KMP for pattern matching. Use a memory-efficient edit-distance implementation when only the distance is required; retain additional reconstruction storage when an edit script is needed.
6. **Infrastructure:** Kruskal and Prim are both suitable MST methods. Select based on graph representation and measured workload rather than assuming one is always faster.
7. **Matrix Chain and Rod Cutting:** Retain bottom-up DP as the primary implementation for predictable performance and lower overhead.
8. **Hard planning:** Use exact methods only within practical input limits. Clearly label heuristic TSP results and unproven Vertex Cover upper bounds.
9. **Large integer multiplication and closest pair:** Retain divide and conquer and Karatsuba for larger inputs, while recognizing that simpler methods may be faster on small instances.

The overall recommendation is to select algorithms based on both correctness guarantees and workload size. Runtime alone is not sufficient when the alternative produces a lower-quality or non-optimal result.

## 9. Known Limitations and Future Improvements

The project has several limitations.

- Held-Karp TSP is restricted to small instances because of its exponential resource requirements.
- Larger TSP instances use heuristics and do not guarantee an optimal tour.
- Vertex Cover results may be valid upper bounds without a proof of minimum cardinality.
- Greedy cargo selection may be substantially worse than the DP optimum.
- Earliest-finish greedy does not solve general weighted interval scheduling.
- The two-row edit-distance approach does not retain the full table for straightforward edit-script reconstruction.
- DPLL and parameterized Vertex Cover branching have exponential worst-case behaviour.
- Benchmark results depend on machine configuration, Python implementation, input distribution, and system load.
- The benchmark suite covers selected workloads rather than every possible input distribution.

Possible future improvements include:

- Stronger approximation and local-search methods for large TSP instances.
- Improved kernelization and branching strategies for Vertex Cover.
- More extensive performance testing on additional dataset cases.
- Separate measurements of campaign modules to better isolate end-to-end bottlenecks.
- More systematic memory profiling for large real-world inputs.
- Additional tests for malformed and extreme-scale datasets.

## 10. Individual Contributions

### Member 1 — Zainab Tariq, 24i-2524

**Phase 1:** Generated crates, locations, roads, and closure waves, and contributed related validation and algorithm tests.

**Phase 2:** Implemented and benchmarked Modules A, B, and F, covering cargo selection, route planning, and minimum spanning tree construction.

### Member 2 — Yusra Shehzad, 24i-2058

**Phase 1:** Generated radio logs, patterns, reports, rescue windows, and incidents, and contributed their validation checks and data-signature/trap handling.

**Phase 2:** Implemented and benchmarked Modules C, D, and E, covering weighted scheduling, priority queues, pattern matching, edit distance, and Huffman coding.

### Member 3 — Javeria Arif, 24i-2522

**Phase 1:** Generated sites and tours, pipeline dimensions, drum prices, sensor graphs and covers, safety rules, and ration selections. Contributed generator/validator integration, hard-problem checks, and Tier-S claims.

**Phase 2:** Implemented and benchmarked Modules G, H, and I, covering matrix-chain multiplication, rod cutting, SAT, Subset Sum, TSP, Vertex Cover, closest pair, and Karatsuba multiplication. Also contributed to the Member 3 data loader, integrated execution, and benchmark analysis.

### Group integration

The group combined the individual modules into the campaign execution system, tested their interfaces, compared primary and baseline configurations, and produced the combined benchmark results and documentation.

The repository history records the integration and optimization commits. Individual contribution claims should be checked against the final Git history before submission.

## 11. Reproducibility Instructions

Run the following commands from the repository root.

### Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### Prepare the dataset

Extract the supplied dataset archive into:

`data/phase2_datasets/`

### Run an individual campaign case

```powershell
python main.py --cases 1-00 --compare --out results\sample_outputs\case_1-00.json
```

### Sample a Tier-L case

```powershell
python main.py --tier L --n 1 --seed 53 --compare --out results\sample_outputs\tier_L_test.json
```

### Run the Tier-X example

```powershell
python main.py --cases 2-46 --compare --out results\sample_outputs\tier_X_test.json
```

### Run benchmark scripts

```powershell
python -c "from experiments.member1_experiments import main; main('data/phase2_datasets', 'results', quick=True)"

python experiments\bench_cde.py
python experiments\analyze_cde.py

python experiments\member3_experiments.py
python experiments\analyze_ghi.py
```

### Run tests

```powershell
$env:PYTHONPATH = "$PWD\tests\reference"
python -m pytest -q
```

The integrated runner uses seed 53 by default. Specify the same case IDs, tier, and seed to reproduce the same selection of cases.

Benchmark timings may vary across machines and software environments even when the input cases are identical.

## 12. References

1. Group 53, *LIFELINE Algorithm-Selection Proposal*, Iteration 1, supplied project assignment.
2. Group 53, *LIFELINE Phase 2 Dataset*, `master_release_v1`, supplied project dataset and accompanying documentation.
3. Group 53, *LIFELINE Phase 2 Source Code, Tests, and Benchmark Results*, repository artifacts.

The algorithm implementations and complexity descriptions should also be cross-checked against the course's prescribed textbook or lecture references before submission. No external source should be listed as consulted unless it was actually used.