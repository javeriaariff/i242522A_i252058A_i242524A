# LIFELINE generator

Writes `cases.xlsx` (50 cases, 20 sheets) from the group seed.

## The one command

```
python generator/main.py --seed <GROUP_NUMBER> --out cases.xlsx
```

Requires Python 3.9+ and `openpyxl` (`pip install -r requirements.txt`).
Same seed, same file: all randomness comes from `common.rng_for(seed, case_no, module)`.
No external data is used.

## Files

| File | Owner | Purpose |
|---|---|---|
| `main.py` | M3 | Runner: sizes, calls the three modules, builds `cases` and `claims`, writes the workbook |
| `common.py` | M3 | Sheet names and headers, tier ranges, seeds, `case_id`, `make_cfg` (all sizes) |
| `excel_writer.py` | M3 | 20 sheets in order, exact headers, sorted rows, integers and ASCII text only |
| `hard_problems.py` | M3 | `sites, tour, pipeline_dims, drum_prices, sensor_*, safety_*, rations`, then `cases` and `claims` |
| `solvers.py` | M3 | Exhaustive solvers for tier-S claims; greedy/DP/route helpers for capacity and targets |
| `network_cargo.py` | M1 | `crates, locations, roads, waves` |
| `strings_sched.py` | M2 | `radio_log, radio_patterns, radio_reports, windows, incidents` |

See `docs/MODULE_INTERFACE.md` for the contract between the modules.

## Libraries used

* `openpyxl`: only to write the workbook (and, in the validator, to read it).
* Python standard library: `random`, `heapq`, `itertools`, `bisect`, `fractions`, `collections`.

No library performs any of the algorithms being studied; all solvers are written by the group.
