
"""MEMBER 2 validator checks: radio, windows and incidents.

  V3  window_id / alarm_id consecutive from 1; ticks start at 0 and never
      decrease; log parts numbered 1, 2, ... in order; exactly six patterns
      numbered 0..5. Rows are checked IN SHEET ORDER (never sorted first), so
      wrongly ordered rows are detected.
  V5  radio: pattern lengths are 2, 4, 8, 12, 20, 40; log, patterns and reports
      use only the 38-symbol alphabet; every pattern count recomputed (overlaps
      included); at least two patterns occur and at least one does not; log
      parts <= 10,000 symbols (edit_bound is checked in checks_m3.py)
  V7  signature rules: two touching window pairs; study 3 window overlap and
      >= 30 symbols; study 6 dominant symbol >= 25%; study 2 mean priority >= 6;
      tiers M/L: alarm rate 1.2-1.8, study 4 rate >= 1.5, >= 6 priorities incl. 1
  V8  trap 49 (near-miss)

Everything is recomputed from the sheets with code that is independent of the
generator (own counter, own sweep-line overlap, own period test).
"""

ALPHABET = set("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-")  # exactly 38 symbols
PATTERN_LENGTHS = [2, 4, 8, 12, 20, 40]


# ------------------------------------------------------------ own helpers
def _is_text(x):
    """A usable text value: a non-empty string."""
    return isinstance(x, str) and x != ""


def _is_int(x):
    """True only for actual integers, not floats or booleans."""
    return type(x) is int


def _log(case):
    """Reconstruct the log: text cells joined in order of part (sorting is
    correct here; the ORDER of the sheet rows is judged separately in V3)."""
    rows = [
        r for r in case.rows("radio_log")
        if isinstance(r["text"], str)
    ]

    rows.sort(
        key=lambda r: r["part"] if _is_int(r["part"]) else 0
    )

    return "".join(r["text"] for r in rows)


def _outside_alphabet(text):
    """Sorted list of the characters of text that are not in the alphabet."""
    return sorted(set(text) - ALPHABET)


def _count(text, pat):
    """Brute-force count of start positions, overlaps included."""
    n, m, c = len(text), len(pat), 0

    for i in range(n - m + 1):
        if text.startswith(pat, i):
            c += 1

    return c


def _count_prefix_starts(text, prefix, full_len):
    """Prefix matches at the start positions where the FULL pattern (length
    full_len) fits: i = 0 .. len(text) - full_len."""
    c = 0

    for i in range(len(text) - full_len + 1):
        if text.startswith(prefix, i):
            c += 1

    return c


def _touching_pairs(windows):
    by_start = {}

    for w in windows:
        by_start.setdefault(w["start"], 0)
        by_start[w["start"]] += 1

    return sum(by_start.get(w["finish"], 0) for w in windows)


def _mean_overlap(windows):
    """Sweep line. Ends are processed before starts at the same minute, so
    touching windows do not count as overlapping. Returns 2*pairs / n."""
    if not windows:
        return 0.0

    events = []

    for w in windows:
        events.append((w["start"], 1))
        events.append((w["finish"], 0))

    events.sort()

    active = pairs = 0

    for _, is_start in events:
        if is_start:
            pairs += active
            active += 1
        else:
            active -= 1

    return 2 * pairs / len(windows)


def _repetition(log):
    """Best coverage of the log by repeating ONE block of length 1..8.
    For a period b, each residue class i mod b is covered by its most
    frequent symbol; coverage = sum of those frequencies / n."""

    if not log:
        return 0.0

    best = 0.0

    for b in range(1, 9):
        total = 0

        for r in range(b):
            cls = log[r::b]
            total += max(cls.count(ch) for ch in set(cls)) if cls else 0

        best = max(best, total / len(log))

    return best


# ---------------------------------------------------------------------- V3
def v3_identifiers(case):
    """Order is checked on the rows exactly as they stand in the sheet."""
    errs = []

    # Radio log parts must be actual integers and consecutive in sheet order.
    parts = case.rows("radio_log")
    part_numbers = [p["part"] for p in parts]

    if (
        any(not _is_int(p) for p in part_numbers)
        or part_numbers != list(range(1, len(parts) + 1))
    ):
        errs.append(
            "V3: radio_log parts are not numbered 1, 2, 3, ... "
            "in order"
        )

    # Exactly six patterns numbered 0..5 in sheet order.
    pats = case.rows("radio_patterns")
    pattern_numbers = [p["pattern_no"] for p in pats]

    if (
        any(not _is_int(p) for p in pattern_numbers)
        or pattern_numbers != [0, 1, 2, 3, 4, 5]
    ):
        errs.append(
            f"V3: radio_patterns must hold exactly six patterns numbered "
            f"0..5 in order, found {len(pats)} numbered {pattern_numbers}"
        )

    # One report row per case.
    reports = case.rows("radio_reports")

    if len(reports) != 1:
        errs.append(
            f"V3: {len(reports)} radio_reports rows, expected 1"
        )

    # Window IDs must be actual integers and consecutive in sheet order.
    wins = case.rows("windows")
    window_ids = [w["window_id"] for w in wins]

    if (
        any(not _is_int(w) for w in window_ids)
        or window_ids != list(range(1, len(wins) + 1))
    ):
        errs.append(
            "V3: window_id is not 1, 2, 3, ... consecutive and in order"
        )

    # Alarm IDs must be actual integers and consecutive in sheet order.
    inc = case.rows("incidents")
    alarm_ids = [a["alarm_id"] for a in inc]

    if (
        any(not _is_int(a) for a in alarm_ids)
        or alarm_ids != list(range(1, len(inc) + 1))
    ):
        errs.append(
            "V3: alarm_id is not 1, 2, 3, ... consecutive and in order"
        )

    # Ticks must be integers, start at zero and never decrease.
    if inc:
        ticks = [a["tick"] for a in inc]

        if any(not _is_int(t) for t in ticks):
            errs.append("V3: incident ticks must be integers")

        if _is_int(ticks[0]) and ticks[0] != 0:
            errs.append(
                f"V3: first alarm tick is {ticks[0]}, must be 0"
            )

        for i in range(1, len(ticks)):
            if (
                _is_int(ticks[i - 1])
                and _is_int(ticks[i])
                and ticks[i] < ticks[i - 1]
            ):
                errs.append(
                    f"V3: tick decreases at alarm {inc[i]['alarm_id']} "
                    f"({ticks[i - 1]} -> {ticks[i]})"
                )
                break

    return errs


# ---------------------------------------------------------------------- V5
def v5_radio(case):
    errs = []

    # ---- log parts: text, size, alphabet
    for p in case.rows("radio_log"):

        if not isinstance(p["text"], str):
            errs.append(
                f"V5: log part {p['part']} is not text"
            )
            continue

        if len(p["text"]) > 10000:
            errs.append(
                f"V5: log part {p['part']} has {len(p['text'])} "
                f"symbols (max 10,000)"
            )

        bad = _outside_alphabet(p["text"])

        if bad:
            errs.append(
                f"V5: log part {p['part']} has symbols outside the "
                f"38-symbol alphabet: {bad[:5]}"
            )

    log = _log(case)

    # ---- reports: alphabet
    for r in case.rows("radio_reports"):

        for key in ("report_a", "report_b"):

            if not _is_text(r[key]):
                errs.append(
                    f"V5: {key} is empty or not text"
                )

            elif _outside_alphabet(r[key]):
                errs.append(
                    f"V5: {key} has symbols outside the alphabet: "
                    f"{_outside_alphabet(r[key])[:5]}"
                )

    # ---- patterns
    pats = case.rows("radio_patterns")

    if not pats:
        return errs + ["V5: radio_patterns is empty"]

    counts = []

    for i, p in enumerate(pats):
        no, pat = p["pattern_no"], p["pattern"]

        if not _is_text(pat):
            errs.append(
                f"V5: pattern {no} is empty or not text (got {pat!r})"
            )
            counts.append(0)
            continue

        # Expected length is determined by SHEET ROW POSITION,
        # not by pattern_no. This also handles invalid pattern_no values.
        if i < len(PATTERN_LENGTHS):
            want = PATTERN_LENGTHS[i]

            if len(pat) != want:
                errs.append(
                    f"V5: pattern row {i + 1} (pattern_no {no}) has "
                    f"length {len(pat)}, must be {want}"
                )

        else:
            errs.append(
                f"V5: extra pattern row {i + 1}, only six patterns allowed"
            )

        bad = _outside_alphabet(pat)

        if bad:
            errs.append(
                f"V5: pattern {no} has symbols outside the alphabet: "
                f"{bad[:5]}"
            )

        real = _count(log, pat)
        counts.append(real)

        if real != p["count"]:
            errs.append(
                f"V5: pattern {no} count is {p['count']}, recomputed {real}"
            )

    # At least two patterns must occur.
    if counts and sum(1 for c in counts if c > 0) < 2:
        errs.append(
            "V5: fewer than two patterns occur in the log"
        )

    # At least one pattern must not occur.
    if counts and all(c > 0 for c in counts):
        errs.append(
            "V5: every pattern occurs, at least one must not"
        )

    return errs


# ---------------------------------------------------------------------- V7
def v7_windows(case):
    errs, k, wins = [], case.k, case.rows("windows")

    if not wins:
        return ["V7: no windows"]

    # Touching pairs are required only when there are 8 or more windows.
    if len(wins) >= 8:
        # Avoid calculating with invalid window times.
        valid_times = all(
            _is_int(w["start"])
            and _is_int(w["finish"])
            and w["start"] < w["finish"]
            for w in wins
        )

        if valid_times:
            touching = _touching_pairs(wins)

            if touching < 2:
                errs.append(
                    f"V7: only {touching} touching window pairs, "
                    f"need at least 2"
                )

    # Study 3: average pairwise overlap must be at least 2.
    if case.scenario == 3 and k <= 45:
        valid_times = all(
            _is_int(w["start"])
            and _is_int(w["finish"])
            and w["start"] < w["finish"]
            for w in wins
        )

        if valid_times:
            mo = _mean_overlap(wins)

            if mo < 2:
                errs.append(
                    f"V7: study 3 mean window overlap is {mo:.2f}, need >= 2"
                )

    return errs


def v7_incidents(case):
    errs, k, inc = [], case.k, case.rows("incidents")

    if not inc:
        return ["V7: no alarms"]

    prios = [a["priority"] for a in inc]

    # Study 2: mean priority must be at least 6.
    if case.scenario == 2 and k <= 45:

        if all(_is_int(p) for p in prios):
            mean = sum(prios) / len(prios)

            if mean < 6.0:
                errs.append(
                    f"V7: study 2 mean alarm priority is {mean:.2f}, "
                    f"need >= 6.0"
                )

    # These rules apply to tiers M and L only.
    if case.tier in ("M", "L"):

        last_tick = inc[-1]["tick"]

        # Only calculate the rate when the last tick is valid.
        if _is_int(last_tick) and last_tick >= 0:
            rate = len(inc) / (last_tick + 1)

            if not 1.2 <= rate <= 1.8:
                errs.append(
                    f"V7: alarm rate {rate:.3f} per tick outside 1.2..1.8"
                )

            # Study 4: at least 1.5 alarms per tick.
            if case.scenario == 4 and rate < 1.5:
                errs.append(
                    f"V7: study 4 alarm rate {rate:.3f} per tick, need >= 1.5"
                )

        # At least six distinct priorities, including priority 1.
        valid_prios = [
            p for p in prios if _is_int(p)
        ]

        distinct = set(valid_prios)

        if len(distinct) < 6 or 1 not in distinct:
            errs.append(
                f"V7: {len(distinct)} distinct priorities "
                f"(1 present: {1 in distinct}), need >= 6 including 1"
            )

    return errs


def v7_log(case):
    errs, k = [], case.k
    log = _log(case)

    if not log or k > 45:
        return errs

    # Study 3: log must use at least 30 distinct symbols.
    if case.scenario == 3:
        used = len(set(log))

        if used < 30:
            errs.append(
                f"V7: study 3 log uses {used} of {len(ALPHABET)} "
                f"symbols, need >= 30"
            )

    # Study 6: one symbol must make up at least 25% of the log.
    if case.scenario == 6:
        top = max(
            log.count(ch) for ch in set(log)
        ) / len(log)

        if top < 0.25:
            errs.append(
                f"V7: study 6 dominant symbol is {top:.1%} "
                f"of the log, need >= 25%"
            )

    return errs


# ---------------------------------------------------------------------- V8
def v8_trap49(case):
    if case.k != 49:
        return []

    errs, log = [], _log(case)

    # Log length must be between 50,000 and 100,000.
    if not 50000 <= len(log) <= 100000:
        errs.append(
            f"V8: trap 49 log has {len(log)} symbols, "
            f"need 50,000..100,000"
        )
        return errs

    # At least 90% must be covered by repetition of one block
    # containing at most 8 symbols.
    rep = _repetition(log)

    if rep < 0.90:
        errs.append(
            f"V8: trap 49 best single-block repetition covers "
            f"{rep:.1%}, need >= 90%"
        )

    # At least four patterns must have their (length - 1) prefix
    # match at half or more of all valid full-pattern start positions.
    good = 0

    for p in case.rows("radio_patterns"):
        pat = p["pattern"]

        if not _is_text(pat) or len(pat) < 2:
            errs.append(
                f"V8: pattern {p['pattern_no']} is not text of at least "
                f"2 characters, cannot have a (length-1) prefix"
            )
            continue

        starts = len(log) - len(pat) + 1

        if (
            starts > 0
            and _count_prefix_starts(log, pat[:-1], len(pat)) / starts >= 0.5
        ):
            good += 1

    if good < 4:
        errs.append(
            f"V8: only {good} patterns have a (length-1) prefix "
            f"matching at >= half of all start positions, need >= 4"
        )

    return errs


PER_CASE = [
    v3_identifiers,
    v5_radio,
    v7_windows,
    v7_incidents,
    v7_log,
    v8_trap49
]

GLOBAL = []
