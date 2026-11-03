"""MEMBER 2 validator checks (stub).  Add your checks here.

Each check takes a `case` and returns a list of strings starting with the rule
code, e.g. "V5: pattern 2 count is 4, recomputed 3".

To do (Section 4 of the project statement):
  V3  window_id / alarm_id consecutive; log parts numbered 1, 2, ... in order
  V5  every radio_patterns count recomputed (overlaps included); at least two
      patterns occur and at least one does not; log parts <= 10,000 symbols
      (edit_bound is already checked in checks_m3.py)
  V7  signature rules: window overlap (study 3), >= 30 of 38 symbols (study 3),
      dominant symbol >= 25% (study 6), mean alarm priority >= 6.0 (study 2),
      alarms per tick >= 1.5 on M/L (study 4), alarm rate 1.2-1.8 and >= 6
      distinct priorities incl. 1 on tiers M and L, two touching window pairs
  V8  trap 49 (near-miss)

Tests that already exist for you in validator/tests (NOT rejected until you
write the check):  V5 pattern_count_wrong.
"""

PER_CASE = []
GLOBAL = []
