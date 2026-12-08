"""
Gate S0 and later gates: the baseline numbers must not change (decision D-REPRO-2).
Run:  pytest -m "not slow"   (fast)    or    pytest   (everything, a few minutes)
"""

import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

import mirror                                              # noqa: E402
import methods                                             # noqa: E402
from b0 import b0_alarms                                   # noqa: E402


def test_mirror_matches_all_recorded_codesys_snapshots():
    total = failures = 0
    for label, fault, sensor, inject, scan, exp in mirror.CHECKS:
        got = mirror.run(fault, sensor, inject, scan, {scan})[scan]
        for name, e, g in mirror.compare_fields(exp, got):
            total += 1
            failures += (e != g)
    assert total == 63 and failures == 0


def test_methods_self_test_8_of_8():
    assert methods.self_test() == 0


def test_simulate_scans_parameter():
    assert len(methods.simulate(0, 1, 0)) == 3000
    assert len(methods.simulate(0, 1, 0, scans=1002)) == 1002


def test_healthy_3000_scans_no_alarms():
    ev = methods.simulate(0, 1, 0)
    assert methods.b1_alarms(ev) == [] and methods.b2_alarms(ev) == [] and b0_alarms(ev) == []


def test_b0_is_b2_without_two_sensor_alarms():
    for sensor in (1, 2, 3):
        for fault in (1, 2):
            for inj in (25, 137, 300, 499):
                ev = methods.simulate(fault, sensor, inj)
                a2 = methods.b2_alarms(ev)
                a0 = b0_alarms(ev)
                assert a0 == [a for a in a2 if not a[1].startswith("GAP")]
                assert all(not a[1].startswith("GAP") for a in a0)


def test_extra_snapshot_checks_script():
    r = subprocess.run([sys.executable, str(ROOT / "src" / "extra_snapshot_checks.py")],
                       capture_output=True, text=True, cwd=ROOT)
    assert r.returncode == 0 and "FAIL" not in r.stdout


def test_stored_results_json_has_the_paper_numbers():
    d = json.loads((ROOT / "results" / "results.json").read_text(encoding="utf-8"))
    main = d["main_grid_120"]["correct_by_fault"]
    assert main["stuck-ON"] == {"scenarios": 60, "B1": 22, "B2": 44, "B3": 10}
    assert main["stuck-OFF"] == {"scenarios": 60, "B1": 60, "B2": 60, "B3": 60}
    every = d["every_moment_2_to_500"]["correct_by_fault"]
    assert every["stuck-ON"] == {"scenarios": 1497, "B1": 501, "B2": 1097, "B3": 201}
    assert [h["B0"] + h["B1"] + h["B2"] for h in d["healthy_runs"]] == [0, 0]


@pytest.mark.slow
def test_reproduce_paper_57_of_57():
    r = subprocess.run([sys.executable, str(ROOT / "src" / "reproduce_paper.py")],
                       capture_output=True, text=True, cwd=ROOT)
    assert r.returncode == 0 and "Checks: 57   PASS: 57   FAIL: 0" in r.stdout


@pytest.mark.slow
def test_results_json_is_reproduced_byte_for_byte(tmp_path):
    before = (ROOT / "results" / "results.json").read_bytes()
    subprocess.run([sys.executable, str(ROOT / "src" / "export_results.py")], check=True, cwd=ROOT,
                   capture_output=True)
    assert (ROOT / "results" / "results.json").read_bytes() == before
