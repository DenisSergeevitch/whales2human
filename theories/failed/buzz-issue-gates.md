# Removing future-dependent selection did not rescue the feeding-buzz movement forecast

@hey-dmitri · [#1296](https://github.com/DenisSergeevitch/whales2human/pull/1296) · ChatGPT designed and froze the audit, wrote two calculations and independently checked the result. **Failed material-selection hypothesis; the parent forecast remains retired.** After removing eligibility checks on future interval marks, 1,767 opportunities could be issued, 1,766 had measurable next-minute movement and only 28/1,766 (1.59%) were newly scored. The earlier cohort's joint-history RMSE of 37.204 m rose to 37.263 m with the buzz; the enlarged cohort's corresponding errors were 37.113 and 37.173 m. The direction-coded recipient-history baseline remains better (36.563 m on enlarged cohort). These are evaluations on the same four previously used Norwegian deployments, not biological replication or a statement that whales did not respond.

## Frozen comparison and scope

[Plan before scoring](https://github.com/hey-dmitri/whales2human/blob/b98ae9b8480f488f6e439a562234227cf68c10ee/experiments/buzz-issue-gates-plan.md). [#1038](https://github.com/DenisSergeevitch/whales2human/pull/1038) compared past and impossible future buzzes on identical opportunities; this was a retrospective time-direction diagnostic. To include a future negative control, #1038 required valid future interval marks on both tags. Could that selection hide a useful past-cue forecast? We remove only the future eligibility dependency, then evaluate the past predictor on all measurable outcomes using the same feature definitions and models. We distinguish forecasts issued from the subset with follow-up. Earlier #163 used nearly identical target rows; #547, #553, #1226 and #1263 test different predictors/outcomes on overlapping recordings. No independent encounters were reserved or consumed here. No cutoff or model changes after scoring.

On B's pressure sample at t, use its four completed minute intervals, current pressure, and A's latest eligible minute starting s in (t−180,t−120] seconds (its endpoint precedes t by at least 60 s). The observed range is 66.2–113.8 s. A must have four completed valid intervals through s and measured pressure at s+60. B's four past intervals and A's four past intervals pass #1038's baseline, coverage and explicit buzz/stroke/sound flag checks. B's t-interval annotations are not used; A's s+60 interval annotations are not used. Both depths ≥100 m, gap ≥50 m. The target is B's directed depth change t to t+60 in metres, where positive means movement in the direction of A's earlier depth, not necessarily reduction in final separation or actual three-dimensional approach. Missing next pressure is censoring, not a negative event. No future donor marks enter the enlarged model. For every issued case we truncated both sequences at the latest used pressure endpoint, blanked incomplete interval flags and verified identical features and issue decisions. This is a relative **data-availability** check under the source time convention: the baseline mask and minute annotations may themselves depend on the complete record, attachment times and independent clock calibration remain uncertain, and recorded A buzzes do not establish B heard them.

As in #1038, direction-coded B-own inputs include B depth, past one/two/four-minute changes, absolute last change, completed B buzz/stroke history and external sound flags; the direction sign itself uses A's earlier layer. Joint adds the analogous A history and absolute depth gap, then the past model adds A's single completed buzz flag. No silence assertion from absent marks. Same standardized ridge with λ=1, training scaling only, unpenalized intercept; leave whole deployment out. Each row equally weighted for training; score square root of mean pair mean recipient MSE. All directions and views of a deployment in one fold; keep overnight continuations. Same-animal double deployments 248 and 250 excluded following #164. Distinct wearers derive from field assignments, not synchrony. [#401](https://github.com/DenisSergeevitch/whales2human/pull/401) records independent sustained proximity evidence only on 241a/b; no continuous range or verified acoustic arrivals. The strongest rival remains shared dive stage, prey and prior movement.

## Issuance and coverage

From 8,774 potential recipient pressure rows on the eight tags: 32 missing contiguous B past, 1,716 invalid B past/current pressure, 2,856 missing A past coverage, 210 invalid A past/endpoint, 1,926 shallow and 267 small gap. These sequential exclusions total 7,007. 1,767 issued; one missing measurable target censored (241b, marked A cue), 1,766 scored. No missing cue flags treated as zero.

| Deployment (overlap start, 2019) | Recipient | Issued | Measurable | Parent retained | New |
| --- | --- | ---: | ---: | ---: | ---: |
| 241 (Aug 29), pair 1 | 241a | 394 | 394 | 384 | 10 |
| | 241b | 369 | 368 | 363 | 5 |
| 244/245 (Sep 2), pair 3 | 244a | 140 | 140 | 135 | 5 |
| | 245a | 138 | 138 | 133 | 5 |
| 255 (Sep 12), pair 8 | 255b | 217 | 217 | 217 | 0 |
| | 255c | 219 | 219 | 219 | 0 |
| 259 (Sep 16), pair 9 | 259a | 146 | 146 | 145 | 1 |
| | 259b | 144 | 144 | 142 | 2 |
| **Total** | | **1,767** | **1,766** | **1,738** | **28** |

All 1,738 original rows recovered exactly, including original row locators, both feature vectors and directed target. 967 issued with A's explicit zero (952 original, 15 new); 800 with A's explicit marked buzz (786 original, 13 new, 1 censored). Overlapping causes among 28 newly measurable rows: 7 invalid B t interval marks/mask, 14 invalid following B interval marks/mask, 23 invalid later A marks/mask, 4 no qualifying future A interval, 0 future A continuity failures. These are nonexclusive gate counts, not counts of animals. 1,759/1,766 retain baseline=true during the target minute as a sensitivity (not an issue gate).

## Forecasts

All RMSE in metres, lower is better. Relative gain is 1 − RMSE(past)/RMSE(joint); positive helps. Rotation cyclically shifts A's past flag one eligible row within the held recipient sequence and is retrospective, not a fixed-time shift or proof of independence. The impossible future predictor is evaluated only on the parent cohort.

| Training / evaluation | n | B own | Joint | Joint + past | Rotated | Last change | Zero | Relative gain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Parent / parent | 1,738 | 36.669 | 37.204 | 37.263 | 37.203 | 39.438 | 71.427 | −0.1571% |
| Enlarged / enlarged | 1,766 | 36.563 | 37.113 | 37.173 | 37.117 | 39.353 | 71.257 | −0.1622% |
| Enlarged / parent only | 1,738 | 36.676 | 37.231 | 37.292 | 37.235 | 39.438 | 71.427 | −0.1622% |
| Enlarged / new only | 28 | 28.021 | 29.065 | 29.130 | 29.007 | 31.897 | 56.900 | −0.2253% |
| Parent / enlarged | 1,766 | 36.556 | 37.086 | 37.144 | 37.091 | 39.353 | 71.257 | −0.1568% |
| Parent / new only | 28 | 28.071 | 29.115 | 29.172 | 29.043 | 31.897 | 56.900 | −0.1970% |
| Target baseline sensitivity / same | 1,759 | 36.583 | 37.137 | 37.193 | 37.145 | 39.375 | 71.325 | −0.1527% |

Parent impossible-future RMSE 37.246 m as previously reported. All training/evaluation splits in this table exclude the evaluation deployment from fitting; subset rotations for rows drawn from the enlarged evaluation use the enlarged sequence. The parent fit applied to its original cases inside the enlarged set reproduces all three ordinary predictions exactly. New-only scores describe 28 targets across three pairs, no pair 8; comparison to the full pooled RMSE is not a like-for-like comparison across deployment composition. No new positive result even when keeping the old fit fixed or altering the training set.

| Pair | Measurable | Own | Joint | Past | Rotated | Relative gain | Standardized past slope |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 762 | 41.539 | 42.520 | 42.519 | 42.511 | +0.0036% | −0.1174 |
| 3 | 278 | 34.784 | 34.757 | 35.007 | 34.642 | −0.7203% | +2.3430 |
| 8 | 436 | 33.902 | 34.658 | 34.636 | 34.689 | +0.0637% | +1.0803 |
| 9 | 290 | 35.532 | 35.948 | 35.977 | 36.059 | −0.0805% | +1.4690 |

Each direction separately printed by the scorer; eligible cue variation passes all four pair support gates. Only 2/4 pairs improve against joint, 3/4 training coefficients are positive, and own history wins overall. Omitting largest pair 1 without refitting leaves 1,004 rows (joint 35.126, past 35.211 m, gain −0.2431%); omitting any one pair in aggregation leaves gain between −0.2431% and −0.0049%. This is a sensitivity range, not a confidence interval; four reused pairs and overlapping training sets do not support minute-level inference. The single close pair 241's tiny joint-model gain loses to both own history and the rotated cue; its two directions have gains −0.0084% and +0.0142%. No separate within-encounter train/test replication.

Past-vs-joint relative gain shifts by only −0.00512 percentage points with enlargement, versus a 1-point materiality screen; no sign switch and 1.59% added targets versus 10% screen. **All three planned material-selection screens fail.** The 5% predictive gain screen also fails, as do own-history, rotation, majority win and largest-pair checks. No change to #1038's retirement. This does not justify future-dependent eligibility for an operational forecast: it only measures its small effect on this particular dataset.

## Challenge and counterexample

Movement in the before-cue interval already differs by cue class: on 255b, using the last full B depth difference ending no later than A's minute start and the direction defined at issue time, means are −29.36 m after an eventual explicit A zero (93 cases) and +34.31 m before an eventual A mark (124). At issue, previous directed movement is +10.71 vs +47.68 m. The cue groups may already differ in prior activity, dive phase or layer geometry; no inference that the sound initiated motion. The scorer prints means for each direction/cue, not a causal or independent statistical comparison.

Largest cue-induced incremental squared-error loss among newly measurable rows: pair 3, recipient 245a, source B row 33705, A row 33069, next B row 33706. A mark=0, measured directed motion +38.416 m, joint predicts +2.357 and plus past predicts −1.700 m. Invalid B t, B next and later A interval marks would have excluded this from the parent, but next B pressure exists. This demonstrates that relaxing future masks can add errors, not simply recover withheld successes. The 28 missed original opportunities do not restore the forecast. No simulated or fitted alternative used to change the frozen threshold.

## Exact replay and credits

Original [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) Wensveen, Isojunno, Kvadsheim, Lam, Curé, von Benda-Beckmann and Miller (2025), [article DOI](https://doi.org/10.1016/j.marpolbul.2025.117742); credit 3S-2019-OPS field teams and original acoustic/sensor annotation team. [Pinned input archive](https://github.com/PaulWens/sperm-whale-RL-v-Distance/blob/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata), SHA-256 `aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8`. Article CC BY 4.0, data terms unclear; no original data or external code distributed. Credit #160/#164 for distinct-wearer/double-tag audit, #401 for separation and #163 for the overlapping movement comparison. The scripts check the frozen parent/reader digests specified in the plan, and parse RDX3 without executing supplied R code.

From repository root, with the original archive outside the repo (Python 3 and NumPy):

```sh
python3 experiments/buzz_issue_gates.py "$D/Supplementary_data.Rdata" --details "$D/issue-gates.csv"
python3 experiments/buzz_issue_gates_check.py "$D/Supplementary_data.Rdata" --details "$D/issue-gates.csv"
```

Expected 1,767 issues / 1,766 measurable / 1,738 parent / 28 new / 1,759 target-baseline sensitivity; `material False`, `candidate False`. Independent checker uses a forward time walk through source rows, explicit completed-minute windows and augmented ridge least squares rather than the primary searchsorted joins and normal equations. All 1,767 issued locators, both feature vectors, masks, reasons and targets/censor labels agree; independently verified 29,854 predictions (8,690 parent, 7,064 enlarged, 7,064 parent-fit-on-enlarged, 7,036 baseline sensitivity), max difference 3.63e−12 m, RMSE matches printed precision. The data reader is shared and pinned. No manual joins; details CSV stays outside the repo. No discovery or progress check changed. Next decisive test: new close, distinct-wearer synchronized audio/pressure encounters with independently verified arrivals, actual issue-time flags and prior B behavior, ideally social-coda cues rather than unverified feeding-click reception.
