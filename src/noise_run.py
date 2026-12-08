"""
noise_run.py
Noise study (decisions D-NOISE-1..8, docs/decisions_log.md section 12; configurations, seeds and sizes in protocol/seeds.json).
For every configuration the runs are generated once per data set (TUNING and TEST) and all tau values are evaluated on the same runs.

Outputs (results/):  noise_healthy.csv, noise_faulty.csv, noise_tau_selection.csv, noise_decision.json,
                     fig_noise_false_alarms.png, fig_noise_isolation.png
Needs numpy and matplotlib. Run from the repository root:  python src/noise_run.py          (full, about 10 minutes; --max-seconds=240 makes it resumable in steps)
                                                           python src/noise_run.py --quick  (about 1/20 size, writes to a temp folder)
"""

import csv
import json
import math
import sys
import tempfile
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import noise_model as nm   # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
PROTOCOL = json.loads((ROOT / "protocol" / "seeds.json").read_text(encoding="utf-8"))
TAUS = PROTOCOL["tau_grid"]
FA_MAX = PROTOCOL["FA_max_per_1000_products"]
ALGOS = ("B0", "B1", "B2")
LEVEL_NAME = {1: "stuck-ON", 2: "stuck-OFF"}
REALISTIC = "11"


# ------------------------------------------------------------------ statistics

def wilson(k, n, z=1.959964):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0.0, centre - half), min(1.0, centre + half))


def mcnemar_exact(a_correct, b_correct):
    """Exact two-sided McNemar test on paired boolean arrays. Returns (a_only, b_only, p): the number of pairs in which
    only a is correct, the number in which only b is correct, and the exact two-sided p value."""
    a, b = np.asarray(a_correct, bool), np.asarray(b_correct, bool)
    a_only = int(np.sum(a & ~b))
    b_only = int(np.sum(~a & b))
    n = a_only + b_only
    if n == 0:
        return a_only, b_only, 1.0
    k = min(a_only, b_only)
    tail = sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return a_only, b_only, min(1.0, 2 * tail)


def median_ci(vals, rng, resamples):
    vals = np.asarray(vals, dtype=float)
    if len(vals) == 0:
        return (float("nan"),) * 3
    meds = []
    chunk = max(1, int(2_000_000 // len(vals)))
    done = 0
    while done < resamples:
        m = min(chunk, resamples - done)
        idx = rng.integers(0, len(vals), (m, len(vals)))
        meds.append(np.median(vals[idx], axis=1))
        done += m
    meds = np.concatenate(meds)
    return (float(np.median(vals)), float(np.percentile(meds, 2.5)), float(np.percentile(meds, 97.5)))


# ------------------------------------------------------------------ simulation of one configuration

def healthy_runs(cfg, seed, n_products):
    rng = np.random.default_rng(np.random.SeedSequence([seed, 0]))
    iv, T0 = nm.generate_intervals(rng, n_products, cfg["sigma_j"], cfg["sigma_v"], cfg["d"], cfg["G"])
    edges = nm.edges_from_intervals(iv)
    end = int(T0[-1])
    out = {}
    a1 = nm.b1_events(edges)
    out[("B1", None)] = a1
    for tau in TAUS:
        a2 = nm.b2_events(edges, tau, cfg["G"], end_scan=end)
        out[("B2", tau)] = a2
        out[("B0", tau)] = nm.b0_from_b2(a2)
    rows = []
    for (algo, tau), alarms in out.items():
        slots = set()
        for a in alarms:
            slots.add(min(n_products - 1, int(np.searchsorted(T0, a[0], side="left")) - 1))
        k = len(slots)
        lo, hi = wilson(k, n_products)
        rows.append({"algo": algo, "tau": "" if tau is None else tau, "products": n_products,
                     "alarm_products": k, "total_alarms": len(alarms),
                     "fa_per_1000": 1000 * k / n_products, "wilson_lo_per_1000": 1000 * lo,
                     "wilson_hi_per_1000": 1000 * hi})
    return rows


def faulty_runs(cfg, seed, n_per_cell):
    """Returns per (algo, tau, level) dict of arrays: sensor, correct, detected, prefault, delay (nan if none)."""
    res = {}
    for sensor in (1, 2, 3):
        for level in (1, 2):
            cell = (sensor - 1) * 2 + level
            rng = np.random.default_rng(np.random.SeedSequence([seed, cell]))
            for i in range(n_per_cell):
                t_f = 1002 + int(rng.integers(0, 501))
                until = t_f + 1503
                iv, _ = nm.generate_intervals(rng, 12, cfg["sigma_j"], cfg["sigma_v"], cfg["d"], cfg["G"])
                edges = nm.edges_from_intervals(iv, faulty=sensor, level=level, t_f=t_f, until=until)
                first = {("B1", None): nm.b1_events(edges, first_only=True)}
                for tau in TAUS:
                    a2 = nm.b2_events(edges, tau, cfg["G"], end_scan=until)
                    first[("B2", tau)] = a2[:1]
                    first[("B0", tau)] = nm.b0_from_b2(a2)[:1]
                for key, alarms in first.items():
                    algo = key[0]
                    rec = res.setdefault((algo, key[1], level), {"sensor": [], "correct": [], "detected": [],
                                                                  "prefault": [], "delay": []})
                    if not alarms:
                        rec["sensor"].append(sensor); rec["correct"].append(False); rec["detected"].append(False)
                        rec["prefault"].append(False); rec["delay"].append(np.nan)
                        continue
                    a = alarms[0]
                    e = nm.b2_rule_e(a) if algo in ("B0", "B2") else a[2]
                    pre = a[0] < t_f
                    rec["sensor"].append(sensor)
                    rec["prefault"].append(pre)
                    rec["detected"].append(not pre)
                    rec["correct"].append((not pre) and e == sensor)
                    rec["delay"].append(np.nan if pre else a[0] - t_f)
    for v in res.values():
        for k in v:
            v[k] = np.array(v[k])
    return res


def faulty_rows(res, boot_rng, resamples, with_ci):
    rows = []
    for (algo, tau, level), r in sorted(res.items(), key=lambda kv: (kv[0][0], -1 if kv[0][1] is None else kv[0][1], kv[0][2])):
        n = len(r["correct"])
        kc = int(r["correct"].sum())
        lo, hi = wilson(kc, n)
        dl = r["delay"][~np.isnan(r["delay"])]
        if with_ci and len(dl):
            med, dlo, dhi = median_ci(dl, boot_rng, resamples)
        else:
            med = float(np.median(dl)) if len(dl) else float("nan")
            dlo = dhi = float("nan")
        rows.append({"algo": algo, "tau": "" if tau is None else tau, "level": LEVEL_NAME[level], "runs": n,
                     "detected": int(r["detected"].sum()), "prefault_alarms": int(r["prefault"].sum()),
                     "correct": kc, "correct_rate": kc / n, "correct_wilson_lo": lo, "correct_wilson_hi": hi,
                     "delay_median": med, "delay_ci_lo": dlo, "delay_ci_hi": dhi})
    return rows


# ------------------------------------------------------------------ decision rule (D-NOISE-7, D-NOISE-8)

def fa_ok(row):
    return row["wilson_hi_per_1000"] <= FA_MAX


def select_taus(h_rows, f_rows):
    """tau_0 and tau_2 from TUNING rows of one configuration. Returns (tau0 or None, tau2)."""
    def fa(algo, tau):
        return next(r for r in h_rows if r["algo"] == algo and r["tau"] == tau)

    def acc_on(algo, tau):
        return next(r for r in f_rows if r["algo"] == algo and r["tau"] == tau and r["level"] == "stuck-ON")["correct_rate"]

    tau0 = next((t for t in TAUS if fa_ok(fa("B0", t)) and acc_on("B0", t) >= 0.99), None)
    ok2 = [t for t in TAUS if fa_ok(fa("B2", t))]
    tau2 = ok2[0] if ok2 else min(TAUS, key=lambda t: (fa("B2", t)["fa_per_1000"], t))
    return tau0, tau2


def decide(h_tune, f_tune, h_test, f_test, res_test):
    tau0, tau2 = select_taus(h_tune, f_tune)
    out = {"tau_0_from_tuning": tau0, "tau_2_from_tuning": tau2}
    if tau0 is None:
        out.update({"branch": 2, "reason": "no tau gives B0 FA-OK with stuck-ON isolation >= 99 % on the tuning runs"})
        return out
    fa0 = next(r for r in h_test if r["algo"] == "B0" and r["tau"] == tau0)
    acc0 = next(r for r in f_test if r["algo"] == "B0" and r["tau"] == tau0 and r["level"] == "stuck-ON")
    out["test_B0_false_alarms_per_1000"] = fa0["fa_per_1000"]
    out["test_B0_false_alarms_wilson_hi_per_1000"] = fa0["wilson_hi_per_1000"]
    out["test_B0_stuck_ON_isolation"] = acc0["correct_rate"]
    c0 = res_test[("B0", tau0, 1)]["correct"]
    tests = {}
    for other, tau in (("B1", None), ("B2", tau2)):
        co = res_test[(other, tau, 1)]["correct"]
        other_only, b0_only, p = mcnemar_exact(co, c0)       # (only other correct, only B0 correct, p)
        tests[other] = {"other_correct_b0_wrong": other_only, "b0_correct_other_wrong": b0_only, "p": p,
                        "b0_significantly_worse": bool(p < 0.05 and other_only > b0_only),
                        "b0_significantly_better": bool(p < 0.05 and b0_only > other_only)}
    out["mcnemar_stuck_ON"] = tests
    worse = any(t["b0_significantly_worse"] for t in tests.values())
    conds = fa_ok(fa0) and acc0["correct_rate"] >= 0.99
    if worse:
        out.update({"branch": 2, "reason": "B1 or B2 significantly better than B0 on stuck-ON isolation (test runs)"})
    elif conds:
        out.update({"branch": 1, "reason": "B0 dominates in this setting"})
    else:
        out.update({"branch": 3, "reason": "tuning not confirmed on the test runs (false-alarm or 99 % isolation condition fails)"})
    return out


# ------------------------------------------------------------------ main

def write_csv(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def run_one_config(idx, cfg, sizes, bases, resamples, boot_seed):
    """Everything for one configuration (tuning + test). The bootstrap generator is seeded per configuration so that
    configurations can be computed in separate sessions and give the same numbers."""
    boot_rng = np.random.default_rng(boot_seed + int(idx))
    data, h_all, f_all = {}, [], []
    for name in ("tuning", "test"):
        seed = bases[name] + int(idx)
        n_h, n_f = sizes[name]
        h = healthy_runs(cfg, seed, n_h)
        res = faulty_runs(cfg, seed, n_f)
        f = faulty_rows(res, boot_rng, resamples, with_ci=(name == "test"))
        data[name] = (h, f, res)
        h_all += [{"set": name, "config": int(idx), "name": cfg["name"], **r} for r in h]
        f_all += [{"set": name, "config": int(idx), "name": cfg["name"], **r} for r in f]
    dec = decide(data["tuning"][0], data["tuning"][1], data["test"][0], data["test"][1], data["test"][2])
    dec.update({"config": int(idx), "name": cfg["name"]})
    return {"healthy": h_all, "faulty": f_all, "decision": dec}


def main():
    quick = "--quick" in sys.argv
    max_seconds = next((float(a.split("=")[1]) for a in sys.argv if a.startswith("--max-seconds=")), 1e9)
    out_dir = Path(tempfile.mkdtemp(prefix="noise_quick_")) if quick else ROOT / "results"
    cache = out_dir / ".noise_cache"
    cache.mkdir(exist_ok=True)
    scale = 20 if quick else 1
    resamples = 200 if quick else PROTOCOL["bootstrap_resamples"]
    sizes = {"tuning": (PROTOCOL["tuning"]["healthy_products"] // scale, PROTOCOL["tuning"]["faulty_runs_per_cell"] // scale),
             "test": (PROTOCOL["test"]["healthy_products"] // scale, PROTOCOL["test"]["faulty_runs_per_cell"] // scale)}
    bases = {"tuning": PROTOCOL["tuning_base"], "test": PROTOCOL["test_base"]}
    t0 = time.time()
    for idx, cfg in PROTOCOL["configurations"].items():
        f = cache / f"config_{int(idx):02d}.json"
        if f.exists():
            continue
        if time.time() - t0 > max_seconds:
            print("time budget reached; run again to continue", flush=True)
            return
        part = run_one_config(idx, cfg, sizes, bases, resamples, 12345)
        f.write_text(json.dumps(part, default=float), encoding="utf-8")
        d = part["decision"]
        print(f"config {idx:>2} {cfg['name']:<22} tau_0={d['tau_0_from_tuning']} tau_2={d['tau_2_from_tuning']} "
              f"branch={d['branch']}   [{time.time() - t0:.0f} s]", flush=True)
    parts = [json.loads((cache / f"config_{int(i):02d}.json").read_text(encoding="utf-8")) for i in PROTOCOL["configurations"]]
    all_h = [r for p in parts for r in p["healthy"]]
    all_f = [r for p in parts for r in p["faulty"]]
    decs = [p["decision"] for p in parts]
    sel = [{k: v for k, v in d.items() if not isinstance(v, dict)} for d in decs]
    write_csv(out_dir / "noise_healthy.csv", all_h)
    write_csv(out_dir / "noise_faulty.csv", all_f)
    write_csv(out_dir / "noise_tau_selection.csv", sel)
    decisions = next(d for d in decs if d["config"] == int(REALISTIC))
    headline = {"setting": "realistic (configuration 11)", "FA_max_per_1000_products": FA_MAX,
                "decision": decisions, "quick_run": quick}
    with open(out_dir / "noise_decision.json", "w", encoding="utf-8") as f:
        json.dump(headline, f, indent=1, sort_keys=True, default=float)
        f.write("\n")
    make_figures(all_h, all_f, out_dir)
    print(f"Written to {out_dir}")
    print(f"HEADLINE (realistic setting): branch {decisions['branch']} - {decisions['reason']}")


def make_figures(all_h, all_f, out_dir):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 2, figsize=(11, 4), sharey=True)
    for ax, algo in zip(axes, ("B0", "B2")):
        for idx in ("0", "1", "2", "3", "4"):
            pts = [(r["tau"], r["fa_per_1000"]) for r in all_h
                   if r["set"] == "test" and r["config"] == int(idx) and r["algo"] == algo]
            pts.sort()
            name = PROTOCOL["configurations"][idx]["name"]
            ax.plot([p[0] for p in pts], [max(p[1], 0.05) for p in pts], marker="o", label=name)
        ax.axhline(FA_MAX, color="k", linestyle="--", linewidth=1, label="FA_max")
        ax.set_yscale("log")
        ax.set_xlabel("tolerance tau (scans)")
        ax.set_title(f"{algo}: healthy products with a false alarm (test runs)")
    axes[0].set_ylabel("per 1000 products (zero plotted at 0.05)")
    axes[0].legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(out_dir / "fig_noise_false_alarms.png", dpi=150)
    plt.close(fig)
    fig, ax = plt.subplots(figsize=(6, 4))
    for algo in ("B0", "B2"):
        pts = sorted((r["tau"], r["correct_rate"]) for r in all_f
                     if r["set"] == "test" and r["config"] == int(REALISTIC) and r["algo"] == algo and r["level"] == "stuck-ON")
        ax.plot([p[0] for p in pts], [p[1] for p in pts], marker="o", label=algo)
    b1 = next(r["correct_rate"] for r in all_f if r["set"] == "test" and r["config"] == int(REALISTIC)
              and r["algo"] == "B1" and r["level"] == "stuck-ON")
    ax.axhline(b1, color="gray", linestyle=":", label="B1")
    ax.axhline(0.99, color="k", linestyle="--", linewidth=1, label="99 %")
    ax.set_xlabel("tolerance tau (scans)")
    ax.set_ylabel("stuck-ON runs with the correct sensor")
    ax.set_title("Realistic setting, test runs")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(out_dir / "fig_noise_isolation.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    main()
