"""Reference tests on the master dataset. Default data folder: data/phase2_datasets
(override with the LIFELINE_DATA environment variable)."""
import os
import pytest
from src.data_loader import *
from src.decision_modules.module_c import *
from src.decision_modules.module_d import *
from src.decision_modules.module_e import *

DATA = os.environ.get("LIFELINE_DATA", "data/phase2_datasets")
pytestmark = pytest.mark.skipif(not os.path.exists(os.path.join(DATA, "cases.csv")), reason="dataset not extracted")
IDS = sample_case_ids(DATA, "S", 30, 53) if os.path.exists(os.path.join(DATA, "cases.csv")) else []


def test_c_matches_claims():
    W, CL = load_windows(DATA, IDS), load_claims(DATA, IDS)
    for c in IDS:
        assert weighted_interval_dp(W[c], "value")[0] == CL[c]["window_value_opt"]
        assert weighted_interval_dp(W[c], "count")[0] == CL[c]["window_count_opt"]

def test_d_heap_equals_scan_and_sizes():
    I = load_incidents(DATA, IDS)
    for c in IDS:
        out = process_heap(I[c])
        assert out == process_scan(I[c]) and len(out) == len(I[c])

def test_e_patterns_reports_huffman():
    R = load_radio(DATA, IDS)
    for c in IDS:
        r = R[c]
        for p, n in r["patterns"]:
            assert len(kmp_search(r["log"], p)) == n
        d, s = edit_distance(r["report_a"], r["report_b"])
        assert apply_script(r["report_a"], s) == r["report_b"] and d == script_cost(s)
        codes, tot = huffman(r["log"])
        assert is_prefix_free(codes) and len(encode(r["log"], codes)) == tot
