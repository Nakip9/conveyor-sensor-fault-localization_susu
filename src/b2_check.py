"""
b2_check.py
Timer-based diagnosis B2, as specified in diagnosis_methods_spec.md, section 11 (revision 8).
Runs on the verified mirror (mirror.py) and prints the first alarms of each recorded run,
with the Rule-E and Rule-O suspects. Stage P3 (B2 verification). Standard library only.
Run with:  python b2_check.py
"""

from mirror import Plant

E = [("R", 1), ("F", 1), ("R", 2), ("F", 2), ("R", 3), ("F", 3)]

ON_NOM = 50        # healthy ON duration, scans (tol = 0, D-B2-1)
GAP_NOM = 200      # healthy R1->R2 and R2->R3 gap, scans
GAP31_NOM = 51     # healthy F3->next R1 gap, scans (501 - 500 + 50), D-B2-6
SCANS = 3000


def edges_by_scan(fault, sensor, inject, scans):
    """Same plant and injection as mirror.py. Yields (scan, [edges])."""
    plant = Plant()
    prev = {1: False, 2: False, 3: False}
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
        yield g, ed


def b2_alarms(events):
    """
    Returns a list of (scan, kind, rule_E_sensor, rule_O_sensor) in the order raised.
    Implements diagnosis_methods_spec.md, section 11, revision 8.
    """
    alarms = []
    on_start = {1: None, 2: None, 3: None}   # scan of most recent R_s; None = timer off
    gap12 = None                              # started by R1
    gap23 = None                              # started by R2
    gap31 = None                              # started by F3

    for g, ed in events:
        # Step 1: timeouts due at this scan are evaluated first (D-B2-5).
        for s in (1, 2, 3):
            if on_start[s] is not None and g == on_start[s] + ON_NOM + 1:
                alarms.append((g, "ON_LONG", s, s))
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

        # Step 2: this scan's edges, in the order of E (D-B2-5).
        for e in sorted(ed, key=E.index):
            kind, s = e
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
                else:  # s == 3
                    if gap23 is not None:
                        if g - gap23 != GAP_NOM:
                            alarms.append((g, "GAP23", 2, 3))
                        gap23 = None
                    on_start[3] = g
            else:  # falling edge
                if on_start[s] is not None:
                    if g - on_start[s] < ON_NOM:
                        alarms.append((g, "ON_SHORT", s, s))
                    on_start[s] = None
                if s == 3:
                    gap31 = g
    return alarms


CHECKS = [
    ("run01b", 0, 1, 0),
    ("run02", 1, 1, 300),
    ("run03", 2, 1, 300),
    ("run04a", 1, 2, 300),
    ("run04", 1, 2, 150),
    ("run05", 2, 2, 275),
    ("run06", 1, 3, 350),
    ("run07", 2, 3, 475),
]


def suspect(s):
    return "none" if s is None else f"S{s}"


def main():
    print("B2 timer-based check (spec section 11, revision 8), tol = 0")
    print("=" * 74)
    baseline_alarms = None
    for label, fault, sensor, inject in CHECKS:
        alarms = b2_alarms(edges_by_scan(fault, sensor, inject, SCANS))
        if label == "run01b":
            baseline_alarms = len(alarms)
        print(f"{label}  fault {fault}, sensor S{sensor}, injection {inject}")
        if not alarms:
            print("   no alarms")
        for idx, (g, kind, e_s, o_s) in enumerate(alarms[:3]):
            tag = "FIRST" if idx == 0 else "later"
            delay = "-" if inject == 0 else str(g - inject)
            print(f"   {tag:<5} scan {g:<5} {kind:<11} "
                  f"Rule-E S{e_s}  Rule-O {suspect(o_s):<4}  delay {delay}")
    print("=" * 74)
    print(f"Baseline run01b false alarms over {SCANS} scans: {baseline_alarms}")


if __name__ == "__main__":
    main()