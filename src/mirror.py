"""
mirror.py
Python mirror of FB_Plant and PLC_PRG from Conveyor_Research_P2_Work_2.project.
Stage P5 (validation). Standard library only. Writes no files.
Run with:  python mirror.py
"""

PRODUCT_MM = 100.0
LENGTH_MM = 1000.0
SENSOR_POS_MM = {1: 100.0, 2: 500.0, 3: 900.0}
EPS = 1e-6
SPEED_MM_S = 200.0
CYCLE_S = 0.01


class Plant:
    """Copy of FB_Plant. Called once per PLC scan."""

    def __init__(self):
        self.active = False
        self.diCycle = 0
        self.pos = 0.0

    def call(self):
        if not self.active:                      # IF bRun AND NOT bProductActive
            self.active = True
            self.diCycle = 0
            self.pos = 0.0
        if self.active:                          # IF bRun AND bProductActive
            self.diCycle += 1
            self.pos = float(self.diCycle) * SPEED_MM_S * CYCLE_S
            if self.pos > LENGTH_MM + EPS:       # product has left the belt
                self.active = False
                self.diCycle = 0
                self.pos = 0.0
        healthy = {}
        for s, p in SENSOR_POS_MM.items():
            healthy[s] = self.active and (p - EPS <= self.pos < p + PRODUCT_MM - EPS)
        return healthy


def run(fault, sensor, inject, scans, snap_scans):
    """
    fault:      0 = none, 1 = stuck-ON, 2 = stuck-OFF
    sensor:     1, 2 or 3
    inject:     diInjectCycle (global scan number)
    scans:      number of scans after a cold restart
    snap_scans: set of scan numbers to record
    """
    plant = Plant()
    prev = {1: False, 2: False, 3: False}        # edge memory, starts FALSE
    i_rise = {1: 0, 2: 0, 3: 0}                  # iRise1..3, start at 0
    i_fall = {1: 0, 2: 0, 3: 0}                  # iFall1..3, start at 0
    snaps = {}

    for g in range(1, scans + 1):                # g = diGlobalCycle after increment
        healthy = plant.call()                   # FB_Plant call
        obs = dict(healthy)                      # bS*_Obs := bS*_True
        if fault > 0 and g >= inject:            # injection block
            obs[sensor] = (fault == 1)           # stuck-ON -> TRUE, stuck-OFF -> FALSE

        for s in (1, 2, 3):                      # R_TRIG / F_TRIG and latches
            rise = obs[s] and not prev[s]
            fall = prev[s] and not obs[s]
            prev[s] = obs[s]
            if rise:
                i_rise[s] = plant.diCycle
            if fall:
                i_fall[s] = plant.diCycle

        if g in snap_scans:
            ok = (i_rise[1] == 50 and i_rise[2] == 250 and i_rise[3] == 450
                  and i_fall[1] == 100 and i_fall[2] == 300 and i_fall[3] == 500)
            snaps[g] = {
                "diCycle": plant.diCycle,
                "obs": dict(obs),
                "true": dict(healthy),
                "iRise": dict(i_rise),
                "iFall": dict(i_fall),
                "bP1Pass": ok,
            }
    return snaps


# Recorded CODESYS snapshots (from experiment_log.csv and the screenshots).
# Only values that were actually recorded are listed.
CHECKS = [
    ("run01b  baseline, cold restart, scan 5602", 0, 1, 300, 5602, {
        "diCycle": 91, "obs": {1: True}, "true": {1: True},
        "iRise": {1: 50, 2: 250, 3: 450}, "iFall": {1: 100, 2: 300, 3: 500},
        "bP1Pass": True}),
    ("run02  S1 stuck-ON @300, scan 3647", 1, 1, 300, 3647, {
        "obs": {1: True}, "iRise": {1: 300}, "iFall": {1: 100}}),
    ("run03  S1 stuck-OFF @300, scan 3595", 2, 1, 300, 3595, {
        "diCycle": 88, "obs": {1: False}, "true": {1: True},
        "iRise": {1: 50}, "iFall": {1: 100}}),
    ("run04a S2 stuck-ON @300 (MASKED), scan 395", 1, 2, 300, 395, {
        "diCycle": 395, "obs": {2: True}, "true": {2: False},
        "iRise": {2: 250, 3: 0}, "iFall": {2: 0, 3: 0}}),
    ("run04  S2 stuck-ON @150, scan 1805", 1, 2, 150, 1805, {
        "obs": {2: True}, "true": {2: False},
        "iRise": {2: 150, 3: 450}, "iFall": {2: 0}}),
    ("run04  S2 stuck-ON @150, scan 40357", 1, 2, 150, 40357, {
        "obs": {2: True}, "true": {2: True},
        "iRise": {2: 150}, "iFall": {2: 0}}),
    ("run05  S2 stuck-OFF @275, scan 284", 2, 2, 275, 284, {
        "diCycle": 284, "obs": {2: False}, "true": {2: True},
        "iRise": {2: 250}, "iFall": {2: 275}}),
    ("run05  S2 stuck-OFF @275, scan 6273", 2, 2, 275, 6273, {
        "obs": {2: False}, "true": {2: True},
        "iRise": {2: 250, 3: 450}, "iFall": {2: 275}}),
    ("run06  S3 stuck-ON @350, scan 567", 1, 3, 350, 567, {
        "diCycle": 66, "obs": {3: True}, "true": {3: False},
        "iRise": {3: 350}, "iFall": {3: 0}}),
    ("run06  S3 stuck-ON @350, scan 5069", 1, 3, 350, 5069, {
        "obs": {3: True}, "true": {3: False},
        "iRise": {3: 350}, "iFall": {3: 0}}),
    ("run07  S3 stuck-OFF @475, scan 5177", 2, 3, 475, 5177, {
        "obs": {3: False}, "true": {3: False},
        "iRise": {3: 450, 2: 250}, "iFall": {3: 475, 2: 300}}),
    ("run07  S3 stuck-OFF @475, scan 8482", 2, 3, 475, 8482, {
        "obs": {3: False}, "true": {3: True},
        "iRise": {3: 450}, "iFall": {3: 475}}),
]


def compare_fields(exp, got):
    pairs = []
    if "diCycle" in exp:
        pairs.append(("diCycle", exp["diCycle"], got["diCycle"]))
    if "bP1Pass" in exp:
        pairs.append(("bP1Pass", exp["bP1Pass"], got["bP1Pass"]))
    for s, v in exp.get("obs", {}).items():
        pairs.append((f"obs S{s}", v, got["obs"][s]))
    for s, v in exp.get("true", {}).items():
        pairs.append((f"true S{s}", v, got["true"][s]))
    for s, v in exp.get("iRise", {}).items():
        pairs.append((f"iRise{s}", v, got["iRise"][s]))
    for s, v in exp.get("iFall", {}).items():
        pairs.append((f"iFall{s}", v, got["iFall"][s]))
    return pairs


def main():
    total = 0
    failures = 0
    print("Mirror check against recorded CODESYS results")
    print("=" * 60)
    for label, fault, sensor, inject, scan, exp in CHECKS:
        got = run(fault, sensor, inject, scan, {scan})[scan]
        print(label)
        for name, e, g in compare_fields(exp, got):
            total += 1
            flag = "PASS" if e == g else "FAIL"
            if flag == "FAIL":
                failures += 1
            print(f"   {flag}  {name:<10} expected {str(e):<6} mirror {str(g)}")
    print("=" * 60)
    print(f"Checks: {total}, failures: {failures}")


if __name__ == "__main__":
    main()