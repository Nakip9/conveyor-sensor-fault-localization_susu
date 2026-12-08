"""
allphase.py
All-phase injection sweep, ideal model (decisions D-SWEEP-2 and D-SWEEP-3, docs/decisions_log.md section 12).

Primary grid:   t_f = 2..501  (500 injection scans, one full product period of 501 scans;
                3 sensors x 2 fault levels x 500 = 3000 scenarios).
Two-period check (D-SWEEP-3): t_f = 2..1002. For every t_f in 2..501 the outcome at t_f and at t_f + 501 is compared.
Methods: B0, B1, B2, B3 (first alarm of each run; Rule E names the sensor).
A scenario with no alarm counts as "not correct" for isolation.

Writes results/allphase_501.csv, results/two_period_check.csv, results/allphase_summary.json.
Run from the repository root:  python src/allphase.py
Standard library only (about one minute).
"""

import csv
import json
import statistics as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from mirror import Plant                                   # noqa: E402
from methods import simulate, b1_alarms, b2_alarms, FAULT_NAME   # noqa: E402
from b0 import b0_alarms                                   # noqa: E402

RESULTS = Path(__file__).resolve().parent.parent / "results"
PERIOD = 501
GRID_PRIMARY = list(range(2, PERIOD + 1))          # 2..501
GRID_TWO = list(range(2, 2 * PERIOD + 1))          # 2..1002
SCANS = 3000


def healthy_signal(sensor, scans=SCANS):
    p = Plant()
    return {t: p.call()[sensor] for t in range(1, scans + 1)}


_HEALTHY = {s: healthy_signal(s) for s in (1, 2, 3)}


def first_visible(sensor, fault, t_f):
    """t_vis: first scan >= t_f at which the observed signal differs from the healthy one."""
    phi = (fault == 1)
    h = _HEALTHY[sensor]
    for t in range(t_f, SCANS + 1):
        if h[t] != phi:
            return t
    return None


def b3_first(a1, a2):
    if not a1 or not a2:
        return None
    (g1, _, e1, _), (g2, _, e2, _) = a1[0], a2[0]
    return max(g1, g2), (e1 if e1 == e2 else None)


def scenario(sensor, fault, t_f):
    ev = simulate(fault, sensor, t_f)
    a0, a1, a2 = b0_alarms(ev), b1_alarms(ev), b2_alarms(ev)
    t_vis = first_visible(sensor, fault, t_f)
    out = {"sensor": sensor, "fault": FAULT_NAME[fault], "t_f": t_f, "t_vis": t_vis}
    firsts = {"B0": (a0[0][0], a0[0][2]) if a0 else None,
              "B1": (a1[0][0], a1[0][2]) if a1 else None,
              "B2": (a2[0][0], a2[0][2]) if a2 else None,
              "B3": b3_first(a1, a2)}
    for m, r in firsts.items():
        if r is None:
            out.update({f"{m}_scan": "", f"{m}_sensor": "", f"{m}_correct": 0,
                        f"{m}_delay_inj": "", f"{m}_delay_vis": ""})
        else:
            g, e = r
            out.update({f"{m}_scan": g, f"{m}_sensor": "" if e is None else e,
                        f"{m}_correct": int(e == sensor),
                        f"{m}_delay_inj": g - t_f,
                        f"{m}_delay_vis": "" if t_vis is None else g - t_vis})
    return out


def run_grid(grid):
    rows = []
    for sensor in (1, 2, 3):
        for fault in (1, 2):
            for t_f in grid:
                rows.append(scenario(sensor, fault, t_f))
    return rows


def med_range(vals):
    vals = [v for v in vals if v != ""]
    if not vals:
        return None
    return {"n": len(vals), "median": st.median(vals), "min": min(vals), "max": max(vals)}


def summarize(rows):
    out = {}
    for m in ("B0", "B1", "B2", "B3"):
        out[m] = {}
        for fault in ("stuck-ON", "stuck-OFF"):
            sub = [r for r in rows if r["fault"] == fault]
            det = [r for r in sub if r[f"{m}_scan"] != ""]
            out[m][fault] = {
                "scenarios": len(sub),
                "detected": len(det),
                "correct": sum(r[f"{m}_correct"] for r in sub),
                "delay_from_injection": med_range([r[f"{m}_delay_inj"] for r in det]),
                "delay_from_visibility": med_range([r[f"{m}_delay_vis"] for r in det]),
            }
    return out


def two_period_check(rows_two):
    """Compare t_f and t_f + 501 for every t_f in 2..501 (D-SWEEP-3)."""
    idx = {(r["sensor"], r["fault"], r["t_f"]): r for r in rows_two}
    detail, summary = [], {}
    for m in ("B0", "B1", "B2", "B3"):
        summary[m] = {}
        for fault in ("stuck-ON", "stuck-OFF"):
            pairs = diff_correct = diff_detect = diff_delay = 0
            for sensor in (1, 2, 3):
                for t in GRID_PRIMARY:
                    a, b = idx[(sensor, fault, t)], idx[(sensor, fault, t + PERIOD)]
                    pairs += 1
                    same_c = a[f"{m}_correct"] == b[f"{m}_correct"]
                    same_d = (a[f"{m}_scan"] != "") == (b[f"{m}_scan"] != "")
                    da, db = a[f"{m}_delay_inj"], b[f"{m}_delay_inj"]
                    same_t = da == db
                    diff_correct += not same_c
                    diff_detect += not same_d
                    diff_delay += not same_t
                    if not (same_c and same_d and same_t):
                        detail.append({"method": m, "sensor": sensor, "fault": fault, "t_f": t,
                                       "correct_t": a[f"{m}_correct"], "correct_t+501": b[f"{m}_correct"],
                                       "delay_t": da, "delay_t+501": db})
            summary[m][fault] = {"pairs": pairs, "outcome_differs": diff_correct,
                                 "detection_differs": diff_detect, "delay_differs": diff_delay}
    return summary, detail


def write_csv(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main():
    RESULTS.mkdir(exist_ok=True)
    rows_two = run_grid(GRID_TWO)
    rows = [r for r in rows_two if r["t_f"] <= PERIOD]
    write_csv(RESULTS / "allphase_501.csv", rows)
    summary = summarize(rows)
    rows_ss = [r for r in rows_two if r["t_f"] > PERIOD]      # t_f = 502..1002: second period, start-up over
    rows_ss = [r for r in rows_ss if r["t_f"] >= PERIOD + 2]  # 503..1002: the 500 phases 2..501 shifted by one period
    summary_ss = summarize(rows_ss)
    tp_summary, tp_detail = two_period_check(rows_two)
    if tp_detail:
        write_csv(RESULTS / "two_period_check.csv", tp_detail)
    elif (RESULTS / "two_period_check.csv").exists():
        (RESULTS / "two_period_check.csv").unlink()
    doc = {"grid": "t_f = 2..501", "scenarios": len(rows), "scans_per_run": SCANS,
           "summary": summary,
           "second_period_t_f_503_to_1002": {"scenarios": len(rows_ss), "summary": summary_ss,
                                              "note": "post hoc: same phases as the primary grid, shifted by one period"},
           "two_period_check": tp_summary,
           "two_period_differences_listed_in": "two_period_check.csv (absent if there are none)"}
    with open(RESULTS / "allphase_summary.json", "w", encoding="utf-8") as f:
        json.dump(doc, f, indent=1, sort_keys=True)
        f.write("\n")
    print(f"All-phase sweep, ideal model: {len(rows)} scenarios (t_f = 2..501)")
    print("=" * 78)
    for m in ("B0", "B1", "B2", "B3"):
        for fault in ("stuck-ON", "stuck-OFF"):
            s = summary[m][fault]
            print(f"{m} {fault:<9} detected {s['detected']:>4}/{s['scenarios']}  "
                  f"correct sensor {s['correct']:>4}/{s['scenarios']}")
    print("-" * 78)
    print("Second period only (t_f = 503..1002, start-up transient over), correct sensor:")
    for m in ("B0", "B1", "B2", "B3"):
        a, b = summary_ss[m]["stuck-ON"], summary_ss[m]["stuck-OFF"]
        print(f"{m}  stuck-ON {a['correct']:>4}/{a['scenarios']}   stuck-OFF {b['correct']:>4}/{b['scenarios']}")
    print("-" * 78)
    print("Two-period check (outcome at t_f vs t_f + 501), number of differing pairs out of 1500 per cell:")
    for m in ("B0", "B1", "B2", "B3"):
        for fault in ("stuck-ON", "stuck-OFF"):
            s = tp_summary[m][fault]
            print(f"{m} {fault:<9} correctness differs {s['outcome_differs']:>4}  "
                  f"detection differs {s['detection_differs']:>4}  delay differs {s['delay_differs']:>4}")
    print("=" * 78)


if __name__ == "__main__":
    main()
