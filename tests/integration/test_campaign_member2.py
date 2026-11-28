"""Integration: loader -> modules C and D -> seven campaign days."""
import os
import pytest
from src.data_loader import sample_case_ids, load_windows, load_incidents
from src.campaign_coordinator import member2_day

DATA = os.environ.get("LIFELINE_DATA", "data/phase2_datasets")
pytestmark = pytest.mark.skipif(not os.path.exists(os.path.join(DATA, "cases.csv")), reason="dataset not extracted")


def test_seven_days_on_a_sample_case():
    case = sample_case_ids(DATA, "M", 1, 53)[0]
    W, I = load_windows(DATA, [case])[case], load_incidents(DATA, [case])[case]
    results = [member2_day(W, I, d) for d in range(1, 8)]
    assert all(r["compatible"] and r["queue_matches_baseline"] for r in results)
    assert results[1]["alarms"] == len(I) + 1      # Day 2 extra alarm
    assert results[4]["alarms"] == len(I) + 1      # Day 5 extra alarm
    assert results[0]["alarms"] == len(I)
    assert all(r["value_gain_over_greedy"] >= 0 for r in results)


def test_empty_day_does_not_crash():
    r = member2_day([], [], 3)
    assert r["schedule_value"] == 0 and r["first_release"] == []
