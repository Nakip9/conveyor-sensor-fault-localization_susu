# diagnosis_methods_spec.md

Revision 8. Changes from revision 6: section 11 (B2) verified in Python (b2_check.py, 2026-11-29). First-alarm results match the hand predictions in all 8 runs. Baseline run01b gives 0 false alarms over 3000 scans. Later and early artifact-driven alarms are documented in section 11.8. B1 sections (1 to 10) are unchanged.
## B1: Sequence-based diagnosis
Status: Specification verified in Python mirror. Not yet implemented or tested in CODESYS. No CODESYS code until approved.

### 1. Inputs
- bS1_Obs, bS2_Obs, bS3_Obs (observed signals only).
- Rising (R) and falling (F) edges detected on each observed signal, as in PLC_PRG.
- B1 uses no time values and no cycle counters. Only the order of edges matters.

### 2. Expected healthy sequence per product
E = [R1, F1, R2, F2, R3, F3]
(S1 rise, S1 fall, S2 rise, S2 fall, S3 rise, S3 fall)
Index: E[0] = R1, E[1] = F1, E[2] = R2, E[3] = F2, E[4] = R3, E[5] = F3.

### 3. State
- k = index of the next expected edge, 0 to 5.
- Start at k = 0.

### 4. Per-scan rule
- Collect all edges that occur in the same scan.
- Process them in the order of E (so R1 before F2, and so on). [D-B1-2]
- For each edge e:
  - If e == E[k]: k = k + 1. If k == 6, the product is complete: k = 0.
  - If e != E[k]: record an alarm, set k = 0, then compare the same edge e once more with E[0].
    If it matches, k = 1. If it does not match, drop e.
    Edges in the same scan that are processed after this step are handled in the normal way.
    They may raise further alarms. Only the first alarm of a run is used for isolation and delay. [D-B1-3]

### 5. Alarm record
Each alarm stores: scan number, expected edge E[k], observed edge e,
suspect under Rule-E, suspect under Rule-O.

### 6. Isolation rules (both pre-registered, both reported)
- Rule-E (primary, agreed 2026-11-29): suspect the sensor of the expected edge E[k].
  Reason: a missing edge is the first visible symptom of a stuck sensor.
- Rule-O (secondary, comparison): suspect the sensor of the unexpected edge e.

### 7. Detection and delay
- Detected: at least one alarm during the run.
- Detection delay = first alarm scan - injection cycle.
- Baseline (F0): any alarm is a false alarm.

### 8. Known limits (to state in the paper)
- Time-blind: cannot detect a timing fault (for example, delayed S2 that keeps the order).
- A fault can pass silently for one product if its artifact edge happens to match E[k]
  (run05 is an example).
- Isolation depends on which edge is the first mismatch, so the two rules can disagree.
- Artifact-first detection: in run02 the first alarm occurs on the injection scan itself, so its
  delay is 0 by construction. Report such cases separately from detections that come from later edges.
- Baseline false-alarm evidence so far: one run of 3000 scans (about six products). A stable
  false-alarm rate needs many more healthy products, which belongs to the bulk-run stage.

### 9. Decisions
- D-B1-1: Rule-E primary, Rule-O secondary. AGREED by user (2026-11-29).
- D-B1-2: Same-scan edges processed in the order of E. DELEGATED to assistant, fixed (2026-11-29).
- D-B1-3: Isolation and delay use the first alarm of each run only. DELEGATED to assistant, fixed (2026-11-29).
Full reasons are in decisions_log.md, section 5.

### 10. Predicted and verified outputs on recorded runs
Status: VERIFIED in Python mirror (b1_check.py, 8 of 8 PASS, 2026-11-29). The rows below are the Python results.
Not yet tested in CODESYS.

Assumptions: product 1 starts at scan 0 after a cold restart (consistent with run04, where iRise2 = 150 at injection 150). Product p starts at (p - 1) x 501 scans, so product p's R1 is at 50 + (p - 1) x 501.

| Run | Fault | Injection | First alarm (scan) | Expected | Observed | Rule-E suspect | Rule-O suspect | True fault | Delay |
|---|---|---|---|---|---|---|---|---|---|
| run01b | none | - | none | - | - | - | - | F0 | - |
| run02 | S1 stuck-ON | 300 | 300 | F2 | R1 | S2 (wrong) | S1 (right) | S1 stuck-ON | 0 |
| run03 | S1 stuck-OFF | 300 | 751 | R1 | R2 | S1 (right) | S2 (wrong) | S1 stuck-OFF | 451 |
| run04a | S2 stuck-ON | 300 | 450 | F2 | R3 | S2 (right) | S3 (wrong) | S2 stuck-ON | 150 |
| run04 | S2 stuck-ON | 150 | 450 | F2 | R3 | S2 (right) | S3 (wrong) | S2 stuck-ON | 300 |
| run05 | S2 stuck-OFF | 275 | 951 | R2 | R3 | S2 (right) | S3 (wrong) | S2 stuck-OFF | 676 |
| run06 | S3 stuck-ON | 350 | 551 | F3 | R1 | S3 (right) | S1 (wrong) | S3 stuck-ON | 201 |
| run07 | S3 stuck-OFF | 475 | 1052 | R3 | R1 | S3 (right) | S1 (wrong) | S3 stuck-OFF | 577 |

Summary:
- Rule-E is correct for 6 of 7 faulty runs (all except run02).
- Rule-O is correct for 1 of 7 (run02).
- Run02: at cycle 300 the artifact R1 and the healthy F2 occur in the same scan. Before that scan the sequence has processed R2 at 250 and is waiting for F2 (k = 3). R1 is processed first and is the first mismatch, so the first alarm is expected F2, observed R1. F2 is then processed after the re-sync and may raise a second alarm, which is not used.
- Run03: the first alarm is in product 2 at 751, when R2 arrives while the sequence waits for R1. Product 1 completes normally, because its S1 edges occur before the injection.
- Run04a: the healthy S2 fall at 300 is masked. The first alarm is at 450, when R3 arrives while the sequence waits for F2.
- Run04: the artifact R2 at 150 matches E[2], so the first alarm is at 450 (the sequence waits for F2 and gets R3).
- Run05: the artifact F2 at 275 matches E[3], so product 1 passes silently. The first alarm is at 951, when R3 arrives while the sequence waits for R2.
- Run06: the artifact R3 at 350 matches E[4], so the first alarm is in product 2 at 551, when R1 arrives while the sequence waits for F3.
- Run07: the artifact F3 at 475 matches E[5], so product 1 completes. The first alarm is in product 3 at 1052, when R1 arrives while the sequence waits for R3.

Next step (after approval): implement B1 in CODESYS as a test block and run it on the same recorded scenarios. Compare with the table above before any further use.

---

## 11. B2: Timer-based diagnosis
Status: VERIFIED in Python mirror (b2_check.py, 2026-11-29, revision 8). The first-alarm predictions in 11.8 match all 8 runs. Baseline run01b gives 0 false alarms over 3000 scans. Not yet implemented or tested in CODESYS. No CODESYS code until approved. Decisions D-B2-1 to D-B2-7 are fixed.

### 11.1 Inputs
- bS1_Obs, bS2_Obs, bS3_Obs (observed signals only).
- Rising (R) and falling (F) edges on each observed signal, with the scan number of each edge.
- Nominal values from the healthy plant (FB_Plant, verified in the source review):
  - ON duration: 50 scans.
  - R1 to R2 gap and R2 to R3 gap: 200 scans each.
  - F3 to next R1 gap: 51 scans (501 - 500 + 50, from the 501-scan product period).
- B2 uses no state from B1 and does not use the sequence E. It uses the product period only through the F3 to R1 gap.

### 11.2 Parameters (fixed)
- tol = 0 scans (D-B2-1). The model is ideal, so a healthy product must match exactly.
- ON_NOM = 50, GAP_NOM = 200, GAP31_NOM = 51.
- Timeout offsets: ON_LONG at start + 51; MISSING_R2 and MISSING_R3 at start + 201; MISSING_R1 at F3 + 52 (D-B2-2, D-B2-6).

### 11.3 Timers and rules
Every timer restarts on its own start edge (D-B2-3).

- ON timer for sensor s: started by R_s.
  - At F_s: if the duration (scan of F_s - scan of R_s) is less than 50, raise ON_SHORT_s at that scan. A duration of exactly 50 is healthy. The timer is then off.
  - Timeout: if no F_s has arrived when the scan equals R_s + 51, raise ON_LONG_s at that scan. The timer is then off.
- Gap timer 12: started by R1.
  - At R2: if the elapsed time is not exactly 200, raise GAP12 at that scan. The timer is then off.
  - Timeout: if no R2 has arrived when the scan equals R1 + 201, raise MISSING_R2. The timer is then off.
- Gap timer 23: started by R2.
  - At R3: if the elapsed time is not exactly 200, raise GAP23 at that scan. The timer is then off.
  - Timeout: if no R3 has arrived when the scan equals R2 + 201, raise MISSING_R3. The timer is then off.
- Gap timer 31: started by F3 (the end of each product).
  - At R1: if the elapsed time is not exactly 51, raise GAP31 at that scan. The timer is then off.
  - Timeout: if no R1 has arrived when the scan equals F3 + 52, raise MISSING_R1. The timer is then off.
  - This timer is not active before the first F3, so product 1's first R1 is not checked (D-B2-6).
- Order within a scan (D-B2-5):
  1. Evaluate all timeouts due at this scan (ON_LONG, MISSING_R2, MISSING_R3, MISSING_R1).
  2. Process this scan's edges in the order of E = [R1, F1, R2, F2, R3, F3].
  3. For each edge, check the timer for that edge first, then restart the timer that the edge starts.
- Only the first alarm of a run is used for isolation and delay (D-B2-4).

### 11.4 Isolation rules (pre-registered, both reported; Rule-E primary, D-B2-7)

| Alarm | Rule-E (primary): suspect | Rule-O (secondary): suspect |
|---|---|---|
| ON_LONG_s, ON_SHORT_s | s (the sensor whose duration was wrong) | s (the same sensor) |
| GAP12 (R2 out of window) | 1 (the sensor that started the timer) | 2 (the sensor whose edge arrived out of window) |
| GAP23 (R3 out of window) | 2 (the sensor that started the timer) | 3 (the sensor whose edge arrived out of window) |
| GAP31 (R1 out of window) | 3 (the sensor that started the timer, via its falling edge) | 1 (the sensor whose edge arrived out of window) |
| MISSING_R2 | 2 (the sensor whose expected edge did not come) | none (no edge arrived) |
| MISSING_R3 | 3 (the sensor whose expected edge did not come) | none |
| MISSING_R1 | 1 (the sensor whose expected edge did not come) | none |

Note: for gap alarms, an early or late edge can be caused by an injection artifact on the other sensor, not by the sensor Rule-E names. The paper must state this, because the two rules disagree on gap alarms by design.

### 11.5 Detection and delay
- Detected: at least one alarm during the run.
- Detection delay = first alarm scan - injection cycle. Same definition as B1 (section 7).
- Baseline (F0): any alarm is a false alarm.

### 11.6 Known limits (to state in the paper)
- Blind to order: B2 does not check that the sensors fire in sequence. A swapped order with the right timing would pass.
- Timing-only: a fault that keeps the timing of every edge within the window is not detected.
- Dependence on tol: with tol = 0 an ideal plant is exact, but any real jitter would cause false alarms. The speed stage needs a documented tol (revisit D-B2-1).
- Artifact timing: an injection artifact starts a timer as if it were a real edge. This can make the first alarm occur at the injection itself or shortly after.
- Early false alarms from artifacts: an artifact can start a gap timer whose healthy edge is still about 100 scans away, so a later alarm is false even though the fault is real. Observed in the Python check:
  - run04: MISSING_R3 at scan 351. The artifact R2 at 150 started gap timer 23. The healthy R3 of product 1 would arrive at 450.
  - run07: MISSING_R1 at scan 527. The artifact F3 at 475 started gap timer 31. The healthy R1 of product 2 would arrive at 551.
  These alarms are excluded from isolation and delay by D-B2-4, but any count of all alarms includes them. The paper must report both counts.
- Product 1 is not checked for a missing first R1 (D-B2-6).
- Timers only start on edges. A fault that removes a sensor's edges for a whole product is detected only through the F3 to R1 reference.

### 11.7 Decisions for B2
- D-B2-1: tol = 0 scans. AGREED by user (2026-11-29).
- D-B2-2: ON_LONG at start + 51; MISSING_R2 and MISSING_R3 at start + 201; both with tol = 0. AGREED by user (2026-11-29).
- D-B2-3: a new rising edge restarts that sensor's ON timer. A new R1 restarts gap timer 12. A new R2 restarts gap timer 23. Alarms already raised are kept. AGREED by user (2026-11-29).
- D-B2-4: isolation and detection delay use the first alarm of each run only. DELEGATED to assistant, fixed (2026-11-29).
- D-B2-5: timeouts first, then the scan's edges in E-order. DELEGATED to assistant, fixed (2026-11-29).
- D-B2-6: gap timer 31 (F3 to R1, nominal 51, timeout 52), with the MISSING_R1 and GAP31 alarms. DELEGATED to assistant, fixed (2026-11-29).
- D-B2-7: B2 isolation uses Rule-E primary and Rule-O secondary, as for B1 (D-B1-1). DELEGATED to assistant, fixed (2026-11-29).

### 11.8 Verified first-alarm results (b2_check.py, 2026-11-29)

| Run | First alarm | Scan | Delay | Rule-E | Rule-O | Matches hand prediction |
|---|---|---|---|---|---|---|
| run01b | none | - | - | - | - | yes |
| run02 | ON_LONG (S1) | 351 | 51 | S1 (right) | S1 (right) | yes |
| run03 | MISSING_R1 | 552 | 252 | S1 (right) | none | yes |
| run04a | ON_LONG (S2) | 301 | 1 | S2 (right) | S2 (right) | yes |
| run04 | GAP12 | 150 | 0 | S1 (wrong) | S2 (right) | yes |
| run05 | ON_SHORT (S2) | 275 | 0 | S2 (right) | S2 (right) | yes |
| run06 | GAP23 | 350 | 0 | S2 (wrong) | S3 (right) | yes |
| run07 | ON_SHORT (S3) | 475 | 0 | S3 (right) | S3 (right) | yes |

Summary:
- Rule-E is correct on 5 of 7 faulty runs (run02, run03, run04a, run05, run07).
- Rule-O is correct on 6 of 7 faulty runs (run02, run04a, run04, run05, run06, run07). Run03 has no Rule-O suspect.
- Run02's worked example (ON_LONG at 351, delay 51) is confirmed.

Later alarms (recorded, not used for isolation or delay, per D-B2-4):
- run02: MISSING_R2 at 501 (artifact R1 at 300 started gap timer 12). MISSING_R1 at 552 (stuck-ON hides product 2's R1, which would arrive at 551).
- run03: MISSING_R1 at 552, 1053 and 1554, one per product (stuck-OFF hides every S1 rise after injection).
- run04a: MISSING_R2 at 752 and 1253 (stuck-ON hides the R2 of products 2 and 3).
- run04: ON_LONG (S2) at 201 (artifact R2 at 150 started the ON timer; stuck-ON holds S2 high). MISSING_R3 at 351 (early false alarm, see 11.6).
- run05: MISSING_R2 at 752 and 1253 (stuck-OFF hides the R2 of products 2 and 3).
- run06: ON_LONG (S3) at 401 (artifact R3 at 350 started the ON timer). MISSING_R3 at 952 (hides the R3 of product 2).
- run07: MISSING_R1 at 527 (early false alarm, see 11.6). MISSING_R3 at 952 (hides the R3 of product 2).

Next step: implement B2 in CODESYS only after approval, and run the same recorded scenarios to compare with this table.