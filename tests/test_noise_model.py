"""Acceptance tests for the noise model and the tolerance-enabled algorithms (D-NOISE-1, D-NOISE-6)."""

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

import methods                                                     # noqa: E402
from b0 import b0_alarms                                           # noqa: E402
import noise_model as nm                                           # noqa: E402


def ideal_edges(fault, sensor, inject, scans=3000):
    ev = methods.simulate(fault, sensor, inject, scans=scans)
    return [(g, kind, s) for g, ed, _ in ev for kind, s in sorted(ed, key=methods.E.index)]


def model_edges(fault, sensor, inject, scans=3000):
    iv, _ = nm.generate_intervals(np.random.default_rng(1), 8)
    return nm.edges_from_intervals(iv, faulty=sensor if fault else None, level=fault, t_f=inject, until=scans)


def test_ideal_noise_model_reproduces_the_mirror_edges():
    for sensor in (1, 2, 3):
        for fault in (0, 1, 2):
            for inj in (2, 49, 50, 99, 100, 250, 300, 301, 450, 499, 501, 777):
                assert model_edges(fault, sensor, inj) == ideal_edges(fault, sensor, inj), (sensor, fault, inj)


def test_acceptance_tau0_gmax0_equals_baseline_alarms():
    """D-NOISE-1: with tau = 0 and no noise all baseline alarms are unchanged."""
    for sensor in (1, 2, 3):
        for fault in (0, 1, 2):
            for inj in range(25, 501, 25):
                ev = methods.simulate(fault, sensor, inj)
                edges = ideal_edges(fault, sensor, inj)
                base1 = [(a[0], a[1], a[2]) for a in methods.b1_alarms(ev)]
                base2 = methods.b2_alarms(ev)
                assert nm.b1_events(edges) == base1
                got2 = nm.b2_events(edges, 0, 0, end_scan=3000)
                assert [(a[0], a[1], a[2]) for a in got2] == [(a[0], a[1], a[3] if a[1].startswith("GAP") else a[2]) for a in base2]
                assert [nm.b2_rule_e(a) for a in got2] == [a[2] for a in base2]
                got0 = nm.b0_from_b2(got2)
                assert [(a[0], a[1]) for a in got0] == [(a[0], a[1]) for a in b0_alarms(ev)]
                if inj == 300 and fault == 0:
                    assert got2 == [] and nm.b1_events(edges) == []


def test_event_driven_equals_scan_reference_on_noisy_streams():
    rng = np.random.default_rng(7)
    cfgs = [(0.5, 0.0, 0, 0), (1.0, 0.01, 1, 10), (2.0, 0.03, 3, 50), (4.0, 0.0, 0, 0), (0.0, 0.03, 0, 0)]
    for sj, sv, d, G in cfgs:
        for tau in (0, 1, 3, 8, 20):
            iv, T0 = nm.generate_intervals(rng, 40, sj, sv, d, G)
            end = int(T0[-1] // 2)
            for sensor, level, tf in ((None, 0, 0), (1, 1, 1500), (2, 2, 1700), (3, 1, 2100), (1, 2, 1200)):
                edges = nm.edges_from_intervals(iv, faulty=sensor, level=level, t_f=tf, until=end)
                ref = nm.b2_scan_reference(edges, end, tau, G)
                fast = nm.b2_events(edges, tau, G, end_scan=end)
                assert fast == ref, (sj, sv, d, G, tau, sensor, level)
                first = nm.b2_events(edges, tau, G, end_scan=end, first_only=True)
                assert first == ref[:1]


def test_intervals_never_overlap_and_are_ordered():
    rng = np.random.default_rng(3)
    for sj, sv, d, G in [(4.0, 0.03, 3, 50), (0.0, 0.0, 0, 0), (2.0, 0.0, 3, 0)]:
        iv, _ = nm.generate_intervals(rng, 500, sj, sv, d, G)
        for k in (1, 2, 3):
            for (r1, f1), (r2, f2) in zip(iv[k], iv[k][1:]):
                assert r1 < f1 <= r2 < f2


def test_healthy_ideal_period_is_501():
    iv, T0 = nm.generate_intervals(np.random.default_rng(0), 5)
    assert list(np.diff(T0)) == [501] * 5
    assert iv[1][0] == (50, 100) and iv[2][0] == (250, 300) and iv[3][0] == (450, 500)
