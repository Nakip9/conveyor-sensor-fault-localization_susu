"""
noise_model.py
Noise model and tolerance-enabled diagnosis algorithms (decisions D-NOISE-1, D-NOISE-2, D-NOISE-6 in docs/decisions_log.md).
Python mirror only; the CODESYS verification covers the ideal model.

Contents
  generate_intervals / run_edges   noisy plant -> observed signals -> edge list   (D-NOISE-6 a-e)
  b1_events, b2_events             fast event-driven B1 and B2 (B2 with tau and G_max)
  b0_from_b2                       B0 = B2 without GAP alarms
  b2_scan_reference                scan-by-scan reference of B2 with tau and G_max (used by the tests only)
Edge format: (scan, kind, sensor) with kind "R" or "F"; alarms: (scan, text, rule_E).
Needs numpy. Standard library otherwise.
"""

import numpy as np

SENSOR_POS = {1: 100.0, 2: 500.0, 3: 900.0}
PRODUCT_MM, LENGTH_MM = 100.0, 1000.0
ON_NOM, GAP_NOM, GAP31_NOM = 50, 200, 51
E_ORDER = [("R", 1), ("F", 1), ("R", 2), ("F", 2), ("R", 3), ("F", 3)]
E_INDEX = {e: i for i, e in enumerate(E_ORDER)}
INF = 10 ** 9


# ---------------------------------------------------------------- plant with noise (D-NOISE-6 a-d)

def generate_intervals(rng, n_products, sigma_j=0.0, sigma_v=0.0, d=0, G=0):
    """
    Returns (intervals, T0) where intervals[k] = list of (rise_scan, fall_scan) of the OBSERVED healthy signal of
    sensor k (ON for rise <= g < fall) and T0 = array of product start offsets (scan of d=0), length n_products + 1.
    """
    n = n_products
    v = np.maximum(0.5, 1.0 + sigma_v * rng.standard_normal(n)) if sigma_v > 0 else np.ones(n)
    last_active = np.floor(LENGTH_MM / (2.0 * v)).astype(np.int64)
    period = last_active + 1                                    # active scans + one reset scan
    gaps = rng.integers(0, G + 1, n) if G > 0 else np.zeros(n, dtype=np.int64)
    T0 = np.zeros(n + 1, dtype=np.int64)
    T0[1:] = np.cumsum(period + gaps)
    delays = rng.integers(0, d + 1, 3) if d > 0 else np.zeros(3, dtype=np.int64)
    intervals = {}
    for k in (1, 2, 3):
        p = SENSOR_POS[k]
        start = np.ceil(p / (2.0 * v)).astype(np.int64)
        end = np.ceil((p + PRODUCT_MM) / (2.0 * v)).astype(np.int64)
        r = T0[:n] + start
        f = T0[:n] + end
        if sigma_j > 0:
            r = np.maximum(r + np.rint(sigma_j * rng.standard_normal(n)).astype(np.int64), 1)
            f = np.maximum(f + np.rint(sigma_j * rng.standard_normal(n)).astype(np.int64), r + 1)
        r = r + delays[k - 1]
        f = f + delays[k - 1]
        intervals[k] = list(zip(r.tolist(), f.tolist()))
    return intervals, T0


def apply_fault(intervals_k, sensor_level, t_f):
    """Observed intervals of the faulty sensor (stuck-ON = level 1, stuck-OFF = level 2) from scan t_f on."""
    out = []
    for r, f in intervals_k:
        if r >= t_f:
            break
        out.append((r, min(f, t_f)))
    if sensor_level == 1:
        if out and out[-1][1] == t_f:
            out[-1] = (out[-1][0], INF)
        else:
            out.append((t_f, INF))
    return out


def edges_from_intervals(intervals, faulty=None, level=0, t_f=0, until=INF):
    """Edge list sorted by scan and then by E order (D-B1-2, D-B2-5). Edges after `until` are dropped."""
    edges = []
    for k in (1, 2, 3):
        iv = apply_fault(intervals[k], level, t_f) if (faulty == k and level) else intervals[k]
        for r, f in iv:
            if r > until:
                break
            edges.append((r, "R", k))
            if f < INF and f <= until:
                edges.append((f, "F", k))
    edges.sort(key=lambda e: (e[0], E_INDEX[(e[1], e[2])]))
    return edges


# ---------------------------------------------------------------- B1 (no timers)

def b1_events(edges, first_only=False):
    k = 0
    alarms = []
    for g, kind, s in edges:
        e = (kind, s)
        if e == E_ORDER[k]:
            k = (k + 1) % 6
        else:
            exp = E_ORDER[k]
            alarms.append((g, f"expected {exp[0]}{exp[1]} observed {kind}{s}", exp[1]))
            if first_only:
                return alarms
            k = 1 if e == E_ORDER[0] else 0
    return alarms


# ---------------------------------------------------------------- B2 with tau and G_max, event-driven

def b2_events(edges, tau=0, gmax=0, end_scan=INF, first_only=False):
    """
    Same logic as methods.b2_alarms with the tolerance rules of D-NOISE-6 (g). Timeouts due at or before the scan of an
    edge are fired first, in (due scan, order) order, then the edges of that scan in E order.
    """
    alarms = []
    on_start = {1: None, 2: None, 3: None}
    gap12 = gap23 = gap31 = None
    on_off = ON_NOM + tau + 1
    miss = GAP_NOM + tau + 1
    miss1 = GAP31_NOM + tau + gmax + 1

    def pending():
        p = []
        for s in (1, 2, 3):
            if on_start[s] is not None:
                p.append((on_start[s] + on_off, s - 1, f"ON_LONG_S{s}", s))
        if gap12 is not None:
            p.append((gap12 + miss, 3, "MISSING_R2", 2))
        if gap23 is not None:
            p.append((gap23 + miss, 4, "MISSING_R3", 3))
        if gap31 is not None:
            p.append((gap31 + miss1, 5, "MISSING_R1", 1))
        return p

    def fire(upto):
        nonlocal gap12, gap23, gap31
        while True:
            p = [x for x in pending() if x[0] <= upto]
            if not p:
                return False
            due, _, text, s = min(p)
            alarms.append((due, text, s))
            if text.startswith("ON_LONG"):
                on_start[s] = None
            elif text == "MISSING_R2":
                gap12 = None
            elif text == "MISSING_R3":
                gap23 = None
            else:
                gap31 = None
            if first_only:
                return True

    for g, kind, s in edges:
        if g > end_scan:
            break
        if fire(g) and first_only:
            return alarms
        if kind == "R":
            if s == 1:
                if gap31 is not None:
                    e = g - gap31
                    if e < GAP31_NOM - tau or e > GAP31_NOM + tau + gmax:
                        alarms.append((g, "GAP31", 1))
                    gap31 = None
                on_start[1] = g
                gap12 = g
            elif s == 2:
                if gap12 is not None:
                    if abs(g - gap12 - GAP_NOM) > tau:
                        alarms.append((g, "GAP12", 2))
                    gap12 = None
                on_start[2] = g
                gap23 = g
            else:
                if gap23 is not None:
                    if abs(g - gap23 - GAP_NOM) > tau:
                        alarms.append((g, "GAP23", 3))
                    gap23 = None
                on_start[3] = g
        else:
            if on_start[s] is not None:
                if g - on_start[s] < ON_NOM - tau:
                    alarms.append((g, f"ON_SHORT_S{s}", s))
                on_start[s] = None
            if s == 3:
                gap31 = g
        if first_only and alarms:
            return alarms
    fire(end_scan)
    return alarms


# Rule E sensor of the two-sensor alarms (as in methods.b2_alarms): GAP12 -> 1, GAP23 -> 2, GAP31 -> 3.
GAP_E = {"GAP12": 1, "GAP23": 2, "GAP31": 3}


def b2_rule_e(alarm):
    g, text, s = alarm
    return GAP_E.get(text, s)


def b0_from_b2(alarms):
    """B0 (D-B0-1): the B2 alarms that involve one sensor only."""
    return [a for a in alarms if not a[1].startswith("GAP")]


# ---------------------------------------------------------------- scan-by-scan reference (tests only)

def b2_scan_reference(edges, scans, tau=0, gmax=0):
    """methods.b2_alarms with parameters tau and G_max, evaluated scan by scan over scans 1..scans."""
    by_scan = {}
    for g, kind, s in edges:
        by_scan.setdefault(g, []).append((kind, s))
    alarms = []
    on_start = {1: None, 2: None, 3: None}
    gap12 = gap23 = gap31 = None
    for g in range(1, scans + 1):
        for s in (1, 2, 3):
            if on_start[s] is not None and g == on_start[s] + ON_NOM + tau + 1:
                alarms.append((g, f"ON_LONG_S{s}", s))
                on_start[s] = None
        if gap12 is not None and g == gap12 + GAP_NOM + tau + 1:
            alarms.append((g, "MISSING_R2", 2))
            gap12 = None
        if gap23 is not None and g == gap23 + GAP_NOM + tau + 1:
            alarms.append((g, "MISSING_R3", 3))
            gap23 = None
        if gap31 is not None and g == gap31 + GAP31_NOM + tau + gmax + 1:
            alarms.append((g, "MISSING_R1", 1))
            gap31 = None
        for kind, s in sorted(by_scan.get(g, []), key=lambda e: E_INDEX[e]):
            if kind == "R":
                if s == 1:
                    if gap31 is not None:
                        e = g - gap31
                        if e < GAP31_NOM - tau or e > GAP31_NOM + tau + gmax:
                            alarms.append((g, "GAP31", 1))
                        gap31 = None
                    on_start[1] = g
                    gap12 = g
                elif s == 2:
                    if gap12 is not None:
                        if abs(g - gap12 - GAP_NOM) > tau:
                            alarms.append((g, "GAP12", 2))
                        gap12 = None
                    on_start[2] = g
                    gap23 = g
                else:
                    if gap23 is not None:
                        if abs(g - gap23 - GAP_NOM) > tau:
                            alarms.append((g, "GAP23", 3))
                        gap23 = None
                    on_start[3] = g
            else:
                if on_start[s] is not None:
                    if g - on_start[s] < ON_NOM - tau:
                        alarms.append((g, f"ON_SHORT_S{s}", s))
                    on_start[s] = None
                if s == 3:
                    gap31 = g
    return alarms
