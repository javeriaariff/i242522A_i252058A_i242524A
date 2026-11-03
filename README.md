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

`network_cargo.py` and `strings_sched.py` are **placeholders** that produce structurally valid data so the pipeline runs. They do not yet satisfy the signature rules or traps, and `checks_m1.py` / `checks_m2.py` are empty. Until Members 1 and 2 finish, 6 of the broken test copies (V3 duplicate crate id, V4 disconnected network, V5 wrong pattern count) are not rejected and the report says `OVERALL: FAIL`. That is intended: those lines are the to-do list.

## Rules to remember

* Never edit `cases.xlsx` by hand; regenerate it.
* Commit from your own account, small and often, with descriptive messages.
* Re-run `make_broken.py` on the final workbook so the valid test cases come from the final data.
* Document every library you use; no library may perform a core algorithm.
