import bisect
import math

from common import ALPHABET, count_overlapping, rng_for

PATTERN_LENGTHS = [2, 4, 8, 12, 20, 40]
PART_SIZE = 10000

def _random_log(rng, n):
    return "".join(rng.choice(ALPHABET) for _ in range(n))


def _noisy_log(rng, n):
    """ uniform noise; force at least 30 distinct symbols"""
    log = list(_random_log(rng, n))
    missing = [c for c in ALPHABET if c not in set(log)]
    while len(set(log)) < 30 and missing:
        log[rng.randrange(n)] = missing.pop()
    return "".join(log)


def _beacon_log(rng, n):
    """Study 6: repeating beacon phrases, one dominant symbol >= 28% of the log."""
    dom = rng.choice(ALPHABET)
    others = [c for c in ALPHABET if c != dom]
    beacons = [dom * rng.randint(1, 3) + "".join(rng.choice(others) for _ in range(rng.randint(2, 6)))
               for _ in range(rng.randint(3, 4))]
    out, total = [], 0
    while total < n:
        r = rng.random()
        if r < 0.45:
            piece = rng.choice(beacons)
        elif r < 0.80:
            piece = dom * rng.randint(1, 6)
        else:
            piece = rng.choice(ALPHABET)
        out.append(piece)
        total += len(piece)
    log = list("".join(out)[:n])
    need = math.ceil(0.28 * n) - log.count(dom)
    if need > 0:
        free = [i for i, c in enumerate(log) if c != dom]
        for i in rng.sample(free, need):
            log[i] = dom
    return "".join(log)


def _trap49_log(rng, n):
    """Near-miss trap: x x x x ... with a rare y.  Returns (log, x, y, z).
    Patterns x^(L-1)+y occur, and x^(L-1)+z (z never appears) does not, so every
    pattern shares a (length-1) prefix with the log at almost every start position."""
    x, y, z = rng.sample(ALPHABET, 3)
    log = [x] * n
    pos = rng.randint(100, 300)
    while pos < n:
        log[pos] = y
        pos += rng.randint(350, 500)
    return "".join(log), x, y, z

def _make_patterns(rng, log, trap=None):
    if trap:                                   # trap 49 patterns
        x, y, z = trap
        pats = [x * (L - 1) + y for L in PATTERN_LENGTHS]
        pats[5] = x * 39 + z                   # never occurs
        return pats
    pats = []
    for i, L in enumerate(PATTERN_LENGTHS):
        if i <= 2 or (i in (3, 4) and rng.random() < 0.5):
            s = rng.randrange(len(log) - L + 1)     # cut from the log: it occurs
            pats.append(log[s:s + L])
        else:
            for _ in range(1000):                   # random, must NOT occur for i == 5
                p = _random_log(rng, L)
                if i < 5 or count_overlapping(log, p) == 0:
                    break
            pats.append(p)
    return pats


# ------------------------------------------------------------------- reports
def _make_reports(rng, la, lb):
    a = _random_log(rng, la)
    b = list(a)
    for _ in range(rng.randint(max(1, la // 10), max(2, la // 3))):
        op = rng.choice("sid")
        if op == "s" and b:
            b[rng.randrange(len(b))] = rng.choice(ALPHABET)
        elif op == "i":
            b.insert(rng.randint(0, len(b)), rng.choice(ALPHABET))
        elif b:
            del b[rng.randrange(len(b))]
    while len(b) > lb:
        del b[rng.randrange(len(b))]
    while len(b) < lb:
        b.insert(rng.randint(0, len(b)), rng.choice(ALPHABET))
    return a, "".join(b)


# ------------------------------------------------------------------- windows
def mean_overlap(spans):
    """Average number of OTHER windows each window overlaps (touching is not overlap)."""
    starts = sorted(s for s, _ in spans)
    finishes = sorted(f for _, f in spans)
    total = 0
    for s, f in spans:
        total += bisect.bisect_left(starts, f) - bisect.bisect_right(finishes, s) - 1
    return total / len(spans)


def _make_spans(rng, n, scenario, horizon):
    spans = []
    for _ in range(n):
        if scenario == 3:
            d = rng.randint(10, 120)                       # short windows
        else:
            d = rng.randint(5, 120) if rng.random() < 0.7 else rng.randint(5, 480)
        d = min(d, horizon)
        s = rng.randint(0, horizon - d)
        spans.append([s, s + d])
    if n >= 8:                                             # two touching pairs
        for slot in (0, 2):
            d1, d2 = rng.randint(5, 60), rng.randint(5, 60)
            s = rng.randint(0, horizon - d1 - d2)
            spans[slot], spans[slot + 1] = [s, s + d1], [s + d1, s + d1 + d2]
    return spans


def _make_windows(rng, n, scenario):
    horizon = 1440
    spans = _make_spans(rng, n, scenario, horizon)
    while scenario == 3 and mean_overlap(spans) < 2.5 and horizon > 150:
        horizon = max(150, int(horizon * 0.8))             # cluster windows in time
        spans = _make_spans(rng, n, scenario, horizon)
    return [dict(window_id=i + 1, start=s, finish=f, value=rng.randint(1, 100))
            for i, (s, f) in enumerate(spans)]


# ----------------------------------------------------------------- incidents
def _make_incidents(rng, n, tier, scenario):
    lo, hi = (1.55, 1.75) if scenario == 4 else (1.25, 1.75)
    t_min, t_max = math.ceil(n / hi), math.floor(n / lo)
    T = rng.randint(t_min, t_max) if t_min <= t_max else max(1, round(n / 1.6))

    # ticks start at 0, end at T-1, never decrease; study 2 comes in bursts
    if scenario == 2:
        centres = [rng.randrange(T) for _ in range(max(2, T // 40))]
        rest = []
        for _ in range(n - 2):
            if rng.random() < 0.6:
                t = int(rng.gauss(rng.choice(centres), 3))
                rest.append(min(T - 1, max(0, t)))
            else:
                rest.append(rng.randrange(T))
    else:
        rest = [rng.randrange(T) for _ in range(n - 2)]
    ticks = sorted([0, T - 1] + rest)

    weights = [1, 1, 1, 2, 3, 6, 8, 10, 10, 10] if scenario == 2 else [1] * 10
    prio = rng.choices(range(1, 11), weights, k=n)
    forced = set()
    if tier != "S":                                        # >= 6 distinct priorities incl. 1
        forced = set(rng.sample(range(n), 6))
        for v, i in zip(range(1, 7), sorted(forced)):
            prio[i] = v
    if scenario == 2:                                      # mean priority >= 6.0 (aim 6.3)
        low = [i for i in range(n) if prio[i] < 6 and i not in forced]
        rng.shuffle(low)
        while sum(prio) / n < 6.3 and low:
            prio[low.pop()] = rng.randint(6, 10)
    return [dict(alarm_id=i + 1, tick=ticks[i], priority=prio[i]) for i in range(n)]


def generate(seed, k, tier, scenario, cfg):
    rng = rng_for(seed, k, "m2")
    n_log = cfg["log_len"]
    trap = None

    if k == 49:
        log, x, y, z = _trap49_log(rng, n_log)
        trap = (x, y, z)
    elif scenario == 3:
        log = _noisy_log(rng, n_log)
    elif scenario == 6:
        log = _beacon_log(rng, n_log)
    else:
        log = _random_log(rng, n_log)

    out = {}
    out["radio_log"] = [dict(part=i // PART_SIZE + 1, text=log[i:i + PART_SIZE])
                        for i in range(0, len(log), PART_SIZE)]
    pats = _make_patterns(rng, log, trap)
    out["radio_patterns"] = [dict(pattern_no=i, pattern=p, count=count_overlapping(log, p))
                             for i, p in enumerate(pats)]
    a, b = _make_reports(rng, cfg["rep_len_a"], cfg["rep_len_b"])
    out["radio_reports"] = [dict(report_a=a, report_b=b)]
    out["windows"] = _make_windows(rng, cfg["n_windows"], scenario)
    out["incidents"] = _make_incidents(rng, cfg["n_alarms"], tier, scenario)
    return out
