"""
b1_check.py
Applies the B1 sequence-based rule (decisions_log D-B1-1, D-B1-2, D-B1-3)
to the verified Python mirror and compares the first alarm of each
recorded run with the predictions in diagnosis_methods_spec.md, section 10.
Stage P3 (B1 verification). Needs mirror.py in the same folder.
Run with:  python b1_check.py
"""

from mirror import Plant

# Expected healthy sequence per product (diagnosis_methods_spec.md, section 2).
E = [("R", 1), ("F", 1), ("R", 2), ("F", 2), ("R", 3), ("F", 3)]

SCANS = 3000   # long enough to cover the latest predicted alarm (scan 1052)


def edge_events(fault, sensor, inject, scans):
    """Yields (scan, [edges]) using the same plant and injection as mirror.py."""
    plant = Plant()
    prev = {1: False, 2: False, 3: False}
    for g in range(1, scans + 1):
        healthy = plant.call()
        obs = dict(healthy)
        if fault > 0 and g >= inject:
            obs[sensor] = (fault == 1)
        edges = []
        for s in (1, 2, 3):
            if obs[s] and not prev[s]:
                edges.append(("R", s))
            if prev[s] and not obs[s]:
                edges.append(("F", s))
            prev[s] = obs[s]
        yield g, edges


def b1_first_alarm(events):
    """
    Returns (scan, expected_edge, observed_edge) for the first alarm,
    or None if no alarm occurs. Implements section 4 of the spec.
    """
    k = 0
    for g, edges in events:
        for e in sorted(edges, key=E.index):   # D-B1-2: E-order within a scan
            if e == E[k]:
                k = (k + 1) % 6
            else:
                expected = E[k]
                k = 0
                if e == E[0]:                  # re-sync: compare once more with E[0]
                    k = 1
                return (g, expected, e)        # D-B1-3: first alarm only
    return None


# Predictions from diagnosis_methods_spec.md, section 10 (revision 3).
# Fields: label, fault, sensor, injection, first alarm scan,
#         expected edge, observed edge, Rule-E sensor, Rule-O sensor
PREDICTED = [
    ("run01b", 0, 1, 0,   None, None,    None,    None, None),
    ("run02",  1, 1, 300, 300,  ("F", 2), ("R", 1), 2, 1),
    ("run03",  2, 1, 300, 751,  ("R", 1), ("R", 2), 1, 2),
    ("run04a", 1, 2, 300, 450,  ("F", 2), ("R", 3), 2, 3),
    ("run04",  1, 2, 150, 450,  ("F", 2), ("R", 3), 2, 3),
    ("run05",  2, 2, 275, 951,  ("R", 2), ("R", 3), 2, 3),
    ("run06",  1, 3, 350, 551,  ("F", 3), ("R", 1), 3, 1),
    ("run07",  2, 3, 475, 1052, ("R", 3), ("R", 1), 3, 1),
]


def main():
    print("B1 first-alarm check against the predictions in spec section 10")
    print("=" * 70)
    failures = 0
    for label, fault, sensor, inject, p_scan, p_exp, p_obs, p_rE, p_rO in PREDICTED:
        result = b1_first_alarm(edge_events(fault, sensor, inject, SCANS))
        if result is None:
            got_scan = None
            got_exp = got_obs = got_rE = got_rO = None
        else:
            got_scan, got_exp, got_obs = result
            got_rE = got_exp[1]     # Rule-E: sensor of the expected edge
            got_rO = got_obs[1]     # Rule-O: sensor of the observed edge
        delay = None if got_scan is None or inject == 0 else got_scan - inject
        ok = (got_scan == p_scan and got_exp == p_exp and got_obs == p_obs
              and got_rE == p_rE and got_rO == p_rO)
        if not ok:
            failures += 1
        flag = "PASS" if ok else "FAIL"
        print(f"{flag}  {label:<8} first alarm scan {str(got_scan):<6} "
              f"(predicted {str(p_scan):<6}) delay {str(delay)}")
        if got_scan is not None:
            print(f"        expected {got_exp}  observed {got_obs}  "
                  f"Rule-E S{got_rE}  Rule-O S{got_rO}")
    print("=" * 70)
    print(f"Runs checked: {len(PREDICTED)}, failures: {failures}")


if __name__ == "__main__":
    main()