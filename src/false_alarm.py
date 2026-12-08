"""
false_alarm.py
Healthy-run false-alarm check, decisions_log D-LOG-3: 50,000 scans (about 100 products).
Uses methods.py (verified). Run with:  python false_alarm.py
"""

from methods import simulate, b1_alarms, b2_alarms

SCANS_HEALTHY = 50000
products = SCANS_HEALTHY / 501

ev = simulate(0, 1, 0, scans=SCANS_HEALTHY)
a1 = b1_alarms(ev)
a2 = b2_alarms(ev)
b3 = bool(a1) and bool(a2)

print("Healthy false-alarm check, 50,000 scans")
print("=" * 60)
print(f"Products (50,000 / 501): {products:.1f}")
print(f"B1 alarms: {len(a1)}   first: {a1[0][0] if a1 else 'none'}")
print(f"B2 alarms: {len(a2)}   first: {a2[0][0] if a2 else 'none'}")
print(f"B3 alarm raised: {'yes' if b3 else 'no'}")
print("=" * 60)