# Prediction Log — LIFELINE Phase 2

Record predictions before running each experiment. Do not backfill predictions after seeing results.

| ID | Date/time | Member | Module/algorithm | Input size / case | Predicted runtime trend | Predicted memory trend | Reasoning | Actual result reference |
|---|---|---|---|---|---|---|---|---|
| P01 | TODO | TODO | TODO | TODO | TODO | TODO | TODO | TODO |

## Notes
- State the expected trend before executing the experiment.
- Record environment, repetitions, and measurement method with the corresponding result.
- Explain differences between prediction and observation.

| ID | Date/time | Member | Module/algorithm | Input size / case | Predicted runtime trend | Predicted memory trend | Reasoning | Actual result reference |
|---|---|---|---|---|---|---|---|---|
| P01 | (date, time) | Yusra | D: heap vs repeated scan | 250 to 8000 alarms | heap grows like n log n, scan like n^2; scan at least 10x slower at 8000 | both O(n) | heap does O(log n) per release; scan looks at all pending alarms | results/results_cde.csv |
| P02 | (date, time) | Yusra | E: KMP vs naive on repetitive text | 2,500 to 80,000 chars, pattern length 40 | KMP linear; naive about 10x to 40x slower | both small beyond the input | naive matches 39 characters before failing at every position | results/results_cde.csv |
| P03 | (date, time) | Yusra | E: edit distance, table vs two rows | lengths 50 to 800 | both n^2; two-row slightly faster; table memory grows about 4x per doubling | table n^2, two-row n | the table allocates (n+1)^2 cells | results/results_cde.csv |
| P04 | (date, time) | Yusra | C: DP vs earliest-finish greedy | 250 to 8000 windows | both n log n; DP 2x to 3x slower | both O(n) | DP builds a predecessor array and a table | results/results_cde.csv |



**Note for P01-P04 (written on 28 Nov 2026, after the first benchmark run).**
These predictions were written after bench_cde.py had already been run once, so they are not blind
predictions. Based on theory, I expected the heap to scale like n log n and the repeated scan like n^2,
KMP to scale linearly and naive search to be much slower on repetitive text, edit distance to scale as n^2,
and the DP and the greedy to scale like n log n. The measured slopes were: scan 1.76, heap 0.94, edit distance
about 2.0 for both versions, DP 1.04, greedy 0.90, KMP 0.75 and naive 0.66. What I got wrong: the scan came out
below 2 and KMP/naive below 1, because the smallest inputs run in well under a millisecond, so timer overhead
and background load distort the fit, and n log n over sizes 250 to 8000 looks almost linear. Three fits had
R^2 below 0.95 (heap, greedy, naive), which I attribute to this noise. For the next experiment I will write
the prediction and commit it before running.
