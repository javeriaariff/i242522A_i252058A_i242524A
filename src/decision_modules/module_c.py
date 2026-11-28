"""Module C: rescue scheduling (weighted interval scheduling).

Window = dict with window_id, start, finish, value. Touching windows
(finish == start) are compatible. Ties are broken by window_id ascending.
"""


def _validate(windows):
    for w in windows:
        if w["finish"] < w["start"]:
            raise ValueError(f"window {w['window_id']} finishes before it starts")


def _order(windows):
    return sorted(windows, key=lambda w: (w["finish"], w["window_id"]))


def available_windows(windows, day):
    """Campaign rule: window_id + day divisible by 5 -> unavailable that day."""
    return [w for w in windows if (w["window_id"] + day) % 5 != 0]


def _predecessors(ws):
    """p[j] = number of windows (in finish order) that end <= start of ws[j]. Binary search."""
    finishes = [w["finish"] for w in ws]
    p = []
    for j, w in enumerate(ws):
        lo, hi = 0, j
        while lo < hi:
            mid = (lo + hi) // 2
            if finishes[mid] <= w["start"]:
                lo = mid + 1
            else:
                hi = mid
        p.append(lo)
    return p


def weighted_interval_dp(windows, objective="value"):
    """Optimal schedule. objective: 'value' (total value) or 'count' (most windows).
    Returns (best, chosen_window_ids sorted by finish). Time O(n log n)."""
    if objective not in ("value", "count"):
        raise ValueError("objective must be 'value' or 'count'")
    if not windows:
        return 0, []
    _validate(windows)
    ws = _order(windows)
    n = len(ws)
    wt = [w["value"] if objective == "value" else 1 for w in ws]
    p = _predecessors(ws)
    dp = [0] * (n + 1)
    for j in range(1, n + 1):
        dp[j] = max(dp[j - 1], wt[j - 1] + dp[p[j - 1]])
    chosen, j = [], n
    while j > 0:
        if wt[j - 1] + dp[p[j - 1]] > dp[j - 1]:
            chosen.append(ws[j - 1]["window_id"])
            j = p[j - 1]
        else:
            j -= 1
    chosen.reverse()
    return dp[n], chosen


def earliest_finish_greedy(windows):
    """Baseline: optimal for COUNT only. Returns (count, ids)."""
    if not windows:
        return 0, []
    _validate(windows)
    chosen, last = [], None
    for w in _order(windows):
        if last is None or w["start"] >= last:
            chosen.append(w["window_id"])
            last = w["finish"]
    return len(chosen), chosen


def total_value(windows, ids):
    by_id = {w["window_id"]: w for w in windows}
    return sum(by_id[i]["value"] for i in ids)


def is_compatible(windows, ids):
    """Invariant check: chosen windows are pairwise compatible."""
    by_id = {w["window_id"]: w for w in windows}
    sel = sorted((by_id[i] for i in ids), key=lambda w: (w["start"], w["finish"]))
    return all(sel[i]["finish"] <= sel[i + 1]["start"] for i in range(len(sel) - 1))


def brute_force(windows, objective="value"):
    """Reference for tiny inputs (n <= 20): try every subset."""
    best = 0
    n = len(windows)
    for mask in range(1 << n):
        sub = [windows[i] for i in range(n) if mask >> i & 1]
        ids = [w["window_id"] for w in sub]
        if is_compatible(windows, ids):
            s = sum(w["value"] for w in sub) if objective == "value" else len(sub)
            best = max(best, s)
    return best
