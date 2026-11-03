"""MEMBER 1 validator checks (stub).  Add your checks here.

Each check takes a `case` (see validate.Case) and returns a list of strings
starting with the rule code, e.g. "V3: duplicate crate_id".  Use case.rows("roads"),
case.row (the cases-sheet row), case.tier, case.k, case.scenario.

To do (Section 4 of the project statement):
  V3  crate_id / loc_id / road_no consecutive; road ends exist; u < v; no repeated pair;
      wave roads exist
  V4  network connected before closures; waves disjoint; each wave 1..max(1, E//4) roads
  V7  signature rules of case studies 1, 2, 4, 5, 6 (graph and crate parts)
  V8  traps 46 (dock-order), 47 (best-looking crate), 48 (shortest-looks-cheapest)

Tests that already exist for you in validator/tests (they are NOT rejected until
you write the checks):  V3 duplicate_crate_id,  V4 disconnected_network.

Example:

def v3_crate_ids(case):
    ids = sorted(c["crate_id"] for c in case.rows("crates"))
    return [] if ids == list(range(1, len(ids) + 1)) else ["V3: crate_id is not 1..n"]
"""

PER_CASE = []      # e.g. [v3_crate_ids, v4_connected, v7_signature, v8_traps]
GLOBAL = []
