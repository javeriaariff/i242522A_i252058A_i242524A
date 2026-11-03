# Module interface (agree on this in the first two days)

## The contract

Every generator module exposes one function:

```python
def generate(seed, case_no, tier, scenario, cfg) -> dict
```

* Returns `{sheet_name: [row, ...]}`; each row is a **dict keyed by column name, without `case_id`** (the runner adds it).
* Use `common.rng_for(seed, case_no, "<your module tag>")` for ALL randomness (never the global `random`).
* Read sizes from `cfg` (made in `common.make_cfg`), so sizes live in one place:

| cfg key | used by | meaning |
|---|---|---|
| `n_crates`, `V`, `n_waves` | M1 | crates, locations, closure waves |
| `log_len`, `rep_len_a`, `rep_len_b`, `n_windows`, `n_alarms` | M2 | radio log symbols, report lengths, windows, alarms |
| `n_sites`, `n_stages`, `drum_len`, `sensor_nodes`, `safety_vars`, `n_rations` | M3 | the hard-planning sheets |
| `ranges` | all | the size ranges of this case (trap overrides included) |

* Tier X cases (46-49) use tier-L ranges; the traps override one range each (`common.TRAP_RANGES`). The trap *structure* (sorted lists, adversarial crates, long path graph, repeated log block) is built by the module that owns the sheet.
* `wave_no`, `rule_no` start at 1; `crate_id`, `window_id`, `alarm_id`, `part`, `length` start at 1; `road_no`, `loc_id`, `site_no`, `item`, `pattern_no`, `step`, `idx` start at 0 (as in the statement).

## Order of work and who needs what

```
cfg -> M1 (crates, locations, roads, waves)
    -> M2 (radio_*, windows, incidents)
    -> M3 (sites ... rations)
    -> M3 finish_case: cases + claims   (needs everything above)
```

Because `cases` and `claims` are built last, Member 3 chooses these and Members 1/2 must leave room for them:

| M3 decides | based on | what M1/M2 must guarantee |
|---|---|---|
| `capacity` (10%-70% of weight) | crates | Case 47: some capacity in range makes value-per-kg greedy reach <= 60% of the optimum. Tier S: greedy is non-optimal for some capacity (variety 1 needs 5 cases) |
| `target_0..2` (shelters/hospitals) | locations, roads | At least 3 S/H locations besides the HQ. Tier S and case 48: fewest-roads routes costlier than cheapest for some S/H (variety 2, trap 48) |
| `edit_bound` | radio_reports | Reports within the length range; M3 sets `edit_bound` = true distance + 0..2 |
| `claims` (tier S) | crates, windows | Nothing; M3 solves by exhaustive search |

## Validator checks

`validator/validate.py` loads `checks_*.py` automatically. Each file defines `PER_CASE = [f(case)]` and optionally `GLOBAL = [g(cases, full)]`; a check returns messages that start with the rule code (`"V4: ..."`). `case.rows("sheet")` gives that case's rows as dicts; `case.row` is its `cases` row.
