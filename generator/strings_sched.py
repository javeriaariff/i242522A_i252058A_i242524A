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

