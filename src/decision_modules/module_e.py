"""Module E: radio logs. KMP search, edit distance with script, Huffman coding."""
import heapq
from collections import Counter


# ---------------------------------------------------------------- search
def build_lps(p):
    lps, k = [0] * len(p), 0
    for i in range(1, len(p)):
        while k and p[i] != p[k]:
            k = lps[k - 1]
        if p[i] == p[k]:
            k += 1
        lps[i] = k
    return lps


def kmp_search(text, pattern, stats=None):
    """All 0-based start positions, overlaps included. Time O(N + M)."""
    if not pattern:
        raise ValueError("empty pattern")
    lps, res, k, comps = build_lps(pattern), [], 0, 0
    m = len(pattern)
    for i, ch in enumerate(text):
        while k:
            comps += 1
            if ch != pattern[k]:
                k = lps[k - 1]
            else:
                break
        comps += 1 if k == 0 else 0
        if ch == pattern[k]:
            k += 1
        if k == m:
            res.append(i - m + 1)
            k = lps[k - 1]
    if stats is not None:
        stats["char_comparisons"] = comps
    return res


def naive_search(text, pattern, stats=None):
    """Baseline. Time O(N * M) worst case."""
    if not pattern:
        raise ValueError("empty pattern")
    m, res, comps = len(pattern), [], 0
    for i in range(len(text) - m + 1):
        j = 0
        while j < m:
            comps += 1
            if text[i + j] != pattern[j]:
                break
            j += 1
        if j == m:
            res.append(i)
    if stats is not None:
        stats["char_comparisons"] = comps
    return res


# ----------------------------------------------------------- edit distance
def edit_distance(a, b):
    """Returns (distance, script). Ops: ('match',x) ('replace',x,y) ('insert',y) ('delete',x).
    Full table + backtracking. Time and space O(len(a) * len(b))."""
    n, m = len(a), len(b)
    dp = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        dp[i][0] = i
    for j in range(m + 1):
        dp[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            c = 0 if a[i - 1] == b[j - 1] else 1
            dp[i][j] = min(dp[i - 1][j] + 1, dp[i][j - 1] + 1, dp[i - 1][j - 1] + c)
    script, i, j = [], n, m
    while i > 0 or j > 0:
        if i > 0 and j > 0 and a[i - 1] == b[j - 1] and dp[i][j] == dp[i - 1][j - 1]:
            script.append(("match", a[i - 1])); i -= 1; j -= 1
        elif i > 0 and j > 0 and dp[i][j] == dp[i - 1][j - 1] + 1:
            script.append(("replace", a[i - 1], b[j - 1])); i -= 1; j -= 1
        elif i > 0 and dp[i][j] == dp[i - 1][j] + 1:
            script.append(("delete", a[i - 1])); i -= 1
        else:
            script.append(("insert", b[j - 1])); j -= 1
    script.reverse()
    return dp[n][m], script


def edit_distance_reference(a, b):
    """Baseline: distance only, two rows (O(min) memory). Independent of the table code."""
    prev = list(range(len(b) + 1))
    for i in range(1, len(a) + 1):
        cur = [i] + [0] * len(b)
        for j in range(1, len(b) + 1):
            c = 0 if a[i - 1] == b[j - 1] else 1
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + c)
        prev = cur
    return prev[-1]


def apply_script(a, script):
    """Invariant check: applying the script to a gives b."""
    out, pos = [], 0
    for op in script:
        if op[0] in ("match", "replace", "delete"):
            if a[pos] != op[1]:
                raise ValueError("script does not fit the source")
            pos += 1
        if op[0] == "match":
            out.append(op[1])
        elif op[0] == "replace":
            out.append(op[2])
        elif op[0] == "insert":
            out.append(op[1])
    if pos != len(a):
        raise ValueError("script does not consume the whole source")
    return "".join(out)


def script_cost(script):
    return sum(1 for op in script if op[0] != "match")


# ----------------------------------------------------------------- Huffman
def huffman(log):
    """Returns (codes, total_bits). Deterministic tie-break. Time O(N + s log s)."""
    freq = Counter(log)
    if not freq:
        raise ValueError("empty log")
    if len(freq) == 1:
        sym = next(iter(freq))
        return {sym: "0"}, freq[sym]
    heap = [(f, i, s) for i, (s, f) in enumerate(sorted(freq.items()))]
    heapq.heapify(heap)
    nxt = len(heap)
    while len(heap) > 1:
        f1, _, t1 = heapq.heappop(heap)
        f2, _, t2 = heapq.heappop(heap)
        heapq.heappush(heap, (f1 + f2, nxt, (t1, t2)))
        nxt += 1
    codes, stack = {}, [(heap[0][2], "")]
    while stack:                                   # iterative: no recursion limit
        tree, prefix = stack.pop()
        if isinstance(tree, tuple):
            stack.append((tree[0], prefix + "0"))
            stack.append((tree[1], prefix + "1"))
        else:
            codes[tree] = prefix
    return codes, sum(freq[s] * len(c) for s, c in codes.items())


def is_prefix_free(codes):
    cs = sorted(codes.values())
    return all(not cs[i + 1].startswith(cs[i]) for i in range(len(cs) - 1))


def encode(log, codes):
    return "".join(codes[c] for c in log)


def decode(bits, codes):
    inv, out, cur = {c: s for s, c in codes.items()}, [], ""
    for b in bits:
        cur += b
        if cur in inv:
            out.append(inv[cur]); cur = ""
    if cur:
        raise ValueError("trailing bits do not form a code")
    return "".join(out)
