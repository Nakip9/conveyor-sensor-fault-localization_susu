"""
b0.py
Baseline B0: sensor-local watchdog (decisions D-B0-1, D-B0-2, D-B0-3 in docs/decisions_log.md, section 12).

B0 raises only the B2 alarms that involve a single sensor: ON_LONG_Sk, ON_SHORT_Sk, MISSING_R1..3.
The two-sensor alarms GAP12, GAP23, GAP31 are left out. B0 is NOT claimed as a new method: it is B2 without
its two-sensor alarms (D-B0-1, D-SCOPE-1).

Alarm tuple format is the same as in methods.py: (scan, text, rule_E, rule_O). Rule O is not defined for
MISSING alarms and is not used for B0 (D-B0-3).
Standard library only.
"""

from methods import b2_alarms

SINGLE_SENSOR_PREFIXES = ("ON_LONG", "ON_SHORT", "MISSING")


def is_single_sensor(text):
    return text.startswith(SINGLE_SENSOR_PREFIXES)


def b0_alarms(events):
    """B0 alarms for an event list from methods.simulate (ideal model, tolerance 0)."""
    return [a for a in b2_alarms(events) if is_single_sensor(a[1])]
