"""
export_results.py
Writes every baseline number of the paper (main grid, shifted grid, every moment 2..500, healthy runs) from the code
into results/results.json (decision D-REPRO-2). Deterministic: two runs give byte-identical files.
Standard library only. Run from the repository root:  python src/export_results.py
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from methods import simulate, b1_alarms, b2_alarms                     # noqa: E402
from b0 import b0_alarms                                               # noqa: E402
from reproduce_paper import run_grid, summary, MAIN_GRID, SHIFTED_GRID, ALL_MOMENTS   # noqa: E402

RESULTS = Path(__file__).resolve().parent.parent / "results"


def healthy(scans):
    ev = simulate(0, 1, 0, scans=scans)
    return {"scans": scans, "B0": len(b0_alarms(ev)), "B1": len(b1_alarms(ev)), "B2": len(b2_alarms(ev))}


def correct_by_fault(rows):
    out = {}
    for name, fault in (("stuck-ON", 1), ("stuck-OFF", 2)):
        sub = [r for r in rows if r["fault"] == fault]
        out[name] = {"scenarios": len(sub),
                     "B1": sum(1 for r in sub if r["a1"] and r["a1"][0][2] == r["sensor"]),
                     "B2": sum(1 for r in sub if r["a2"] and r["a2"][0][2] == r["sensor"]),
                     "B3": sum(1 for r in sub if r["b3"] and r["b3"]["e"] == r["sensor"])}
    return out


def main():
    RESULTS.mkdir(exist_ok=True)
    doc = {}
    for name, grid in (("main_grid_120", MAIN_GRID), ("shifted_grid_120", SHIFTED_GRID),
                       ("every_moment_2_to_500", ALL_MOMENTS)):
        rows = run_grid(grid)
        doc[name] = {"scenarios": len(rows), "summary": summary(rows, name), "correct_by_fault": correct_by_fault(rows)}
    doc["healthy_runs"] = [healthy(3000), healthy(50000)]
    with open(RESULTS / "results.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump(doc, f, indent=1, sort_keys=True)
        f.write("\n")
    m = doc["main_grid_120"]["correct_by_fault"]["stuck-ON"]
    print(f"Written: results/results.json (main grid stuck-ON correct: B1 {m['B1']}, B2 {m['B2']}, B3 {m['B3']} of {m['scenarios']})")


if __name__ == "__main__":
    main()
