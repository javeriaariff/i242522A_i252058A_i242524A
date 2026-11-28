"""Fault injection: each buggy copy must be CAUGHT (give a wrong answer on a known case)."""
from src.decision_modules import module_c, module_d, module_e


def test_fault_c_touching_treated_as_overlap():
    def buggy_pred(ws):                       # '<' instead of '<=' on touching windows
        f = [w["finish"] for w in ws]
        return [sum(1 for x in f[:j] if x < w["start"]) for j, w in enumerate(ws)]
    orig, module_c._predecessors = module_c._predecessors, buggy_pred
    try:
        touching = [{"window_id": 1, "start": 0, "finish": 5, "value": 1},
                    {"window_id": 2, "start": 5, "finish": 8, "value": 1}]
        assert module_c.weighted_interval_dp(touching, "count")[0] != 2   # bug visible
    finally:
        module_c._predecessors = orig
    assert module_c.weighted_interval_dp(touching, "count")[0] == 2       # real code fine


def test_fault_d_wrong_tie_rule():
    orig = module_d._key
    module_d._key = lambda a: (-a["priority"], -a["alarm_id"], a["alarm_id"])   # ties by id DESC
    try:
        inc = [{"alarm_id": 2, "tick": 0, "priority": 9}, {"alarm_id": 3, "tick": 0, "priority": 9}]
        assert [a for _, a in module_d.process_heap(inc)] != [2, 3]
    finally:
        module_d._key = orig


def test_fault_e_kmp_loses_overlaps():
    def buggy(text, p):                       # resets k to 0 after a match
        lps, res, k = module_e.build_lps(p), [], 0
        for i, ch in enumerate(text):
            while k and ch != p[k]:
                k = lps[k - 1]
            if ch == p[k]:
                k += 1
            if k == len(p):
                res.append(i - k + 1); k = 0
        return res
    assert buggy("aaaa", "aa") != [0, 1, 2]
    assert module_e.kmp_search("aaaa", "aa") == [0, 1, 2]


def test_fault_e_edit_distance_replace_free():
    def buggy(a, b):                          # replace costs 0
        n, m = len(a), len(b)
        dp = [[i + j if i == 0 or j == 0 else 0 for j in range(m + 1)] for i in range(n + 1)]
        for i in range(1, n + 1):
            for j in range(1, m + 1):
                dp[i][j] = min(dp[i-1][j] + 1, dp[i][j-1] + 1, dp[i-1][j-1])
        return dp[n][m]
    assert buggy("kitten", "sitting") != 3
