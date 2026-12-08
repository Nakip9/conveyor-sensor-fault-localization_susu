"""
methods.py
Injection-time sweep for diagnosis methods B1 and B2
(decisions_log D-PLANT-8 and D-LOG-2; diagnosis_methods_spec.md sections 4 and 11).
Uses the verified plant mirror (mirror.py) in the same folder.
Step 1: self-test that this code reproduces the verified first alarms.
Step 2: the 120-scenario sweep (sensors 1-3, stuck-ON and stuck-OFF, injection 25 to 500 in steps of 25),
        each run for 3000 scans, through B1 and B2. Writes sweep_results.csv.
Standard library only.
Run with:  python methods.py
"""

import csv
from mirror import Plant

SCANS = 3000
INJECTIONS = list(range(25, 501, 25))     # 20 values
SENSORS = (1, 2, 3)
FAULTS = (1, 2)                           # 1 = stuck-ON, 2 = stuck-OFF
FAULT_NAME = {0: "none", 1: "stuck-ON", 2: "stuck-OFF"}

E = [("R", 1), ("F", 1), ("R", 2), ("F", 2), ("R", 3), ("F", 3)]
ON_NOM, GAP_NOM, GAP31_NOM = 50, 200, 51

# Verified results (diagnosis_methods_spec.md sections 10 and 11.8): label, fault, sensor,
# injection, expected B1 first alarm scan, expected B2 first alarm scan (None = no alarm).
VERIFIED = [
    ("run01b", 0, 1, 0,   None, None),
    ("run02",  1, 1, 300, 300,  351),
    ("run03",  2, 1, 300, 751,  552),
    ("run04a", 1, 2, 300, 450,  301),
    ("run04",  1, 2, 150, 450,  150),
    ("run05",  2, 2, 275, 951,  275),
    ("run06",  1, 3, 350, 551,  350),
    ("run07",  2, 3, 475, 1052, 475),
]


def simulate(fault, sensor, inject, scans=None):
    """Same plant and injection as mirror.py. Returns [(scan, edges, real_state_of_sensor)].
    scans: number of scans to run (default SCANS = 3000). Replaces the old global-override hack (D-REPRO-3)."""
    if scans is None:
        scans = SCANS
    plant = Plant()
    prev = {1: False, 2: False, 3: False}
    out = []
    for g in range(1, scans + 1):
        healthy = plant.call()
        obs = dict(healthy)
        if fault > 0 and g >= inject:
            obs[sensor] = (fault == 1)
        ed = []
        for s in (1, 2, 3):
            if obs[s] and not prev[s]:
                ed.append(("R", s))
            if prev[s] and not obs[s]:
                ed.append(("F", s))
            prev[s] = obs[s]
        out.append((g, ed, healthy[sensor]))
    return out


def b1_alarms(events):
    """
    B1, spec section 4 (D-B1-2: E-order within a scan; D-B1-3: first alarm used).
    events: list of (scan, edges, real_state). Returns (scan, text, rule_E, rule_O) per alarm, in order.
    """
    k = 0
    alarms = []
    for g, ed, _ in events:
        for e in sorted(ed, key=E.index):
            if e == E[k]:
                k = (k + 1) % 6
            else:
                exp = E[k]
                alarms.append((g, f"expected {exp[0]}{exp[1]} observed {e[0]}{e[1]}", exp[1], e[1]))
                k = 1 if e == E[0] else 0
    return alarms


def b2_alarms(events):
    """
    B2, spec section 11 (tol = 0; D-B2-1 to D-B2-7).
    events: list of (scan, edges, real_state). Returns (scan, text, rule_E, rule_O) per alarm, in order.
    """
    alarms = []
    on_start = {1: None, 2: None, 3: None}
    gap12 = gap23 = gap31 = None
    for g, ed, _ in events:
        # 1. Timeouts due at this scan are evaluated first (D-B2-5).
        for s in (1, 2, 3):
            if on_start[s] is not None and g == on_start[s] + ON_NOM + 1:
                alarms.append((g, f"ON_LONG_S{s}", s, s))
                on_start[s] = None
        if gap12 is not None and g == gap12 + GAP_NOM + 1:
            alarms.append((g, "MISSING_R2", 2, None))
            gap12 = None
        if gap23 is not None and g == gap23 + GAP_NOM + 1:
            alarms.append((g, "MISSING_R3", 3, None))
            gap23 = None
        if gap31 is not None and g == gap31 + GAP31_NOM + 1:
            alarms.append((g, "MISSING_R1", 1, None))
            gap31 = None
        # 2. This scan's edges, in E-order (D-B2-5). Each checks its timer, then restarts its own.
        for kind, s in sorted(ed, key=E.index):
            if kind == "R":
                if s == 1:
                    if gap31 is not None:
                        if g - gap31 != GAP31_NOM:
                            alarms.append((g, "GAP31", 3, 1))
                        gap31 = None
                    on_start[1] = g
                    gap12 = g
                elif s == 2:
                    if gap12 is not None:
                        if g - gap12 != GAP_NOM:
                            alarms.append((g, "GAP12", 1, 2))
                        gap12 = None
                    on_start[2] = g
                    gap23 = g
                else:
                    if gap23 is not None:
                        if g - gap23 != GAP_NOM:
                            alarms.append((g, "GAP23", 2, 3))
                        gap23 = None
                    on_start[3] = g
            else:
                if on_start[s] is not None:
                    if g - on_start[s] < ON_NOM:
                        alarms.append((g, f"ON_SHORT_S{s}", s, s))
                    on_start[s] = None
                if s == 3:
                    gap31 = g
    return alarms


def method_cols(prefix, alarms, sensor, inject):
    """Columns for one method, based on the first alarm only (D-B1-3, D-B2-4)."""
    cols = {f"{prefix}_total_alarms": len(alarms)}
    if not alarms:
        cols.update({f"{prefix}_first_scan": "", f"{prefix}_first_kind": "",
                     f"{prefix}_ruleE": "", f"{prefix}_ruleO": "", f"{prefix}_delay": "",
                     f"{prefix}_ruleE_correct": False, f"{prefix}_ruleO_correct": False})
        return cols
    g, text, rE, rO = alarms[0]
    cols.update({
        f"{prefix}_first_scan": g,
        f"{prefix}_first_kind": text,
        f"{prefix}_ruleE": rE,
        f"{prefix}_ruleO": "" if rO is None else rO,
        f"{prefix}_delay": "" if inject == 0 else g - inject,
        f"{prefix}_ruleE_correct": rE == sensor,
        f"{prefix}_ruleO_correct": rO is not None and rO == sensor,
    })
    return cols


def self_test():
    print("Step 1. Self-test: this code reproduces the verified first alarms")
    print("=" * 76)
    fails = 0
    for label, fault, sensor, inject, b1_exp, b2_exp in VERIFIED:
        ev = simulate(fault, sensor, inject)
        b1 = b1_alarms(ev)
        b2 = b2_alarms(ev)
        g1 = b1[0][0] if b1 else None
        g2 = b2[0][0] if b2 else None
        ok = (g1 == b1_exp and g2 == b2_exp)
        if not ok:
            fails += 1
        print(f"{'PASS' if ok else 'FAIL'}  {label:<8} "
              f"B1 first {str(g1):<6} (expected {str(b1_exp):<6}) "
              f"B2 first {str(g2):<6} (expected {str(b2_exp):<6})")
    print("=" * 76)
    print(f"Self-test failures: {fails}")
    return fails


def sweep():
    rows = []
    for sensor in SENSORS:
        for fault in FAULTS:
            for inject in INJECTIONS:
                ev = simulate(fault, sensor, inject)
                _, edges_at_inj, real_at_inj = ev[inject - 1]
                _, _, prev_real = ev[inject - 2]   # healthy state of the sensor in the scan before injection
                art = "none"
                for kind, s in edges_at_inj:
                    if s == sensor:
                        art = kind
                if fault == 1 and not prev_real:
                    expected_art = "R"
                elif fault == 2 and prev_real:
                    expected_art = "F"
                else:
                    expected_art = "none"
                row = {
                    "run_id": f"S{sensor}_{FAULT_NAME[fault]}_inj{inject}",
                    "sensor": sensor,
                    "fault": FAULT_NAME[fault],
                    "injection": inject,
                    "real_state_before_injection": prev_real,
                    "real_state_at_injection": real_at_inj,
                    "artifact_at_injection": art,
                    "expected_artifact": expected_art,
                    "artifact_matches_expectation": art == expected_art,
                }
                row.update(method_cols("b1", b1_alarms(ev), sensor, inject))
                row.update(method_cols("b2", b2_alarms(ev), sensor, inject))
                rows.append(row)
    return rows

def baseline():
    ev = simulate(0, 1, 0)
    row = {
        "run_id": "baseline_F0", "sensor": 0, "fault": "none", "injection": 0,
        "real_state_before_injection": "", "real_state_at_injection": "",
        "artifact_at_injection": "", "expected_artifact": "",
        "artifact_matches_expectation": "",
    }
    row.update(method_cols("b1", b1_alarms(ev), 0, 0))
    row.update(method_cols("b2", b2_alarms(ev), 0, 0))
    return row
def main():
    fails = self_test()
    if fails:
        print("STOP. Send this output before using the sweep. No sweep file was written.")
        return

    print()
    print("Step 2. Sweep: 120 scenarios through B1 and B2")
    rows = sweep()
    base = baseline()
    all_rows = [base] + rows

    fields = list(all_rows[0].keys())
    with open("sweep_results.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(all_rows)

    n = len(rows)
    det1_list = [r for r in rows if r["b1_total_alarms"] > 0]
    det2_list = [r for r in rows if r["b2_total_alarms"] > 0]
    d1 = len(det1_list)
    d2 = len(det2_list)
    immediate1 = sum(1 for r in det1_list if r["b1_delay"] == 0)
    immediate2 = sum(1 for r in det2_list if r["b2_delay"] == 0)
    art_ok = sum(1 for r in rows if r["artifact_matches_expectation"])

    print("=" * 76)
    print(f"Scenarios: {n}   (3 sensors x 2 faults x 20 injection cycles)")
    print(f"Artifact at injection matches the rule: {art_ok} of {n}")
    print()
    print(f"B1  detected: {d1} of {n}   (first alarm at injection, delay 0: {immediate1})")
    print(f"    Rule-E correct among detected: {sum(r['b1_ruleE_correct'] for r in det1_list)} of {d1}")
    print(f"    Rule-O correct among detected: {sum(r['b1_ruleO_correct'] for r in det1_list)} of {d1}")
    print()
    print(f"B2  detected: {d2} of {n}   (first alarm at injection, delay 0: {immediate2})")
    print(f"    Rule-E correct among detected: {sum(r['b2_ruleE_correct'] for r in det2_list)} of {d2}")
    print(f"    Rule-O correct among detected: {sum(r['b2_ruleO_correct'] for r in det2_list)} of {d2}")
    print()
    print(f"Baseline F0 over {SCANS} scans: B1 alarms {base['b1_total_alarms']}, "
          f"B2 alarms {base['b2_total_alarms']}")
    print("=" * 76)
    print(f"Written: sweep_results.csv ({len(all_rows)} rows: 1 baseline + {n} scenarios)")


if __name__ == "__main__":
    main()