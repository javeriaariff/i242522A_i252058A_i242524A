import random
import pytest
from src.decision_modules.module_c import *
from src.decision_modules.module_d import *
from src.decision_modules.module_e import *

W = [{"window_id": 1, "start": 0, "finish": 5, "value": 10},
     {"window_id": 2, "start": 5, "finish": 8, "value": 4},     # touches 1
     {"window_id": 3, "start": 3, "finish": 9, "value": 20}]


def test_c_touching_compatible():
    assert is_compatible(W, [1, 2])
    assert weighted_interval_dp(W, "count")[0] == 2 == earliest_finish_greedy(W)[0]

def test_c_value_beats_greedy_count():
    v, ids = weighted_interval_dp(W, "value")
    assert v == 20 and ids == [3]

def test_c_empty_and_bad_input():
    assert weighted_interval_dp([]) == (0, [])
    with pytest.raises(ValueError):
        weighted_interval_dp([{"window_id": 1, "start": 5, "finish": 2, "value": 1}])
    with pytest.raises(ValueError):
        weighted_interval_dp(W, "bogus")

def test_c_day_rule():
    assert [w["window_id"] for w in available_windows(W, 4)] == [2, 3]   # 1+4 = 5 removed

def test_d_order_and_ties():
    inc = [{"alarm_id": 1, "tick": 0, "priority": 5},
           {"alarm_id": 2, "tick": 0, "priority": 9},
           {"alarm_id": 3, "tick": 0, "priority": 9}]
    assert [a for _, a in process_heap(inc)] == [2, 3, 1]
    assert [t for t, _ in process_heap(inc)] == [0, 1, 2]

def test_d_idle_gap_and_empty():
    inc = [{"alarm_id": 1, "tick": 0, "priority": 1}, {"alarm_id": 2, "tick": 10, "priority": 1}]
    assert process_heap(inc) == [(0, 1), (10, 2)]
    assert process_heap([]) == [] == process_scan([])

def test_d_invalid_priority():
    with pytest.raises(ValueError):
        process_heap([{"alarm_id": 1, "tick": 0, "priority": 11}])

def test_d_add_alarm():
    out = add_alarm([{"alarm_id": 4, "tick": 3, "priority": 1}], 9)
    assert out[-1] == {"alarm_id": 5, "tick": 0, "priority": 9}

def test_d_heap_equals_scan():
    rnd = random.Random(53)
    inc = [{"alarm_id": i, "tick": rnd.randint(0, 20), "priority": rnd.randint(1, 10)} for i in range(1, 300)]
    assert process_heap(inc) == process_scan(inc)

def test_e_overlaps():
    assert kmp_search("aaaa", "aa") == [0, 1, 2]
    assert kmp_search("abcabcabc", "abcabc") == [0, 3]
    assert kmp_search("abc", "abcd") == []
    with pytest.raises(ValueError):
        kmp_search("abc", "")

def test_e_kmp_vs_naive_random():
    rnd = random.Random(1)
    for _ in range(200):
        t = "".join(rnd.choice("ab") for _ in range(rnd.randint(0, 40)))
        p = "".join(rnd.choice("ab") for _ in range(rnd.randint(1, 5)))
        assert kmp_search(t, p) == naive_search(t, p)

def test_e_edit():
    d, s = edit_distance("kitten", "sitting")
    assert d == 3 == script_cost(s) == edit_distance_reference("kitten", "sitting")
    assert apply_script("kitten", s) == "sitting"
    assert edit_distance("", "abc")[0] == 3 and edit_distance("", "")[0] == 0

def test_e_huffman():
    codes, total = huffman("aaaabbc")
    assert is_prefix_free(codes) and total == 10
    assert decode(encode("aaaabbc", codes), codes) == "aaaabbc"
    assert huffman("aaaa") == ({"a": "0"}, 4)
    with pytest.raises(ValueError):
        huffman("")
