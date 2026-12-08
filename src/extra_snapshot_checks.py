"""
extra_snapshot_checks.py

Two CODESYS snapshots are described in the paper (Section 5.1) but were not part of the
12 snapshots in mirror.py. Only some fields were recorded for them in experiment_log.csv:

  run03, scan 5104 (restart method not recorded):  bS1_Obs FALSE, bS1_True TRUE
  run04, scan 39499:                               bS2_Obs TRUE,  bS2_True FALSE

This script checks those recorded fields against the Python mirror and nothing else.
The other values were not recorded, so they cannot be checked here.

Standard library only. Run from the repository root with:
    python src/extra_snapshot_checks.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from mirror import run  # noqa: E402

CHECKS = [
    # label, fault, sensor, injection, scan, {field: recorded value}
    ("run03 scan 5104 (stuck-OFF S1 @300)", 2, 1, 300, 5104,
     {"obs": {1: False}, "true": {1: True}}),
    ("run04 scan 39499 (stuck-ON S2 @150)", 1, 2, 150, 39499,
     {"obs": {2: True}, "true": {2: False}}),
]


def main():
    total = failures = 0
    print("Extra CODESYS snapshots: recorded fields only")
    print("=" * 60)
    for label, fault, sensor, inject, scan, exp in CHECKS:
        got = run(fault, sensor, inject, scan, {scan})[scan]
        print(label)
        for s, v in exp["obs"].items():
            total += 1
            ok = got["obs"][s] == v
            failures += not ok
            print(f"   {'PASS' if ok else 'FAIL'}  obs S{s}   recorded {v!s:<6} mirror {got['obs'][s]}")
        for s, v in exp["true"].items():
            total += 1
            ok = got["true"][s] == v
            failures += not ok
            print(f"   {'PASS' if ok else 'FAIL'}  true S{s}  recorded {v!s:<6} mirror {got['true'][s]}")
    print("=" * 60)
    print(f"Checks: {total}, failures: {failures}")
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
