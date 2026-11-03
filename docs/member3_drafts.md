# Member 3 drafts (edit, shorten, and make them yours: you must defend every line in the viva)

The proposal must be exactly two pages, so each cell below is written to be trimmed. Complexities: n = stages / items, L = drum length, m = rules, T = ration target, s = sites, N, M = sensor nodes and edges, k = cover size.

## Proposal page 1: rows for modules G, H, I

| Module | Problem | Candidates | Selection | Justification |
|---|---|---|---|---|
| **G. Chains and cuts** | Matrix chain: dims d_0..d_n (n up to 300), bracketing with fewest scalar multiplications. Drum: length L (up to 2000), prices p_1..p_L (<= 500), maximum total price. | Chain: exhaustive bracketings O(4^n / n^1.5); memoised DP O(n^3) time, O(n^2) space; Hu-Shing O(n log n). Drum: recursion O(2^L); DP O(L^2); greedy by price per length O(L log L). | Primary: bottom-up DP for both (split table gives the bracketing, cut table gives the pieces). Baselines: exhaustive recursion (tier S, checks the claims) and greedy price-per-length. | Both have optimal substructure with overlapping subproblems; n^3 = 2.7e7 and L^2 = 4e6 fit comfortably. Prices are generated so they are NOT proportional to length (validated), so greedy by unit price fails whenever the best-unit piece does not divide L. Fails if n reached 1e4 (n^3 too slow, Hu-Shing needed) or L were enormous (L^2 table). |
| **H. Hard planning** | (a) 3-SAT: n switches, m rules, m/n in 2..6, assignment or none. (b) Subset sum: <= 100 values <= 1000, target T. (c) TSP: s <= 500 sites, Manhattan, shortest closed tour. (d) Vertex cover: N <= 400 nodes, M edges, cover of size <= k or none. | (a) brute force O(2^n m); DPLL with unit propagation (worst case 2^n); WalkSAT (incomplete). (b) brute force O(2^n); meet in the middle O(n 2^(n/2)); DP O(nT). (c) permutations O(s!); Held-Karp O(s^2 2^s); nearest neighbour + 2-opt O(s^2) per pass. (d) all subsets O(C(N,k) M); bounded search tree with kernel O(2^k M); maximal-matching 2-approximation O(M). | (a) DPLL, baseline brute force. (b) DP, baseline meet in the middle. (c) Held-Karp for s <= 16, NN + 2-opt for tiers L and X; baselines brute force (tier S) and plain NN. (d) bounded search tree with Buss kernel, baseline brute-force subsets. | (a) Rules per switch span 2.0 to 6.0 around the satisfiability threshold (about 4.26), so cases at 3.5 to 4.8 are hardest for DPLL; planted instances are always satisfiable, but the code must also report "none". (b) T <= 1000 n, so pseudo-polynomial DP is cheap; fails for 64-bit values. (c) Exact search is feasible only to about 16-20 sites; tier L needs a heuristic, judged against the planted tour. (d) The tree is exponential in k, so it fails for large k when no vertex has degree above k (kernel cannot shrink the graph). |
| **I. Nearest sites and checksums** | Closest pair among s <= 500 distinct integer sites (squared Euclidean). Product of two decimal numbers built from the crate serials (up to 8 digits per crate, so up to 12,000 digits on tier L and 24,000 on case 46). | Pair: brute force O(s^2); divide and conquer O(s log s); grid/sweep O(s) expected. Product: schoolbook O(n^2); Karatsuba O(n^1.585); FFT O(n log n). | Primary: divide and conquer and Karatsuba. Baselines: brute force and schoolbook. | Sites are distinct points on a 1000 x 1000 grid, so no duplicate distances to special-case; for s = 500 brute force is only 125,000 pairs, so the scaling experiment must show where D&C starts to win. At 24,000 digits schoolbook needs about 5.8e8 digit operations, which Karatsuba cuts sharply above a threshold of roughly 50-100 digits. Fails: the D&C strip degrades toward O(s^2) when many points share an x value; Karatsuba loses to schoolbook on short numbers (tier S). |

## Proposal page 2: your row of the work-division table

| Member | Contribution |
|---|---|
| Name, roll number, section (Member 3) | Repository and skeleton; seed, tier and scenario logic (`common.py`); runner and Excel writer; generator sheets `cases, sites, tour, pipeline_dims, drum_prices, sensor_edges, sensor_cover, safety_rules, safety_planted, rations, claims`; tier-S exhaustive solvers; validator framework with V1, V2, V6, claims check, variety rules 1 to 4; `validator/tests` and `validation_report.txt`; approach note parts 2 and 4 for these sheets; packaging. Proposes modules G, H, I for Iteration 2. |

## Approach note: your parts

**Part 2: planted objects and claims (correct by construction)**

* **Tour.** Sites are distinct random points; the tour is nearest neighbour from site 0 improved by 2-opt, which never lengthens a tour. `tour_length` is computed from the rows. On tiers L and X the generator retries until the tour is no longer than nearest neighbour (checked with both tie-breaking directions), and V6 recomputes it.
* **Sensor cover.** The cover C (size k, 2 <= k <= N/2) is chosen first; every edge is then built with at least one endpoint in C, so C touches every edge. A path through C plus one edge from each other node to C gives exactly N - 1 edges before random extras.
* **Safety rules.** A random assignment is planted first. Each rule gets three random switches with random signs; if all three literals are false under the planted assignment, one sign is flipped. The ratio m/n is drawn per case; cases 20 to 45 rotate through three buckets (9 below 3.5, 9 from 3.5 to 4.8, 8 above 4.8) with a margin larger than the rounding error.
* **Rations.** A random subset is planted first and `rations_target` is its sum.
* **Capacity and targets.** Picked after crates and roads exist. On tier S the generator looks for a capacity where value-per-kg greedy is not optimal and for targets whose fewest-roads route costs more than a cheapest one, which secures variety rules 1 and 2. For case 47 it picks the capacity where greedy does worst; for case 48 it picks targets with ratio at least 1.5.
* **edit_bound.** True distance by DP, plus 0 to 2.
* **Claims (tier S).** Exhaustive subset enumeration (cargo), depth-first enumeration of compatible window sets, recursion over all cuts (drum), all permutations (tour), all subsets (cover). The validator recomputes them with different algorithms (DP, weighted interval scheduling, Held-Karp, combinations), so one bug cannot pass both sides.

**Part 4: what will be hard (your modules)**

* **G.** The drum DP is easy to get wrong when prices are not monotone in unit price; the matrix chain's n^3 cost shows on the 300-stage cases.
* **H.** Safety rules near 4.2 per switch on the 50-switch cases (hard for DPLL); tour with 200 to 500 sites (exact search impossible, only heuristics); vertex cover with k up to N/2.
* **I.** Karatsuba overhead on short numbers; D&C closest pair with many equal x values.
