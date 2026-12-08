# REPORT: results of steps S0-S4 (generated 2026-12-08)

Everything below is produced by the code in `src/` and stored in `results/`. Nothing was typed in by hand except this text.
Labels follow `docs/decisions_log.md`, section 12: **POST HOC** = idea or prototype seen before the analysis was written; **PRE-SPECIFIED** = rule written and committed before the noise code existed.
This is a **simulation study** (D-SCOPE-1, D-HOLD-1): no result here has been checked in CODESYS except the ideal-model baseline of S0.

## 1. Baseline (S0): unchanged
57 of 57 paper numbers reproduced (`python src/reproduce_paper.py`); 63 of 63 CODESYS snapshot checks; main grid stuck-ON correct sensor: B1 22, B2 44, B3 10 of 60; healthy runs of 3000 and 50 000 scans: 0 alarms. `results/results.json` is byte-identical on every run.

## 2. B0 and the all-phase sweep, ideal model (S2, POST HOC)
B0 = B2 without its three two-sensor alarms (GAP12, GAP23, GAP31). 3000 scenarios, t_f = 2..501.

| method | stuck-ON correct sensor | stuck-OFF correct sensor | median delay from injection (ON / OFF), scans |
|---|---|---|---|
| B0 | 1500 / 1500 | 1500 / 1500 | 51 / 218 |
| B1 | 502 / 1500 | 1500 / 1500 | 0 / 417 |
| B2 | 1099 / 1500 | 1500 / 1500 | 51 / 218 |
| B3 | 201 / 1500 | 1500 / 1500 | 51 / 433 |

Restricted to t_f = 2..500 the counts equal the paper's "every moment" numbers (B1 501, B2 1097, B3 201), which is tested.
**Why B0 wins on stuck-ON:** B2's wrong answers come from its gap alarms, which blame a neighbouring sensor. Removing them removes the errors. This is a property of this plant and of the first-alarm rule, not a new diagnostic method (D-SCOPE-1).

**Two-period check (D-SWEEP-3, pre-specified, result was unknown):** periodicity does NOT hold for every phase. All differences between t_f and t_f + 501 are for sensor 1 and t_f = 2..50 (start-up transient: the first R1 of a run is not checked). Starting from t_f = 51 the outcomes repeat exactly. Second period only (t_f = 503..1002), correct sensor stuck-ON: B0 1500, B1 502, B2 1051, B3 153 of 1500. The paper must say that the primary grid contains these 49 start-up phases per cell.

## 3. Oracle benchmark, ideal model (S3, POST HOC)
3001 hypotheses, horizon 1503 scans. Detection time of the oracle equals first visibility in 3000 of 3000 scenarios (by construction); all faults are localised. Physical delay t_vis - t_f: stuck-ON median 0 (max 50), stuck-OFF median 201 (max 451). Alarm minus t_loc (algorithmic delay, scans): B0 stuck-ON median 51 (range 1 to 51); B1 stuck-ON 0 in 998 of 1500; B0 and B2 stuck-OFF median 1. Two scenarios (sensor 3, stuck-OFF, t_f = 500 and 501) have t_loc 200 scans before t_det: all remaining fault hypotheses already name sensor 3 while "healthy" is not yet excluded. This quirk of the literal definition is reported, not removed. Oracle under noise: not done (D-ORACLE-2).

## 4. Noise study (S4, PRE-SPECIFIED; illustrative, uncalibrated noise)
13 configurations x 8 tolerances (tau = 0, 1, 2, 3, 5, 8, 12, 20 scans; one scan = 10 ms). Tuning runs and test runs use different seeds (`protocol/seeds.json`). Test runs: 10 000 healthy products and 3000 faulty runs per fault level and configuration. FA_max = 1 per 1000 products (delegated value, D-S1-1); the criterion uses the upper end of the Wilson 95 % interval. Algorithms are told the maximum extra gap G_max.

**Headline (realistic setting, configuration 11: jitter 1 scan, speed 1 %, sensor delay 0..1, extra gap 0..10): Branch 1, "B0 dominates".**
tau_0 = 12 chosen on tuning runs. On test runs B0 at tau = 12: 0 false alarms in 10 000 healthy products (upper bound 0.38 per 1000); correct sensor 3000/3000 stuck-ON and 3000/3000 stuck-OFF; median delay 63 scans (stuck-ON) and 228 (stuck-OFF, 95 % interval 219-237). B1: stuck-ON 32.9 % correct; B2 at tau = 12: 72.5 %. McNemar (stuck-ON, exact): B0 better than B1 in 2014 discordant runs against 0, and better than B2 in 825 against 0.

Other settings (test runs, tau chosen on tuning runs):

| configuration | tau_0 | branch | note |
|---|---|---|---|
| zero noise | 0 | 1 | B0 perfect |
| weak (jitter 0.5) | 3 | 1 | |
| jitter 1 | 5 | **3** | tuned tau did not pass the false-alarm bound on fresh runs (upper bound 1.17 per 1000): the tuning/test split mattered |
| jitter 2 | 12 | 1 | |
| jitter 4 | none | 2 | no tau up to 20 meets the criterion |
| speed 1 % | 8 | 1 | |
| speed 3 % | none | 2 | |
| sensor delay 1 / 3 | 1 / 3 | 1 / 1 | |
| extra gap 10 / 50 | 0 / 0 | 1 / 1 | only because G_max is given to the algorithm |
| strong (jitter 2, speed 3 %, delay 3, gap 50) | none | 2 | best case tau = 20: 5.5 false alarms per 1000 |

Without tolerance (tau = 0) every algorithm that uses timers produces false alarms in nearly every healthy product as soon as jitter or delay is present (910-1000 per 1000 products); B1 has none in any configuration because edge order is never disturbed by these noise types.

## 5. What the paper may and may not claim
- May: in a simulated three-sensor conveyor, a sensor-local watchdog (B0) isolates stuck-ON faults better than the sequence rule and the full timer rule, and needs a tolerance larger than the timing noise to avoid false alarms; the sensitivity of tau to jitter, speed variation and delay is quantified.
- May not: claim a new algorithm; claim PLC-level validation of any noise result; claim "realistic" noise without physical sources (D-S1-2, edit 4); claim "pre-registered" without an external deposit (edit 3); claim priority without the S7 literature search.
- Must state: the start-up transient; the known-G_max assumption; that FA_max, the tau grid, the noise ranges and the realistic setting are the assistant's delegated choices, fixed in writing before the noise runs; that a McNemar p value of about 1e-249 only says the effect is large in a simulation with a deterministic fault logic.

## 6. Process log (honest)
- Ideal-model Group A analyses were run before section 12 was committed (they are post hoc).
- The first noise run was aborted after 5 configurations because of a swapped return order in the McNemar helper (it labelled B0 as "worse" with zero noise). Fixed with a unit test; no rule, seed or size was changed.
- Commit order in git = order of work. GitHub receives all commits at the upload time, so there is no external time-stamp yet.
