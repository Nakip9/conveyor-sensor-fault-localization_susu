"""Group A analyses (ideal model): consistency with the baseline and internal checks."""

import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))


def _rows(name):
    with open(ROOT / "results" / name, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def test_allphase_restricted_to_2_500_equals_baseline_every_moment():
    rows = [r for r in _rows("allphase_501.csv") if int(r["t_f"]) <= 500]
    on = [r for r in rows if r["fault"] == "stuck-ON"]
    assert len(on) == 1497
    assert sum(int(r["B1_correct"]) for r in on) == 501
    assert sum(int(r["B2_correct"]) for r in on) == 1097
    assert sum(int(r["B3_correct"]) for r in on) == 201
    off = [r for r in rows if r["fault"] == "stuck-OFF"]
    assert all(int(r[f"{m}_correct"]) == 1 for r in off for m in ("B1", "B2", "B3"))


def test_allphase_has_3000_scenarios_and_b0_is_perfect_in_the_ideal_model():
    rows = _rows("allphase_501.csv")
    assert len(rows) == 3000
    assert all(int(r["B0_correct"]) == 1 for r in rows)


def test_two_period_differences_are_only_start_up_of_sensor_1():
    p = ROOT / "results" / "two_period_check.csv"
    if not p.exists():
        return
    for r in _rows("two_period_check.csv"):
        assert r["sensor"] == "1" and int(r["t_f"]) <= 50


def test_oracle_detection_time_equals_first_visibility():
    s = json.loads((ROOT / "results" / "oracle_summary.json").read_text(encoding="utf-8"))
    assert s["scenarios"] == 3000 and s["t_det_differs_from_t_vis"] == 0
    assert s["not_localised_within_horizon"] == 0
    assert s["t_loc_minus_t_det"]["max"] == 0


def test_noise_decision_file_is_consistent_with_the_rule():
    d = json.loads((ROOT / "results" / "noise_decision.json").read_text(encoding="utf-8"))
    assert d["quick_run"] is False and d["FA_max_per_1000_products"] == 1.0
    dec = d["decision"]
    if dec["branch"] == 1:
        assert dec["test_B0_false_alarms_wilson_hi_per_1000"] <= 1.0
        assert dec["test_B0_stuck_ON_isolation"] >= 0.99
        assert not any(t["b0_significantly_worse"] for t in dec["mcnemar_stuck_ON"].values())
