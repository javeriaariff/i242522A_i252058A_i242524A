# LIFELINE: Algorithmic Relief-Command Engine (DAA project)

NUCES Islamabad, BS Data Science & AI. Iteration 1: data generation and algorithm selection.

## Quick start

```
pip install -r requirements.txt
sh run_all.sh <GROUP_NUMBER>          # generate, build broken tests, validate, write validation_report.txt
```

Or step by step:

```
python generator/main.py --seed <GROUP_NUMBER> --out cases.xlsx
python validator/validate.py cases.xlsx                      # PASS or broken rules for each case
python validator/tests/make_broken.py cases.xlsx             # rebuild valid_*/broken_* test copies
python validator/validate.py cases.xlsx --tests validator/tests --report validation_report.txt
```

## Layout

```
generator/     writes cases.xlsx (README.md has the reproduction command)
validator/     validate.py (framework + V1), checks_core.py (V1/V2), checks_m1.py, checks_m2.py,
               checks_m3.py (V3/V5/V6/V7 for M3), tests/ (valid and broken copies)
docs/          MODULE_INTERFACE.md, member3_drafts.md
cases.xlsx, validation_report.txt, members.txt, repository.txt, approach note, proposal.pdf
```

## Who owns what

| Member | Generator | Validator | Proposal modules |
|---|---|---|---|
| 1 | `network_cargo.py` (crates, locations, roads, waves) | `checks_m1.py` (V3, V4, graph/crate V7, traps 46-48) | A, B, F |
| 2 | `strings_sched.py` (radio_*, windows, incidents) | `checks_m2.py` (V5 patterns, window/incident V7, trap 49) | C, D, E |
| 3 | `hard_problems.py`, `common.py`, `main.py`, `excel_writer.py` | `validate.py`, `checks_core.py`, `checks_m3.py`, `tests/` | G, H, I |

## Status of the modules

All three members' generator and validator contributions have been integrated.

- `network_cargo.py`: crates, locations, roads and waves.
- `strings_sched.py`: radio logs, patterns, reports, windows and incidents.
- `hard_problems.py`: sites, tours, pipeline dimensions, drum prices, sensors, safety rules and rations.
- `checks_m1.py`, `checks_m2.py`, and `checks_m3.py`: member-specific validation checks.
- `checks_core.py` and `validate.py`: shared validation framework and core checks.

The final generated workbook contains 50 cases. The validation report confirms:
- 50/50 generated cases pass.
- 37/37 broken test workbooks are rejected.
- Both valid test workbooks pass.
- Overall validation status: PASS.

The generator is deterministic for a given group seed. Never edit `cases.xlsx` manually; regenerate it using the documented command.

## Rules to remember

* Never edit `cases.xlsx` by hand; regenerate it.
* Commit from your own account, small and often, with descriptive messages.
* Re-run `make_broken.py` on the final workbook so the valid test cases come from the final data.
* Document every library you use; no library may perform a core algorithm.
