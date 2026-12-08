"""
reproduce_paper.py

Recomputes every quantitative claim in the results and discussion sections of the paper
from the code in this folder, and checks each one against the value printed in the paper.
A line marked FAIL means the code and the paper disagree and must be reconciled before submission.

Standard library only. Run from the repository root with:
    python src/reproduce_paper.py

Nothing is written to disk.
"""

import statistics as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from mirror import Plant                                   # noqa: E402
from methods import simulate, b1_alarms, b2_alarms         # noqa: E402

MAIN_GRID = list(range(25, 501, 25))        # 20 injection moments
SHIFTED_GRID = list(range(13, 489, 25))     # 20 moments, shifted by 12 scans
ALL_MOMENTS = list(range(2, 501))           # every moment 2..500 (post hoc)

results = []


def check(name, got, expected):
    ok = got == expected
    results.append(ok)
    flag = "PASS" if ok else "FAIL"
    print(f"  {flag}  {name:<58} code {str(got):<14} paper {expected}")


def first_b3(a1, a2):
    """B3 (D-B3-1..3): first alarm = later of B1's and B2's first alarms."""
    if not a1 or not a2:
        return None
    g1, _, e1, o1 = a1[0]
    g2, _, e2, o2 = a2[0]
    first = max(g1, g2)
    rule_e = e1 if e1 == e2 else None            # None = ambiguous
    rule_o = o1 if (o2 is not None and o1 == o2) else None
    return dict(first=first, e=rule_e, o=rule_o, g1=g1, g2=g2)


def run_grid(injections):
    """One row per scenario: sensor, fault, injection, B1 alarms, B2 alarms, B3 result, events."""
    rows = []
    for sensor in (1, 2, 3):
        for fault in (1, 2):                     # 1 = stuck-ON, 2 = stuck-OFF
            for inj in injections:
                ev = simulate(fault, sensor, inj)
                a1 = b1_alarms(ev)
                a2 = b2_alarms(ev)
                rows.append(dict(sensor=sensor, fault=fault, inj=inj,
                                 a1=a1, a2=a2, b3=first_b3(a1, a2)))
    return rows


def summary(rows, label):
    """Counts for one grid, as they appear in Tables 2 and 5 of the paper."""
    out = {}
    for m, key in (("B1", "a1"), ("B2", "a2")):
        det = [r for r in rows if r[key]]
        out[m] = dict(
            detected=len(det),
            zero_delay=sum(1 for r in det if r[key][0][0] == r["inj"]),
            ruleE=sum(1 for r in det if r[key][0][2] == r["sensor"]),
            ruleE_on=sum(1 for r in det if r[key][0][2] == r["sensor"] and r["fault"] == 1),
            ruleE_off=sum(1 for r in det if r[key][0][2] == r["sensor"] and r["fault"] == 2),
            ruleO_issued=sum(1 for r in det if r[key][0][3] is not None),
            ruleO=sum(1 for r in det if r[key][0][3] == r["sensor"]),
        )
    det3 = [r for r in rows if r["b3"]]
    issued_e = [r for r in det3 if r["b3"]["e"] is not None]
    issued_o = [r for r in det3 if r["b3"]["o"] is not None]
    out["B3"] = dict(
        detected=len(det3),
        zero_delay=sum(1 for r in det3 if r["b3"]["first"] == r["inj"]),
        ruleE=sum(1 for r in issued_e if r["b3"]["e"] == r["sensor"]),
        ruleE_issued=len(issued_e),
        ruleE_on_issued=sum(1 for r in issued_e if r["fault"] == 1),
        ruleE_on_correct=sum(1 for r in issued_e if r["fault"] == 1 and r["b3"]["e"] == r["sensor"]),
        ambiguous=sum(1 for r in det3 if r["b3"]["e"] is None),
        ruleO=sum(1 for r in issued_o if r["b3"]["o"] == r["sensor"]),
        ruleO_issued=len(issued_o),
        ruleE_correct_all=sum(1 for r in det3 if r["b3"]["e"] == r["sensor"]),
    )
    return out


def delay_stats(rows, method, fault):
    """Table 3 columns: delay > 0 (n, median, range), delay 0 count, delay from first visibility."""
    key = {"B1": "a1", "B2": "a2"}.get(method)
    delays, zero = [], 0
    for r in rows:
        if r["fault"] != fault:
            continue
        if method == "B3":
            if not r["b3"]:
                continue
            g = r["b3"]["first"]
        else:
            if not r[key]:
                continue
            g = r[key][0][0]
        d = g - r["inj"]
        if d == 0:
            zero += 1
        else:
            delays.append(d)
    return delays, zero


def visibility_delays(rows, method, fault):
    """Delay from first visibility (D-LOG-3, post hoc analysis)."""
    healthy = {}
    vals = []
    for r in rows:
        if r["fault"] != fault:
            continue
        if method == "B3":
            if not r["b3"]:
                continue
            g = r["b3"]["first"]
        else:
            key = "a1" if method == "B1" else "a2"
            if not r[key]:
                continue
            g = r[key][0][0]
        sensor, inj = r["sensor"], r["inj"]
        if sensor not in healthy:
            p = Plant()
            healthy[sensor] = {t: p.call()[sensor] for t in range(1, 3001)}
        phi = (fault == 1)
        tx = next((t for t in range(inj, 3001) if healthy[sensor][t] != phi), None)
        if tx is not None:
            vals.append(g - tx)
    return vals


def main():
    print("Reproducing the paper's results (main grid, 120 scenarios)")
    print("=" * 96)
    rows = run_grid(MAIN_GRID)
    s = summary(rows, "main")

    print("Table 2. Detection and localization")
    check("B1 detected", s["B1"]["detected"], 120)
    check("B2 detected", s["B2"]["detected"], 120)
    check("B3 detected", s["B3"]["detected"], 120)
    check("B1 first alarm at injection (delay 0)", s["B1"]["zero_delay"], 38)
    check("B2 first alarm at injection (delay 0)", s["B2"]["zero_delay"], 21)
    check("B3 first alarm at injection (delay 0)", s["B3"]["zero_delay"], 6)
    check("B1 rule E correct, total", s["B1"]["ruleE"], 82)
    check("B1 rule E correct, stuck-ON", s["B1"]["ruleE_on"], 22)
    check("B1 rule E correct, stuck-OFF", s["B1"]["ruleE_off"], 60)
    check("B2 rule E correct, total", s["B2"]["ruleE"], 104)
    check("B2 rule E correct, stuck-ON", s["B2"]["ruleE_on"], 44)
    check("B2 rule E correct, stuck-OFF", s["B2"]["ruleE_off"], 60)
    check("B3 rule E correct, total", s["B3"]["ruleE_correct_all"], 70)
    check("B3 rule E answers issued", s["B3"]["ruleE_issued"], 74)
    check("B3 rule E ambiguous", s["B3"]["ambiguous"], 46)
    check("B3 rule E correct, stuck-ON (of 14 issued)", s["B3"]["ruleE_on_correct"], 10)
    check("B3 rule E issued, stuck-ON", s["B3"]["ruleE_on_issued"], 14)
    check("B1 rule O correct, total", s["B1"]["ruleO"], 38)
    check("B1 rule O issued", s["B1"]["ruleO_issued"], 120)
    check("B2 rule O correct, total", s["B2"]["ruleO"], 57)
    check("B2 rule O issued", s["B2"]["ruleO_issued"], 63)
    check("B3 rule O correct, total", s["B3"]["ruleO"], 32)
    check("B3 rule O issued", s["B3"]["ruleO_issued"], 32)

    print("\nSection 6.4. Combined rule and overlap of B1 and B2")
    both = only1 = only2 = neither = 0
    diff_scan = 0
    diff_sensor = 0
    diff_sensor_on = 0
    b3_later_b2 = b3_later_b1 = 0
    b3_wrong = []
    for r in rows:
        if not (r["a1"] and r["a2"]):
            continue
        c1 = r["a1"][0][2] == r["sensor"]
        c2 = r["a2"][0][2] == r["sensor"]
        if c1 and c2:
            both += 1
        elif c1:
            only1 += 1
        elif c2:
            only2 += 1
        else:
            neither += 1
        if r["a1"][0][0] != r["a2"][0][0]:
            diff_scan += 1
        if r["a1"][0][2] != r["a2"][0][2]:
            diff_sensor += 1
            diff_sensor_on += (r["fault"] == 1)
        if r["b3"]:
            b3_later_b2 += r["b3"]["first"] > r["b3"]["g2"]
            b3_later_b1 += r["b3"]["first"] > r["b3"]["g1"]
            if r["b3"]["e"] is not None and r["b3"]["e"] != r["sensor"]:
                b3_wrong.append((r["sensor"], r["fault"], r["inj"]))
    check("both B1 and B2 correct", both, 70)
    check("only B1 correct", only1, 12)
    check("only B2 correct", only2, 34)
    check("neither correct", neither, 4)
    check("B1 and B2 first alarms on different scans", diff_scan, 114)
    check("B1 and B2 name different sensors", diff_sensor, 46)
    check("   ... of which stuck-ON", diff_sensor_on, 46)
    check("B3 first alarm later than B2", b3_later_b2, 80)
    check("B3 first alarm later than B1", b3_later_b1, 34)
    check("B3 wrong committed answers", len(b3_wrong), 4)

    print("\nTable 3. Detection delay (scans), main grid")
    for m in ("B1", "B2", "B3"):
        for fault, name in ((1, "ON"), (2, "OFF")):
            d, zero = delay_stats(rows, m, fault)
            n = len(d)
            med = st.median(d) if d else None
            rng = (min(d), max(d)) if d else None
            expected = PAPER_TABLE3.get((m, name))
            check(f"{m} {name}: delay>0 n, median, range, delay0",
                  (n, med, rng, zero), expected)

    print("\nSection 6.3. Delay measured from first visibility, main grid")
    for m, name, expected in VIS_EXPECTED:
        fault = 1 if name == "ON" else 2
        vals = visibility_delays(rows, m, fault)
        check(f"{m} {name}: visibility median, range",
              (st.median(vals), (min(vals), max(vals))), expected)

    print("\nSection 6.5 and Table 5. Sensitivity to the injection grid (post hoc)")
    shifted = summary(run_grid(SHIFTED_GRID), "shifted")
    check("shifted grid n=120: B1 rule E correct", shifted["B1"]["ruleE"], 80)
    check("shifted grid: B2 rule E correct", shifted["B2"]["ruleE"], 104)
    check("shifted grid: B3 rule E correct / issued",
          (shifted["B3"]["ruleE_correct_all"], shifted["B3"]["ruleE_issued"]), (68, 72))

    all_rows = run_grid(ALL_MOMENTS)
    every = summary(all_rows, "all")
    check("every moment n=2994: B1 rule E correct", every["B1"]["ruleE"], 1998)
    check("every moment: B2 rule E correct", every["B2"]["ruleE"], 2594)
    check("every moment: B3 rule E correct / issued",
          (every["B3"]["ruleE_correct_all"], every["B3"]["ruleE_issued"]), (1698, 1798))
    on = [r for r in all_rows if r["fault"] == 1]
    off = [r for r in all_rows if r["fault"] == 2]
    check("every moment, stuck-ON: B1 correct of 1497",
          sum(1 for r in on if r["a1"] and r["a1"][0][2] == r["sensor"]), 501)
    check("every moment, stuck-ON: B2 correct of 1497",
          sum(1 for r in on if r["a2"] and r["a2"][0][2] == r["sensor"]), 1097)
    check("every moment, stuck-ON: B3 correct of 1497",
          sum(1 for r in on if r["b3"] and r["b3"]["e"] == r["sensor"]), 201)
    check("every moment, stuck-OFF: B1 correct of 1497",
          sum(1 for r in off if r["a1"] and r["a1"][0][2] == r["sensor"]), 1497)
    check("every moment, stuck-OFF: B2 correct of 1497",
          sum(1 for r in off if r["a2"] and r["a2"][0][2] == r["sensor"]), 1497)
    check("every moment, stuck-OFF: B3 correct of 1497",
          sum(1 for r in off if r["b3"] and r["b3"]["e"] == r["sensor"]), 1497)

    print("\nSection 5.1 and 5.3. Artifacts and healthy runs")
    artifacts = 0
    for r in rows:
        ev = simulate(r["fault"], r["sensor"], r["inj"])
        if any(s == r["sensor"] and kind in ("R", "F")
               for kind, s in ev[r["inj"] - 1][1]):
            artifacts += 1
    check("scenarios with an artifact at injection", artifacts, 60)
    base_a1 = b1_alarms(simulate(0, 1, 0))
    base_a2 = b2_alarms(simulate(0, 1, 0))
    check("healthy 3000 scans: B1 + B2 alarms", len(base_a1) + len(base_a2), 0)

    print("=" * 96)
    failed = results.count(False)
    print(f"Checks: {len(results)}   PASS: {len(results) - failed}   FAIL: {failed}")
    return 0 if failed == 0 else 1


# Expected values copied from the paper, Table 3 (n, median, range, delay-0 count).
PAPER_TABLE3 = {
    ("B1", "ON"): (22, 200.0, (51, 350), 38),
    ("B1", "OFF"): (60, 401.0, (101, 676), 0),
    ("B2", "ON"): (42, 51.0, (1, 51), 18),
    ("B2", "OFF"): (57, 251.0, (1, 527), 3),
    ("B3", "ON"): (54, 51.0, (25, 350), 6),
    ("B3", "OFF"): (60, 425.5, (101, 676), 0),
}

# Expected values copied from the paper, delay from first visibility (median, range).
VIS_EXPECTED = [
    ("B1", "ON", (0.0, (0, 350))),
    ("B2", "ON", (50.0, (0, 51))),
    ("B1", "OFF", (200.0, (101, 676))),
    ("B2", "OFF", (1.0, (0, 502))),
]


if __name__ == "__main__":
    sys.exit(main())
