"""
b3_sweep.py
Combined diagnosis B3 on the same 120-scenario sweep as methods.py.
Rules (decisions_log section 6a):
  D-B3-1: B3 alarms only when both B1 and B2 alarm. Its first alarm is the later of the two.
  D-B3-2: B3 names a sensor only when B1 and B2 name the same sensor; otherwise "ambiguous".
  D-B3-3: Rule-E primary, Rule-O secondary.
Imports the verified B1 and B2 code from methods.py in the same folder.
Run with:  python b3_sweep.py
"""

import csv
from methods import simulate, b1_alarms, b2_alarms, INJECTIONS, SENSORS, FAULTS, FAULT_NAME

FIELDS = ["run_id", "sensor", "fault", "injection", "b3_detected", "b3_first_scan",
          "b3_delay", "b3_ruleE", "b3_ruleO", "b3_ruleE_correct", "b3_ruleO_correct"]


def b3(ev):
    """Returns (first_scan, ruleE, ruleO), or None if B3 does not alarm."""
    a1 = b1_alarms(ev)
    a2 = b2_alarms(ev)
    if not a1 or not a2:
        return None
    g1, _, e1, o1 = a1[0]
    g2, _, e2, o2 = a2[0]
    first = max(g1, g2)                                   # D-B3-1: later of the two
    rule_e = e1 if e1 == e2 else "ambiguous"              # D-B3-2
    rule_o = o1 if (o2 is not None and o1 == o2) else "ambiguous"
    return first, rule_e, rule_o


def row_for(run_id, sensor, fault_name, inject, res):
    row = {f: "" for f in FIELDS}
    row.update({"run_id": run_id, "sensor": sensor, "fault": fault_name,
                "injection": inject, "b3_detected": res is not None,
                "b3_ruleE_correct": False, "b3_ruleO_correct": False})
    if res is not None:
        first, e, o = res
        row.update({"b3_first_scan": first,
                    "b3_delay": (first - inject) if inject else "",
                    "b3_ruleE": e, "b3_ruleO": o,
                    "b3_ruleE_correct": e == sensor,
                    "b3_ruleO_correct": o == sensor})
    return row


def main():
    rows = []
    for sensor in SENSORS:
        for fault in FAULTS:
            for inject in INJECTIONS:
                ev = simulate(fault, sensor, inject)
                rows.append(row_for(f"S{sensor}_{FAULT_NAME[fault]}_inj{inject}",
                                    sensor, FAULT_NAME[fault], inject, b3(ev)))
    base_res = b3(simulate(0, 1, 0))
    base = row_for("baseline_F0", 0, "none", 0, base_res)

    with open("b3_results.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerow(base)
        writer.writerows(rows)

    det = [r for r in rows if r["b3_detected"]]
    n = len(rows)
    immediate = sum(1 for r in det if r["b3_delay"] == 0)
    amb_e = sum(1 for r in det if r["b3_ruleE"] == "ambiguous")
    amb_o = sum(1 for r in det if r["b3_ruleO"] == "ambiguous")
    print("B3 combined diagnosis, 120 scenarios")
    print("=" * 70)
    print(f"Detected: {len(det)} of {n}   (first alarm at injection, delay 0: {immediate})")
    print(f"Rule-E correct among detected: {sum(r['b3_ruleE_correct'] for r in det)} of {len(det)}"
          f"   (ambiguous, counted as wrong: {amb_e})")
    print(f"Rule-O correct among detected: {sum(r['b3_ruleO_correct'] for r in det)} of {len(det)}"
          f"   (ambiguous, counted as wrong: {amb_o})")
    print("-" * 70)
    print(f"Baseline F0 over 3000 scans: B3 alarm {'none' if base_res is None else 'RAISED'}")
    print("=" * 70)
    print(f"Written: b3_results.csv ({n + 1} rows: 1 baseline + {n} scenarios)")


if __name__ == "__main__":
    main()