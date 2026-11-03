"""MEMBER 2 MODULE: radio_log, radio_patterns, radio_reports, windows, incidents.

*** PLACEHOLDER ***  Structurally valid data only (right sheets, ranges,
correct pattern counts, touching windows, alarm rates).  It does NOT satisfy
the signature rules (window overlap, 30 of 38 symbols, dominant symbol, mean
priority) or trap case 49.  Member 2 replaces generate() but keeps the contract:

    generate(seed, case_no, tier, scenario, cfg) -> {sheet: [row dict, ...]}

Rows are dicts keyed by column name WITHOUT case_id.  Sizes from cfg:
log_len, rep_len_a, rep_len_b, n_windows, n_alarms.
Use common.rng_for(seed, k, "m2").
"""
from common import ALPHABET, count_overlapping, rng_for

PATTERN_LENGTHS = [2, 4, 8, 12, 20, 40]


def generate(seed, k, tier, scenario, cfg):
    rng = rng_for(seed, k, "m2")
    out = {}

    # ---- radio log, split into parts of at most 10,000 symbols
    log = "".join(rng.choice(ALPHABET) for _ in range(cfg["log_len"]))
    out["radio_log"] = [dict(part=i // 10000 + 1, text=log[i:i + 10000])
                        for i in range(0, len(log), 10000)]

    # ---- six patterns: the first two are cut from the log (they occur),
    #      the last one is re-drawn until it does not occur
    pats = []
    for i, L in enumerate(PATTERN_LENGTHS):
        if i < 2:
            s = rng.randrange(len(log) - L)
            pats.append(log[s:s + L])
        else:
            while True:
                p = "".join(rng.choice(ALPHABET) for _ in range(L))
                if i < 5 or count_overlapping(log, p) == 0:
                    break
            pats.append(p)
    out["radio_patterns"] = [dict(pattern_no=i, pattern=p, count=count_overlapping(log, p))
                             for i, p in enumerate(pats)]

    # ---- reports: b is a noisy copy of a, resized to its own length
    a = "".join(rng.choice(ALPHABET) for _ in range(cfg["rep_len_a"]))
    b = "".join(c if rng.random() > 0.2 else rng.choice(ALPHABET) for c in a)
    b = (b + "".join(rng.choice(ALPHABET) for _ in range(cfg["rep_len_b"])))[:cfg["rep_len_b"]]
    out["radio_reports"] = [dict(report_a=a, report_b=b)]

    # ---- windows (two touching pairs when there are 8 or more)
    n = cfg["n_windows"]
    spans = []
    for _ in range(n):
        d = rng.randint(5, 480)
        s = rng.randint(0, 1440 - d)
        spans.append([s, s + d])
    if n >= 8:
        for slot in (0, 2):
            d1, d2 = rng.randint(5, 240), rng.randint(5, 240)
            s = rng.randint(0, 1440 - d1 - d2)
            spans[slot], spans[slot + 1] = [s, s + d1], [s + d1, s + d1 + d2]
    out["windows"] = [dict(window_id=i + 1, start=s, finish=f, value=rng.randint(1, 100))
                      for i, (s, f) in enumerate(spans)]

    # ---- incidents: about 1.5 alarms per tick, priorities 1..10
    n = cfg["n_alarms"]
    T = max(2, round(n / rng.uniform(1.3, 1.7)))
    ticks = sorted([0, T - 1] + [rng.randrange(T) for _ in range(n - 2)])
    prio = [rng.randint(1, 10) for _ in range(n)]
    prio[:6] = [1, 2, 3, 4, 5, 6]
    out["incidents"] = [dict(alarm_id=i + 1, tick=ticks[i], priority=prio[i]) for i in range(n)]
    return out
