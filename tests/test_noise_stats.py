import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

import noise_run as nr   # noqa: E402


def test_wilson_known_values():
    lo, hi = nr.wilson(0, 10000)
    assert lo == 0.0 and abs(hi - 0.000384) < 5e-6          # about 0.38 per 1000 products
    lo, hi = nr.wilson(50, 100)
    assert abs(lo - 0.4038) < 1e-3 and abs(hi - 0.5962) < 1e-3


def test_mcnemar_order_and_p():
    a = [True] * 10 + [False] * 2
    b = [False] * 10 + [True] * 2
    a_only, b_only, p = nr.mcnemar_exact(a, b)
    assert (a_only, b_only) == (10, 2)
    assert abs(p - 0.03857421875) < 1e-9                       # 2 * P(Binom(12, .5) <= 2)
    assert nr.mcnemar_exact([True, False], [True, False]) == (0, 0, 1.0)


def test_decide_flags_the_right_direction():
    n = 300
    res = {("B0", 0, 1): {"correct": np.ones(n, bool)}, ("B1", None, 1): {"correct": np.arange(n) % 3 == 0},
           ("B2", 0, 1): {"correct": np.arange(n) % 2 == 0}}
    h = [{"algo": a, "tau": t, "fa_per_1000": 0.0, "wilson_hi_per_1000": 0.4} for a in ("B0", "B2") for t in nr.TAUS]
    f = [{"algo": "B0", "tau": t, "level": "stuck-ON", "correct_rate": 1.0} for t in nr.TAUS]
    d = nr.decide(h, f, h, f, res)
    assert d["branch"] == 1 and not d["mcnemar_stuck_ON"]["B1"]["b0_significantly_worse"]
    assert d["mcnemar_stuck_ON"]["B1"]["b0_significantly_better"]
