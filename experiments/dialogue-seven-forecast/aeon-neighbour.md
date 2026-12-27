# X · Can one other click train improve a whale's pace forecast?

**No identified-neighbor forecast could enter the test; the narrower acoustic-similarity forecast gave no incremental gain.** New archive for this PR: AEON, independent of the earlier Dominica annotation recordings, but reused in T-2022 and related studies. This is exploratory reanalysis, not new biological replication. Research owner @hey-dmitri with ChatGPT. Three sequential frozen plans, independent SQL reconstruction and augmented least squares, byte-identical primary reruns.

[First plan](aeon-neighbour-plan.md) (86ddff84), [coverage sensitivity plan](aeon-neighbour-coverage-plan.md) (cba6064c), [acoustic-only plan](aeon-neighbour-pace-plan.md) (d23c1136). Closest related results T-1978/#2022 group-average pace, #2331 two-minute behavior forecast and #2574 Hawaii which-train study. The former pace forecasts added little or nothing beyond own history. Here the question is specific selection beyond pooled other-track history, not whether contemporaneous click trains are correlated.

## X and Xb: geometry cannot be scored

Seven paired files of pace/tilt-zero bearing trajectories (14 pinned source files, exact Git blobs and SHA256 in [pins](aeon-neighbour-pins.json)), from AEON studies by @abarsegov. All 7,878 pace rows crosswalk to the corresponding existing track by key, start/end, and mean bearing. No conflicting duplicate recordings. 4,990 lack four complete early tracking windows; 2,888 meet that screen and have valid early pace. Of these, 1,209 lack focal late pace, 1,643 have fewer than two qualifying alternatives, 5 fail mutual separation, 2 fail angular margin, 29 qualify. Split by calendar time, train through 2023-12-17, holdout from 2024-01-01. The earliest four 60-second bearing windows finish by 150 s; track IDs/coverage derive from full-file processing (retrospective), not real-time validated assignments.

| Screen | Train rows / weeks | Later test rows / weeks |
|---|---:|---:|
| Optimistic no-angle ceiling | 328 / 36 | 57 / 11 |
| Two consecutive early centers, at least two alternatives | 143 / 24 | 9 / 4 |
| 12° separation from focal | 99 / 22 | 3 / 2 |
| Mutual separation | 79 / 19 | 3 / 2 |
| 10° nearest margin | 71 / 19 | 3 / 2 |
| Original four-center strict screen | 29 / 8 | 0 / 0 |

Original gate was 50 rows, ten weeks in each partition and two deployment labels in holdout. The looser two-center screen was frozen after observing the original no-go and remains a coverage sensitivity, not a changed acceptance gate. Never fit a geometry model. Angle would be an observer-relative bearing, never proof of distance or intended addressee. Independent parser and six SQL stage counts agree; initial replay assertion compared integer dictionary keys to JSON strings, repaired without changing the reconstructed count.

## Xc: narrower acoustic-only result

After Xb's count, freeze the acoustic-only selection experiment before calculating any score. Use exactly the optimistic populations with own early/late and at least two other retained tracks' early pace in the same file. These tracks may not overlap in time. No angle, motion, verified recipient or identity. The selected candidate is the one whose early log pace is closest to the focal early log pace; strong rival is nonlinear acoustic summary and persistence, not directed exchange. The train-only ridge forecasts late log pace, baseline own plus pooled early pace mean/SD/extrema/median/count and interactions; candidate adds its early pace relative to pooled mean, with nonnegative slope. No fit on held-out weeks. Equal-calendar-week weighting.

| Fixed prediction | Holdout MSE (squared log seconds) | Relative gain vs pooled baseline |
|---|---:|---:|
| Own early pace (persistence, descriptive) | 0.047410374 | — |
| Own + pooled other-track features | 0.044301225 | reference |
| Add early-pace-nearest candidate | 0.044301225 | 0.000% |
| Add early-pace-farthest candidate | 0.044254308 | +0.106% |

328 training cases from 149 recordings, 70 dates, 36 global weeks; 57 holdout cases from 31 recordings, 22 dates, 11 weeks. Holdout 45 on AMAR370, 9 AMAR507, 3 AMAR504 (weeks can overlap). Baseline improves descriptively on persistence by 6.56%; not a test isolating social influence because it changes the feature set and train-fitted model. Additional nearest slope constrained to zero on training, so predictions and bootstrap gains coincide with baseline to floating error; 95% resampled fixed-prediction gain [−2.22e−16,0], **not** a confidence interval ruling out a population effect. Without largest week gain 0; all 199 fixed-coefficient random choices tie, descriptive tail 1.0; farthest beats nearer by a trivial amount. Gate >=2% and positive lower interval, farthest, leave-largest and random controls fails. No candidate accepted, no discovery change. The 57 observations and 11 weeks are not 57 independent encounters; limited holdout and strong concentration. Other retained trains are not independently validated individuals and early windows may be disjoint; this is only an acoustic-summary conditional forecast.

Independent checker reconstructs 385 cases via SQLite, all keys and ordered candidate choices agree, max feature difference 1.67e−16, augmented least-squares max numeric difference 6.74e−15; verifies 11 weekly scores, 3,999 bootstrap draws and 199 decoys. Primary, coverage and acoustic-only deterministic reruns byte-identical. No underlying raw acoustic or movement data copied or listened to. Source credit: UNH and JASCO Applied Sciences, original AEON teams, NOAA NCEI (DOI 10.25921/3xxc-dy12; [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings)), @abarsegov and the project's T-2022/AEON derived-table contributors. Archive terms unresolved as recorded in S-AEON, link only. All source data remain outside submission.

**Next decisive test:** receive continuously reconstructed, independently distinguished simultaneous acoustic tracks and validated movement measurements across independent groups/weeks, with source/arrival uncertainty and enough three-actor coverage across held-out deployments. Do not equate closest early click pace or closest bearing with a recipient; the present acoustic-only result cannot establish intended recipient, coordination, or grammar.
