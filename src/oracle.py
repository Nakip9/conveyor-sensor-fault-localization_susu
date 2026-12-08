"""
oracle.py
Oracle diagnoser, ideal model (decision D-ORACLE-1, docs/decisions_log.md section 12). POST HOC, reported as a benchmark.

The oracle keeps every hypothesis (sensor k, level phi, start time t_f in 2..501) plus "healthy" that is
consistent with the observed signals up to the current scan. The healthy phase is known (the plant is the
verified mirror). It reports
    t_det = first scan at which "healthy" is eliminated,
    t_loc = first scan at which all surviving faulty hypotheses name the same sensor.
Delay is split into a physical part (t_vis - t_f, the fault is not yet visible) and an algorithmic part
(t_alarm - t_vis). In the ideal model t_det equals t_vis by construction.

Needs numpy (requirements-dev.txt). Run from the repository root after allphase.py:  python src/oracle.py
Writes results/oracle_501.csv and results/oracle_summary.json.
"""

import csv
import json
import statistics as st
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

from mirror import Plant   # noqa: E402

RESULTS = Path(__file__).resolve().parent.parent / "results"
H = 1503                      # horizon: three product periods
T_GRID = range(2, 502)
NEVER = H + 1


def healthy_matrix():
    p = Plant()
    m = np.zeros((H + 1, 3), dtype=bool)          # row g = scan g (row 0 unused)
    for g in range(1, H + 1):
        h = p.call()
        m[g] = [h[1], h[2], h[3]]
    return m


def observed(healthy, sensor, level, t_f):
    obs = healthy.copy()
    obs[t_f:, sensor - 1] = (level == 1)
    return obs


def build_hypotheses(healthy):
    hyps, meta = [healthy[None, :, :]], [(0, 0, 0)]       # healthy first
    for sensor in (1, 2, 3):
        for level in (1, 2):
            for t_f in T_GRID:
                hyps.append(observed(healthy, sensor, level, t_f)[None, :, :])
                meta.append((sensor, level, t_f))
    return np.concatenate(hyps, axis=0), meta


def first_divergence(hyps, truth):
    """For each hypothesis, the first scan g >= 1 at which its observed signals differ from the truth."""
    diff = (hyps[:, 1:, :] != truth[None, 1:, :]).any(axis=2)      # shape (n, H)
    has = diff.any(axis=1)
    first = np.where(has, diff.argmax(axis=1) + 1, NEVER)
    return first


def main():
    healthy = healthy_matrix()
    hyps, meta = build_hypotheses(healthy)
    sensors = np.array([m[0] for m in meta])
    rows = []
    for sensor in (1, 2, 3):
        for level in (1, 2):
            for t_f in T_GRID:
                truth = observed(healthy, sensor, level, t_f)
                d = first_divergence(hyps, truth)
                t_det = int(d[0])                                   # healthy is hypothesis 0
                s_other = [int(d[sensors == k].max()) for k in (1, 2, 3) if k != sensor]
                t_loc = max(s_other)
                rows.append({"sensor": sensor, "fault": "stuck-ON" if level == 1 else "stuck-OFF",
                             "t_f": t_f, "t_det": t_det, "t_loc": t_loc if t_loc < NEVER else "",
                             "t_loc_minus_t_det": (t_loc - t_det) if t_loc < NEVER else ""})
    with open(RESULTS / "oracle_501.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)

    # compare with the algorithms (allphase_501.csv)
    with open(RESULTS / "allphase_501.csv", encoding="utf-8") as f:
        ap = {(int(r["sensor"]), r["fault"], int(r["t_f"])): r for r in csv.DictReader(f)}
    summary = {"hypotheses": len(meta), "horizon_scans": H, "scenarios": len(rows)}
    unresolved = [r for r in rows if r["t_loc"] == ""]
    summary["not_localised_within_horizon"] = len(unresolved)
    diffs = [r["t_loc_minus_t_det"] for r in rows if r["t_loc"] != ""]
    summary["t_loc_minus_t_det"] = {"min": min(diffs), "max": max(diffs), "equal_zero": sum(1 for x in diffs if x == 0)}
    mism = [r for r in rows if int(ap[(r["sensor"], r["fault"], r["t_f"])]["t_vis"]) != r["t_det"]]
    summary["t_det_differs_from_t_vis"] = len(mism)
    phys = {f: [int(ap[(r["sensor"], f, r["t_f"])]["t_vis"]) - r["t_f"] for r in rows if r["fault"] == f and r["sensor"] == r["sensor"]]
            for f in ("stuck-ON", "stuck-OFF")}
    summary["physical_delay_t_vis_minus_t_f"] = {f: {"median": st.median(v), "min": min(v), "max": max(v)}
                                                 for f, v in phys.items()}
    algo = {}
    for m in ("B0", "B1", "B2", "B3"):
        algo[m] = {}
        for f in ("stuck-ON", "stuck-OFF"):
            sub = [(r, ap[(r["sensor"], r["fault"], r["t_f"])]) for r in rows if r["fault"] == f]
            vals = [int(a[f"{m}_scan"]) - r["t_loc"] for r, a in sub if a[f"{m}_scan"] != "" and r["t_loc"] != ""]
            before = sum(1 for v in vals if v < 0)
            algo[m][f] = {"n": len(vals), "median_t_alarm_minus_t_loc": st.median(vals),
                          "min": min(vals), "max": max(vals), "alarm_before_t_loc": before,
                          "alarm_at_t_loc": sum(1 for v in vals if v == 0)}
    summary["algorithm_alarm_minus_t_loc"] = algo
    with open(RESULTS / "oracle_summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=1, sort_keys=True)
        f.write("\n")
    print(f"Oracle, ideal model: {len(rows)} scenarios, {len(meta)} hypotheses, horizon {H} scans")
    print("=" * 78)
    print(f"not localised within the horizon: {len(unresolved)}")
    print(f"t_loc - t_det: min {summary['t_loc_minus_t_det']['min']}, max {summary['t_loc_minus_t_det']['max']}, "
          f"equal to 0 in {summary['t_loc_minus_t_det']['equal_zero']} of {len(diffs)}")
    print(f"t_det differs from t_vis (allphase_501.csv): {len(mism)}")
    for m in ("B0", "B1", "B2", "B3"):
        for f in ("stuck-ON", "stuck-OFF"):
            a = algo[m][f]
            print(f"{m} {f:<9} alarm - t_loc: median {a['median_t_alarm_minus_t_loc']:>6}  "
                  f"min {a['min']:>5} max {a['max']:>5}   before t_loc {a['alarm_before_t_loc']}, at t_loc {a['alarm_at_t_loc']}")
    print("=" * 78)


if __name__ == "__main__":
    main()
