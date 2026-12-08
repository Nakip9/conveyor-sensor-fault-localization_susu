# decisions_log.md

Last updated: 2026-12-08.

Purpose: every expert decision, with its date, status, and reason. A decision is fixed before the results it governs are seen. A later change needs a new dated entry. Do not edit an agreed entry to match results.

Status values:
- AGREED: the user agreed in writing or in the conversation.
- DELEGATED: the user asked the assistant to choose; the choice is recorded here and is fixed.
- DECIDED: a documented rule or procedure.
- RECORDED: a fact about what was done, kept for the record.
- PROPOSAL: suggested, not yet agreed.
- OPEN: needs a decision before the work that depends on it.

Stage status (2026-11-29):
- B1: specification complete, verified in Python (b1_check.py, 8 of 8).
- B2: specification complete, verified in Python (b2_check.py, 8 of 8 first alarms; baseline 0 false alarms).
- Injection-time sweep: complete in Python (methods.py, 120 scenarios; sweep_results.csv written).
- B3: specification agreed (section 6a). Python sweep complete (b3_sweep.py, 120 of 120 detected; baseline none).
- Healthy false-alarm check: complete in Python (false_alarm.py, 50,000 scans; no alarms from B1, B2, or B3).
- P: not started.
- Open decision for the user: D-IMPL-1 (CODESYS build of B1 and B2).
- Remaining OPEN items belong to later stages.

---

## 1. Source review (2026-11-29)

D-src-1: GVL_Counter declares a global diGlobalCycle, and PLC_PRG declares a local diGlobalCycle with the same name. Inside PLC_PRG the local variable takes precedence, so the increment and the injection test use the local one (shown as PLC_PRG.diGlobalCycle in the watch list). The global copy is never written, stays at 0, and has no effect on any result.
Status: DECIDED (keep as is). Removing the global copy is a code change and needs explicit approval. Document in the methods section.

D-src-2: FB_Plant product period is 501 scans. The product leaves on the scan where the position passes 1000 mm, and that scan has no sensor output. The nominal edges (S1 50/100, S2 250/300, S3 450/500) are confirmed from the source.
Status: DECIDED. Use 501 for the product period in all analysis.

D-src-3: FB_Plant does not reference any global variable. All plant timing is local.
Status: RECORDED.

---

## 2. Experiment procedure

D-EXP-1: Every logged run starts with a cold restart (Онлайн → Перезапуск (холодный)) before F5.
Reason: a warm restart re-initializes declared values, and Write Values does not reset the edge detectors or latched timestamps.
Status: AGREED. Restart type confirmed by the user for runs 04, 05, and 07. Run06 session B is not confirmed (see section 10, U-1).

D-EXP-2: Only three declarations change between runs: iFault, iFaultSensor, diInjectCycle. No other code changes during the experiment series.
Status: AGREED.

D-EXP-3: Injection cycle is chosen per run so the fault creates a clean spurious edge:
- Stuck-ON while the real sensor is FALSE creates a rising edge at the injection cycle.
- Stuck-OFF while the real sensor is TRUE creates a falling edge at the injection cycle.
Runs: run04 at 150 (agreed), run05 at 275 (proceeded after user agreement), run06 at 350 (agreed), run07 at 475 (agreed). Run02 at 300 and run03 at 300 were set before this rule was written. Run03 at 300 is a no-artifact case.
Refined 2026-11-29: the artifact depends on the healthy state of the sensor in the scan before injection (R for stuck-ON if that state is FALSE; F for stuck-OFF if it is TRUE). Verified 120 of 120 in the Python sweep.
Status: AGREED per run. The general rule is tested by the sweep (D-PLANT-8).

D-EXP-4: run04a (S2 stuck-ON at 300) was a trial, not agreed in advance. Its injection coincided with the healthy S2 falling edge.
Status: RECORDED as MASKED. Not used as a detection result. Kept as evidence for RQ1.

D-EXP-5: The online-change message (Онлайн-замена выполнена) is recorded as "not visible" when it is not shown. Run04, run05, and run07 were recorded this way. Ctrl+F7 with no code change does nothing, and the status bar shows Программа не изменилась.
Status: RECORDED.

D-EXP-6: All values in the log come from screenshots or the user's direct reading. No value is filled from memory. Missing values are written as "not recorded".
Status: DECIDED.

---

## 3. Plant model and research design

D-PLANT-1: Product period is 501 scans (see D-src-2).
Status: DECIDED.

D-PLANT-2: RQ2 and RQ3 are confounded in the current model. Speed and cycle time enter only through their product (rSpeed_mm_s × rCycleTime_s, the distance per scan). Changing the CODESYS task interval changes nothing, because the model counts logical scans. As built, the model cannot show an effect of scan-cycle time on accuracy or delay.
Status: OPEN. Options for the user:
(a) Add a mechanism that makes scan time matter, such as a sensor sampling delay or timing jitter. This is a code change and needs approval.
(b) Treat RQ3 in the Python mirror with an explicit assumption, and state in the paper that the CODESYS model does not test it.
(c) Another option proposed by the user.
Needed before the RQ3 stage.

D-PLANT-3: bP1Pass is hard-coded for 200 mm/s. It must not be used as a fault detector in speed tests.
Status: DECIDED.

D-PLANT-4: Repetitions. The model is deterministic, so identical runs give identical results. Variation comes from injection cycle, sensor, fault type, speed, and method. Identical runs are not presented as replicates.
Status: PROPOSAL. Awaiting user agreement.

D-PLANT-5: Speed range for the speed tests: 100, 125, 200, and 250 mm/s. Derived values:
- ON duration: 100, 80, 50, 40 scans.
- S1 to S2 gap: 400, 320, 200, 160 scans.
- Nominal S1 rise and fall: 100/200, 80/160, 50/100, 40/80.
Each speed needs its own nominal values, documented before its runs.
Status: OPEN. Needs approval, and a code change to rSpeed_mm_s. Needed before the speed stage.

D-PLANT-6: Threshold policy under speed change. Option A: fixed thresholds from baseline speed, for the main RQ2 test. Option B: scaled thresholds (tau = 400 mm / v), as a clearly labelled secondary experiment.
Status: PROPOSAL. Awaiting user agreement. Needed before the speed stage.

D-PLANT-7: Delayed fault. Proposed range 0 to 99 scans, with a 100-scan shift buffer per sensor. This is a code addition.
Status: OPEN. Needs approval before any build.

D-PLANT-8: Injection-time sweep. Injection cycles 25 to 500 in steps of 25 (20 values), for S1, S2, S3, each stuck-ON and stuck-OFF (120 scenarios), each run for 3000 scans through B1 and B2 in the Python mirror. Six scenarios are checked in CODESYS against the Python results after the B1 and B2 blocks are built (see D-IMPL-1).
Status: AGREED by user (2026-11-29). Sweep run: see section 4 (RECORDED). The six-scenario CODESYS check is pending D-IMPL-1.

D-IMPL-1: Build B1 and B2 in CODESYS as separate function blocks. Each reads only the observed signals (bS1_Obs, bS2_Obs, bS3_Obs), and PLC_PRG is otherwise unchanged. This is a code change.
Status: OPEN. Awaiting an explicit yes or no from the user.

---

## 4. Logging, analysis, and methods mirror

D-LOG-1: The experiment log uses the 22-column format in experiment_log.csv. Column names are the reference for the Python analysis.
Status: DECIDED.

D-LOG-2: A Python mirror of the plant and the methods writes one CSV row per run. CODESYS remains the reference. The mirror must match CODESYS on a sample of runs before bulk results are used.
Status: AGREED by user (2026-11-29). Plant mirror: mirror.py, 63 of 63 PASS against recorded runs. Methods mirror: methods.py, self-test 8 of 8 PASS against recorded first alarms. CODESYS sample check pending D-IMPL-1.

D-LOG-3: Metric definitions. AGREED by user (2026-11-29).
- Detection rate = detected scenarios / all faulty scenarios.
- Isolation accuracy = correct / detected, reported for Rule-E (primary) and Rule-O (secondary). Ambiguous outcomes count as wrong.
- Delay is reported for all detections, and separately for detections with delay above 0. The second is the primary measure, because delay 0 comes from the injection artifact.
- Accuracy on committed answers (answers that are not ambiguous) is reported alongside the headline accuracy.
- False-alarm rate: see the RECORDED result below.

RECORDED (2026-11-29): methods.py sweep results, 120 scenarios, output in methods_output.txt and sweep_results.csv.
- Artifact at injection matches the rule: 120 of 120.
- B1 detected: 120 of 120 (first alarm at injection, delay 0: 38). Rule-E correct among detected: 82 of 120. Rule-O correct: 38 of 120.
- B2 detected: 120 of 120 (first alarm at injection, delay 0: 21). Rule-E correct among detected: 104 of 120. Rule-O correct: 57 of 120.
- Baseline F0 over 3000 scans: B1 alarms 0, B2 alarms 0.
Note: every stuck fault is detected by both methods, so detection alone does not separate them. Differences appear in isolation and delay. The delayed-fault and speed tests are expected to produce misses.

RECORDED (2026-11-29): healthy false-alarm check, false_alarm.py, 50,000 scans (99.8 products), Python mirror.
- B1 alarms: 0. B2 alarms: 0. B3 alarm: none.
- Per-product false-alarm rate: 0 of 99.8. 95% upper bound about 3% (rule of three).
- Caveat: the model has no noise, so this shows no false alarms under ideal timing only. Timing tolerance under real jitter is tested with the speed stage (D-B2-1).

---

## 5. Diagnosis method B1 (sequence-based)

D-B1-1: Rule-E is the primary isolation rule (blame the sensor whose expected edge did not come). Rule-O is secondary, reported for comparison (blame the sensor whose unexpected edge arrived).
Status: AGREED by user (2026-11-29). Fixed before any Python result is seen.

D-B1-2: Edges that occur in the same scan are processed in the order of the expected sequence E = [R1, F1, R2, F2, R3, F3].
Status: DELEGATED to the assistant (2026-11-29) and fixed. Chosen because:
(a) on a healthy plant, E-order is the physical order in which products reach the sensors (upstream first);
(b) it does not depend on how the PLC program is written;
(c) it is the rule already in the B1 specification.
Sensitivity to report: in run02, E-order gives first alarm "expected F2, observed R1" (Rule-E blames S2, wrong). Processing F2 first would give "expected R3, observed R1" (Rule-E blames S3, wrong). Rule-E is wrong either way on run02, so the choice does not change the correctness of Rule-E on this run. Report this in the paper.

D-B1-3: Isolation and detection delay use the first alarm of each run only. All alarms are counted and reported as a secondary measure.
Status: DELEGATED to the assistant (2026-11-29) and fixed. Chosen because:
(a) the first alarm is the first observable symptom of the fault;
(b) later alarms depend on how the sequence resynchronised, so they mix the fault with the method's own recovery;
(c) fixing the rule before results prevents choosing whichever alarm gives the best answer.

B1 verification (2026-11-29): b1_check.py matches the hand predictions on all 8 faulty and baseline runs (8 of 8 PASS).

---

## 6. Diagnosis method B2 (timer-based)

D-B2-1: tol = 0 scans for the main B2 test. Reason: the model is ideal, so a healthy product must match exactly, and any alarm on a healthy run is a true false alarm. Revisit when the speed stage needs a documented tolerance.
Status: AGREED by user (2026-11-29).

D-B2-2: ON_LONG is raised at the start edge + 51 scans. MISSING_R2 and MISSING_R3 are raised at their start edge + 201 scans. Both with tol = 0. Reason: these are the earliest scans at which the timeout proves the timing wrong.
Status: AGREED by user (2026-11-29).

D-B2-3: A new rising edge of a sensor restarts that sensor's ON timer. A new R1 restarts gap timer 12. A new R2 restarts gap timer 23. Alarms already raised are kept. Reason: a new rising edge means a new product has started, so the old timer no longer applies.
Status: AGREED by user (2026-11-29).

D-B2-4: Isolation and detection delay use the first alarm of each run only. All alarms are counted and reported as a secondary measure. Same reasons as D-B1-3.
Status: DELEGATED to the assistant (2026-11-29) and fixed.

D-B2-5: Within a scan, timeouts due at that scan are evaluated first, then the scan's edges are processed in the order of E = [R1, F1, R2, F2, R3, F3], the same as D-B1-2. Each edge checks its timer before restarting the timer it starts. Reason: this makes same-scan ordering deterministic.
Status: DELEGATED to the assistant (2026-11-29) and fixed.

D-B2-6: Gap timer 31 is started by the falling edge of S3 (the end of a product), with a nominal gap of 51 scans and a timeout at 52 scans. It raises GAP31 if R1 arrives out of window, and MISSING_R1 at the timeout. Product 1's first R1 is not checked, because no reference exists before it. Reason: without this timer, B2 cannot detect a missing first-sensor edge at all, so run03 (S1 stuck-OFF) would never raise an alarm.
Status: DELEGATED to the assistant (2026-11-29) and fixed.

D-B2-7: B2 isolation uses Rule-E primary and Rule-O secondary, the same as B1 (D-B1-1). Rule-E is correct on 5 of 7 faulty runs and Rule-O on 6 of 7 (verified in b2_check.py). The rule is not changed because of these results. Both rules are reported, and the paper states the difference and its cause (gap alarms caused by injection artifacts on a neighbouring sensor).
Status: DELEGATED to the assistant (2026-11-29) and fixed.

B2 verification (2026-11-29): b2_check.py matches the hand predictions on all 8 first-alarm rows. Baseline run01b gives 0 false alarms over 3000 scans. Early false alarms from injection artifacts (run04 MISSING_R3 at scan 351, run07 MISSING_R1 at scan 527) are recorded in diagnosis_methods_spec.md, section 11.6. They are excluded from isolation and delay by D-B2-4.

---

## 6a. Diagnosis method B3 (combined)

D-B3-1: B3 raises an alarm only when both B1 and B2 have raised one. Its first alarm is the later of the two first-alarm scans.
Status: AGREED by user (2026-11-29) for the rule (proposal C). The timing rule (later of the two) is DELEGATED to the assistant (2026-11-29) and fixed.

D-B3-2: B3 names a sensor only when B1 and B2 name the same sensor. Otherwise the isolation is "ambiguous", counted as wrong.
Status: AGREED by user (2026-11-29) (proposal C). Fixed before the B3 result was seen.

D-B3-3: Rule-E is primary and Rule-O is secondary, as for B1 and B2.
Status: DELEGATED to the assistant (2026-11-29) and fixed.

RECORDED (2026-11-29): b3_sweep.py output, 120 scenarios, saved as b3_output.txt and b3_results.csv.
- Detected: 120 of 120 (first alarm at injection, delay 0: 6). Matches the prediction.
- Rule-E correct among detected: 70 of 120. Ambiguous (counted as wrong): 46.
- Rule-E committed answers (not ambiguous): 74. Correct among committed: 70 (95%). Wrong among committed: 4.
- Rule-O correct among detected: 32 of 120. Ambiguous (counted as wrong): 88. Committed answers: 32, all correct.
- Baseline F0 over 3000 scans: B3 alarm none.
Note: B3 is more cautious than B1 and B2. It gives fewer answers, and nearly all of its committed answers are correct. The paper reports both the headline accuracy and the accuracy on committed answers, as set in D-LOG-3.

---

## 7. Diagnosis method P (time-gap fingerprint)

Status: NOT STARTED. Needs its own specification and decisions (per-product features, fingerprint table, classification rule, thresholds) before coding. Its main purpose is to test RQ1 and RQ2 against B1, B2, and B3.

---

## 8. Code changes approved

C-1 (2026-11-29): Restore two disabled lines in PLC_PRG implementation: the diGlobalCycle increment and bRun := bStartSystem. Restored to the version that passed P1. Build confirmed with 0 errors.
Status: AGREED by user and DONE.

C-2 (2026-11-29): Declaration value changes for runs 02 to 07, as listed in D-EXP-2.
Status: AGREED and DONE (per run).

No other code change has been approved. D-IMPL-1 (section 3) is pending.

---

## 9. Literature and publication

D-LIT-1: Scope of the literature review (sources and search topics).
Status: OPEN. Needed before the literature stage.

D-JRN-1: Target journal and its submission requirements.
Status: OPEN. Needed before the writing stage.

---

## 10. Records of uncertainty

U-1: Run06 session B: restart type not confirmed by the user. The session's readings match session A, so the result is kept, and the uncertainty is stated in the log notes.
Status: RECORDED.

U-2: Run03 second snapshot (cycle 5104): restart method not recorded. A clean re-run is recommended (see handover v4, section 13).
Status: RECORDED. Optional re-run pending user decision.

U-3: Run02 diCycle at injection was not recorded.
Status: RECORDED.

U-4: Product count after injection was not recorded for runs 02 to 07. The "about 80 products" figure for run04 is an estimate.
Status: RECORDED.
---

## 11. Reproducibility (S0, 2026-12-08)

D-REPRO-1: The reproducibility work (parameter `scans`, tests, Makefile, results.json) is kept on its own commits so that the baseline (tag `v0.9-baseline`) can be compared with every later state.
Status: AGREED (2026-12-08).

D-REPRO-2: All existing numbers of the paper are recomputed from the code into `results/results.json` (`src/export_results.py`). The output is deterministic (two runs are byte-identical). Gate S0 = `pytest` passes, `src/reproduce_paper.py` gives 57 of 57, and `results.json` is unchanged by any later change that is meant to leave the ideal model alone (acceptance test of D-NOISE-1). Retrospective analyses (B0, all-phase sweep, oracle) are labelled POST HOC in the paper.
Status: AGREED (2026-12-08).

D-REPRO-3: `simulate(fault, sensor, inject, scans=None)` takes the run length as a parameter. The earlier practice of overwriting the module constant `methods.SCANS` from `false_alarm.py` is removed. Default behaviour (3000 scans) is unchanged; all stored outputs are reproduced (CSV files differ only in line endings; `results/b2_check_output.txt` carries a stale header, "revision 7", which is not changed).
Status: AGREED (2026-12-08).


---

## 12. S1 pre-specification for the English article (drafted and agreed 2026-12-08)

Rule: Group A entries are POST HOC (the idea and the prototype result were seen in the master plan before the entry was written); the paper must call them exploratory. Group B entries are pre-registered: written before any run of the experiment. Status of this section: AGREED on 2026-12-08, on the author's written instruction to make the whole project ready ("let's go ahead"), with the four edits listed in D-S1-2. The author may veto any entry by a new dated entry; nothing here is externally time-stamped yet (see D-S1-2, edit 3). Honest execution log: the ideal-model analyses of Group A (B0, all-phase sweep, two-period check, oracle) were written and run in the working copy BEFORE this section was committed; they are post hoc anyway. No noise code (Group B) existed and no noise run had been made when this section and protocol/seeds.json were committed.

D-S1-1: Delegated parameter choices. On 2026-12-08 the author asked the assistant to decide the open parameters. Chosen values: (1) FA_max = 1 false alarm per 1000 products, about one per 84 minutes of continuous operation (one product = 501 scans = 5.01 s); (2) sweep range 2..501 with the two-period check (D-SWEEP-2, D-SWEEP-3); (3) speed experiment skipped for now; (4) physical justification of the noise ranges still has to be supplied by the author [AUTHOR ACTION]; (5) no extra comparator (B2 with local-alarm priority) unless the supervisor asks. The author may change any of these before S2 code is written, by a new dated entry.
Status: DELEGATED.

### Group A: post hoc (exploratory)

D-B0-1: Baseline B0 (sensor-local watchdog) raises only the alarms of B2 that involve one sensor: ON_LONG_k, ON_SHORT_k, MISSING_R1, MISSING_R2, MISSING_R3. Definitions, nominal times and tolerance are exactly those of B2 (D-B2-1 to D-B2-5, tol = 0 in the ideal model). B0 is not claimed as a new method; it is B2 without its two-sensor alarms.
Status: AGREED (2026-12-08). POST HOC (first seen in the master plan).

D-B0-2: GAP12, GAP23 and GAP31 are excluded from B0, because each compares two sensors and therefore blames a sensor through an inference, not through that sensor's own signal.
Status: AGREED (2026-12-08). POST HOC.

D-B0-3: B0 uses the first alarm of each run only (as D-B1-3, D-B2-4). Suspect sensor by Rule E (the sensor owning the wrong ON duration or the missing edge). Rule O is not defined for MISSING alarms and is not reported for B0. Detection delay is measured from injection and from first visibility, as in D-LOG-3.
Status: AGREED (2026-12-08). POST HOC.

D-SWEEP-2: Primary grid of the all-phase sweep = every injection scan t_f = 2, 3, …, 501 (500 values; one full product period of 501 scans; 3 sensors × 2 fault levels = 3000 scenarios). t_f = 1 is excluded because edge detection needs a previous scan. The earlier grid 2…500 (1497 scenarios per fault level) and the 20-point grid stay as secondary comparisons. Reason for 501: the earlier grid left out one phase of the period.
Status: AGREED (2026-12-08). POST HOC (the 2…500 sweep was already run; the extension to 501 was suggested by the plan).

D-SWEEP-3: The claim "the system is periodic with period 501, so one period is enough" is NOT assumed. The algorithms have a start-up transient (the first R1 of a run is not checked, D-B2-4; the first alarm may fall in the second product). Therefore a check is registered: repeat the sweep for t_f = 2…1002 (two periods) and report, for each algorithm and fault level, whether the correct/incorrect outcome at t_f and t_f + 501 is the same. Any difference is reported and explained, not removed.
Status: AGREED (2026-12-08). Pre-specified as a check; the result was unknown when it was written.

D-ORACLE-1: The oracle diagnoser (S3) keeps all hypotheses (sensor k, level φ, start time t_f) plus "healthy" that are consistent with the observed signals up to the current scan; the healthy phase is known. It reports t_det (first scan where "healthy" is eliminated) and t_loc (first scan where all surviving faulty hypotheses name the same sensor). Delay is split into a physical part (fault not yet visible, t_vis − t_f) and an algorithmic part (t_alarm − t_vis). In the ideal model the prototype gave t_loc = t_vis in 120/120 scenarios, so this result is POST HOC and is reported as a benchmark, not as a finding. The oracle becomes informative only under timing deviations (see D-ORACLE-2).
Status: AGREED (2026-12-08). POST HOC for the ideal model.

### Group B: pre-registered (before any noise run)

D-NOISE-1: Tolerance τ (scans) is added to B0 and B2; default τ = 0. Definitions: ON_LONG at start + ON_NOM + τ + 1; ON_SHORT if the ON duration is < ON_NOM − τ; a gap alarm (GAP12/23/31) if |elapsed − nominal| > τ; MISSING_R2/R3 at nominal + τ + 1; GAP31 and MISSING_R1 windows are widened by the known maximum extra gap G_max between products. B1 has no timers and is unchanged. **Acceptance test for the code change, fixed now:** with τ = 0 and no noise, results.json must be unchanged (all baseline numbers identical). If it is not, the change is rejected.
Status: AGREED (2026-12-08). Pre-specified (no noise code existed when this was committed).

D-NOISE-2: Noise model and levels (Python mirror only; CODESYS verification covers the ideal model). Primary experiment: τ ∈ {0, 1, 2, 3, 5, 8, 12, 20} × edge jitter σ_j ∈ {0, 0.5, 1, 2, 4} scans (40 cells). Secondary, one factor at a time with τ = 0 and τ = best primary value: speed variation σ_v ∈ {0, 1 %, 3 %}; sensor delay d_k ∈ {0, 1, 3} scans; random extra gap G ∈ {0, 10, 50} scans. Three combined settings: *weak* (σ_j 0.5, σ_v 0, d 0, G 0), *realistic* (σ_j 1, σ_v 1 %, d 1, G 10), *strong* (σ_j 2, σ_v 3 %, d 3, G 50). **Dropped:** the "scan time T" factor — by D-PLANT-2 it enters only through v·T and duplicates the speed experiment. One scan = 10 ms = 2 mm at 200 mm/s, so σ_j = 1 scan = 10 ms. The physical justification of these ranges (sensor datasheets, PLC input-filter times) must be supplied and cited by the author before the results are interpreted. **[AUTHOR ACTION] [VERIFY]**
Status: AGREED (2026-12-08). Pre-specified (no noise code existed when this was committed).

D-NOISE-3: Protocol. Healthy runs: ≥ 10 000 products per configuration; false alarms reported per 1000 products with a Wilson 95 % interval. Faulty runs: ≥ 500 per (sensor × level × configuration), t_f uniform over the product period; random seeds fixed in a file committed before the runs (base seed 20261208, one seed per configuration index). Paired comparisons between algorithms on identical runs: exact McNemar test. Delay: median with bootstrap 95 % interval (10 000 resamples). With 40 cells, only the headline claim of D-NOISE-4 is tested formally; the rest are reported as estimates with intervals, not filtered by p-values.
Status: AGREED (2026-12-08). Pre-specified (no noise code existed when this was committed).

D-NOISE-4: Decision rule for the story (set before any noise result exists). FA_max, the largest acceptable false-alarm rate, is set to 1 per 1000 products (value chosen by the assistant on delegation, see D-S1-1; the author may veto it before S2 code is written) (≈ one false alarm per 84 minutes of continuous operation, since one product = 501 scans = 5.01 s). "B0 dominates in a cell" means: its false-alarm rate ≤ FA_max, its stuck-ON isolation accuracy ≥ 99 %, and it is not worse than B1 or B2 on stuck-ON isolation (McNemar). Branch 1 (Part D tree): B0 dominates in the *realistic* setting for at least one τ. Branch 2 (trade-off): in the *realistic* setting no τ gives FA ≤ FA_max with isolation ≥ 99 %, or B2/B1 beat B0. Branch 3 (mixed): anything else. The branch is chosen by this rule, then discussed with the supervisor in S5; the rule is not changed after the results.
Status: AGREED (2026-12-08). Pre-specified (no noise code existed when this was committed). FA_max is DELEGATED (D-S1-1).

D-NOISE-5: Closes the open noise/plant decisions: D-PLANT-2 → resolved by dropping the T factor (D-NOISE-2). D-PLANT-7 (delayed fault) → replaced by the sensor-delay factor d_k, no change to the CODESYS plant. D-PLANT-5 and D-PLANT-6 (speed tests) → NOT in the primary study; skipped for now (delegated choice, D-S1-1); may be reopened later with a new entry if time permits.
Status: AGREED (2026-12-08).

D-SCOPE-1: Claims policy. (1) No claim of a new diagnostic algorithm. (2) No claim of "PLC-level" validation unless the algorithms run in CODESYS and the hold-out check of S6 is done; otherwise the paper is a *simulation study*. (3) Group A analyses are labelled exploratory in the text. (4) No priority claim ("for the first time") without the extended, documented literature search of S7.
Status: AGREED (2026-12-08).



### Added on 2026-12-08 before any noise code (implementation details and the four edits)

D-S1-2: Four edits to the S1 proposal, accepted together with the agreement of this section. (1) The false-alarm criterion of D-NOISE-4 uses the UPPER end of the Wilson 95 % interval, not the point estimate (D-NOISE-7). (2) Thresholds are chosen on separate TUNING runs and confirmed on fresh TEST runs with different seeds (D-NOISE-7, protocol/seeds.json). (3) "Pre-registered" is NOT claimed in the paper unless the text of this section is deposited externally (for example on OSF) before the results are made public; until then the paper says "pre-specified in the project repository before the noise experiments were run" and gives the commit. The author must push the commit that contains this section, and should deposit this section on OSF [AUTHOR ACTION]. (4) The physical basis of the noise ranges (D-NOISE-2) is NOT yet supplied: until the author supplies and cites it, the paper must call the ranges illustrative and uncalibrated, and must not call any setting "realistic" without that qualification [AUTHOR ACTION] [VERIFY].
Status: AGREED (2026-12-08).

D-NOISE-6: Implementation details of the noise model, fixed before any noise run. Python mirror only (D-NOISE-2).
(a) Plant. Product i has speed multiplier v_i = max(0.5, 1 + sigma_v * Z) (Z standard normal; v_i = 1 when sigma_v = 0). Its position after d scans is 2 * v_i * d mm. Sensor k is ON for the scans d with p_k <= 2 * v_i * d < p_k + 100 (p = 100, 500, 900 mm). The product is on the belt for d = 1 .. floor(1000 / (2 * v_i)), followed by one reset scan (all sensors OFF), then by an extra gap of g_i ~ uniform integer on 0..G scans (all sensors OFF), then the next product starts. With v = 1 and G = 0 this is exactly the mirror (period 501).
(b) Edge jitter. Every rise and every fall of every sensor window is moved by an independent integer round(sigma_j * Z) scans. If the moved fall is not later than the moved rise, the window is set to one scan.
(c) Sensor delay. Sensor k has a fixed delay delta_k, drawn once per run, uniform on the integers 0..d (d = level of the factor; independent for the three sensors; the same for its rises and falls).
(d) Fault injection as in the ideal model: from scan t_f on the observed signal of the faulty sensor is constant (stuck-ON = TRUE, stuck-OFF = FALSE). Edges are taken from the observed signals; the edge memory starts FALSE.
(e) Faulty run. The injection scan is t_f = 1002 + u with u uniform on 0..500 (third nominal product slot, so that the start-up transient D-SWEEP-3 is over). The run ends at the first alarm of the algorithm or at scan t_f + 1503, whichever comes first. The first alarm of the run is used (D-B1-3, D-B2-4, D-B0-3). An alarm before t_f counts as a first alarm of the run (it is a false alarm that also spoils isolation).
(f) Healthy run: 10 000 products as in (a), no fault.
(g) Algorithms with tolerance (D-NOISE-1). B1 is unchanged. B2 and B0 use tau and G_max (= G of the configuration, known to the algorithm): ON_LONG at start + 50 + tau + 1; ON_SHORT if the ON duration < 50 - tau; GAP12 and GAP23 if |elapsed - 200| > tau; MISSING_R2 and MISSING_R3 at 200 + tau + 1 after the previous rise; GAP31 if elapsed < 51 - tau or elapsed > 51 + tau + G_max; MISSING_R1 at 51 + tau + G_max + 1 after F3. Each algorithm is implemented twice (a scan-by-scan reference and a fast event-driven version) and the tests require identical alarms.
(h) Metrics. False-alarm rate = number of healthy product slots in which at least one alarm is raised, divided by the number of products, reported per 1000 products with the Wilson 95 % interval. Isolation accuracy (per algorithm, per fault level) = fraction of ALL faulty runs of that level in which the first alarm of the run names the true sensor by Rule E (B3 is not part of the noise study); no alarm in the window counts as not correct. Detection rate = fraction with a first alarm at or after t_f. Delay = first alarm scan - t_f over runs with a first alarm at or after t_f; median with a bootstrap 95 % interval (D-NOISE-3).
(i) Configurations and their order are in protocol/seeds.json. The tolerance grid is tau in {0, 1, 2, 3, 5, 8, 12, 20}; every configuration is evaluated for every tau on the SAME generated runs (paired). "Weak" is configuration 1, "realistic" is configuration 11, "strong" is configuration 12. The primary 40-cell experiment of D-NOISE-2 is configurations 0..4 (sigma_j in 0, 0.5, 1, 2, 4) x the tau grid.
Status: AGREED (2026-12-08). Pre-specified.

D-NOISE-7: Tuning, test and the exact decision rule (amends D-NOISE-4 and D-NOISE-3). Each configuration is generated twice with different seeds (protocol/seeds.json): TUNING runs (10 000 healthy products; 500 faulty runs per sensor and level) and TEST runs (10 000 healthy products; 1000 faulty runs per sensor and level). Criterion FA-OK for an algorithm at a given tau: the upper end of the Wilson 95 % interval of its false-alarm rate is <= FA_max = 1 per 1000 products. Choice of tau on the tuning runs only, in the realistic setting: tau_0 = the smallest tau for which B0 is FA-OK and has stuck-ON isolation accuracy >= 99 %; tau_2 = the smallest tau for which B2 is FA-OK (if none, the tau with the lowest false-alarm rate). B1 has no tau. B0 DOMINATES in the realistic setting if, on the TEST runs at tau_0: B0 is FA-OK, B0's stuck-ON isolation accuracy is >= 99 %, and B0 is not significantly worse than B1 and than B2 at tau_2 on stuck-ON isolation (exact McNemar test on the paired test runs; "significantly worse" = more discordant pairs against B0 and two-sided p < 0.05). Branch 1: B0 dominates. Branch 2: no tau_0 exists on the tuning runs, or B0 fails a condition on the test runs, or B1 or B2 is significantly better than B0. Branch 3: anything else. Everything else (all other cells) is reported as estimates with intervals and is not tested. The rule is not changed after the results.
Status: AGREED (2026-12-08). Pre-specified.

D-ORACLE-2: The oracle diagnoser is NOT run under timing noise in this version of the study. Reason: it needs a hypothesis space that includes the noise parameters, which is a separate piece of work. The oracle is reported only as an ideal-model benchmark (D-ORACLE-1). May be reopened by a new entry.
Status: AGREED (2026-12-08).

D-HOLD-1: Not written and not done: no hold-out check of the Python results in CODESYS (S6) is made in this version. By D-SCOPE-1 (2) the paper is therefore a simulation study and must not claim PLC-level validation of B0, of the tolerances or of any noise result.
Status: AGREED (2026-12-08).

D-NOISE-8: Clarification of the branch rule of D-NOISE-7 (written before any noise run; the text of D-NOISE-7 does not make the three branches exhaustive and distinct). Branch 1 = B0 dominates (all conditions of D-NOISE-7 hold on the TEST runs). Branch 2 = no tau_0 exists on the TUNING runs in the realistic setting, OR B1 or B2 is significantly better than B0 on stuck-ON isolation on the test runs. Branch 3 = tau_0 exists and B0 is not significantly worse than B1 and B2, but B0 fails the false-alarm condition or the 99 % isolation condition on the TEST runs (tuning not confirmed). Test of "significantly worse" and "significantly better": exact two-sided McNemar test, p < 0.05, on the paired stuck-ON test runs, comparing B0 at tau_0 with B1 and with B2 at tau_2. Ties and test results with p >= 0.05 count as "not significantly different". A pre-fault alarm (alarm before t_f) makes the run "not correct" (D-NOISE-6 e, h).
Status: AGREED (2026-12-08). Pre-specified.
