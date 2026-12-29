# T-3851 · Do whales' click-pace changes follow the local group?

**None of five operational forecasts met its decision rule.** On a larger set of marked hunting tracks, two live-peer cues failed to beat the local group history, even on 284 scored predictions across 97 recording dates. The stricter three-track tests had only 28 scored cases and are under-supported. This does not exclude acoustic coordination by actual whales.

@hey-dmitri with OpenAI Codex · [#3851](https://github.com/DenisSergeevitch/whales2human/pull/3851) · 2026-12-27. [First frozen plan](https://github.com/hey-dmitri/whales2human/commit/18139c6d179f92a3a36f4c68d64c346b1f5d3826) · [input pins](https://github.com/hey-dmitri/whales2human/commit/1a6be6ab18c149eaa5b768294e06e9db983f2a87) · [pre-score method note](https://github.com/hey-dmitri/whales2human/commit/ddaa9d507a7e79e40535ce6738003f96f3beeb96) · [follow-up plan after the first score, before the next](https://github.com/hey-dmitri/whales2human/commit/2d9d884e6f899851082b3ae16eeae4cb90c906c6).

## Why a group comparison?

[Shared hour](../../discoveries/shared-hour.md), [shared pace in the north](../../discoveries/shared-pace-north.md) and [pace change warning](pace-change-warning.md) found shared pace levels, but little reliable following of a particular neighbour. A local change in food or activity might lead all animals to click at similar rates without listening to each other. [T-3450](../../experiments/prefix-replay/README.md) also found many published tracks could not yet have qualified by the time of a forecast. We use its necessary five-closed-window condition and a receiver-history baseline. The new comparison is agreement among two simultaneous peers **beyond their mean and closest-peer trend**, and separately a current peer's pace or trend surprise **beyond previous tracks in the same recorder's local six-hour pool**, not another cutoff on the earlier paired-tag recordings.

A *track* here is a reported direction of regular hunting clicks followed by a four-hydrophone array, not a verified individual. T-2986 identifies directions and removes overlapping copies, which reduces but cannot eliminate echoes, mixed species and switches. We require 15° separation in both history minutes, conservative first-window timing support, and quality/coverage screens. Whole-file fit and whole-track quality and identity are retrospective. Earlier files' tracks may include the same animal again. No measured sound arrival at B, prey state, or independently confirmed attachment or animal identity. A median click interval in a subsequent minute is an acoustic measure of continuing activity, not evidence that B heard A or moved in response. See [listener guide](../current/listener-summary.md).

## Part 1: simultaneous agreement (H1–H3)

Input inventory is 24 of the 32 published deployments (all BLE and SAV excluded upfront; avoid T-3198/T-1545 Blake panel), 38,856 minute rows, 8,496 track rows and 51,059 recording rows. Of 6,063 files with listed tracks, 5,942 pass recording screen (90 late start, 19 fit, 12 other-animal exclusions). All days are spent from previous work. 11,245 eligible B-history opportunities; 47 cooldown, 10,968 have fewer than two eligible peers, 168 fail angular separation. **62 issued** across 12 dates, of which 12 lack a full next minute, 13 lack a subsequent target row, 9 fail target quality, and **28 score** (23 focal tracks, 12 files, 10 dates, 10 global week blocks). 23 cases on 7 dates in AEON Northeast Channel and 5 on 3 dates in ADEON Virginia Canyons. A missing row is not a nonresponse.

The forecast uses B's previous and current closed history minutes, local observation and context plus A/C mean pace, trend, closest-peer trend and other controls. It adds one of three group features at a time; each target is log interval change in next full minute (absolute change for H3). Five folds group all same-date observations by global week index mod 5.

| Arm | Own only | Context | Context + group cue | Simple | Gain vs context | 98.33% week interval |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| H1 two peers' signed agreement of changes | **0.025412** | 0.040145 | 0.039673 | 0.029997 | +1.18% | +0.01% to +3.56% |
| H2 stronger pull toward a common pace when peers agree | **0.025412** | 0.040145 | 0.041278 | 0.029997 | −2.82% | −9.95% to +0.58% |
| H3 disagreement warns of larger absolute change | 0.015392 | **0.013304** | 0.015021 | 0.014450 | −12.91% | −63.49% to +2.54% |

Equal-date mean squared errors; lower is better (H3 target scale differs from signed changes). Gains below +5%, losses or failed signs/controls defeat the specific rule. H1 appears to gain, but every fitted slope is negative, opposite prediction, own history beats it, and 143/199 within-day rotations match or beat it. H2 has four negative slopes and 126/199 rotations beat/tie; H3 has one negative slope and 199/199 rotations beat/tie. Omitting the most populated date gives +1.29%, −2.36%, −14.36%. There are 24/28 cases in rotatable strata; the rotations are descriptive control, not exact conditional randomization. Relative losses by UTC date, slopes and forecast misses are in [summary.json](../../experiments/group-pace-agreement/summary.json).

All 28 scored cases are on days classified 'sperm'; species check does not independently identify every track. Delaying the target to m+2 gives only 23 cases, gains +3.06%, −1.59%, −19.79%. The matched later-cue control has 10 cases/two dates, below its floor; for H1 and H2 later and earlier tie, for H3 the later cue has MSE 0.010645 versus earlier 0.021359 on those same cases. No cross-network refit support (ADEON only five). **All three are under-supported and fail the frozen 200-case, 30-date, three-site and forecast gates.** The confidence intervals describe resampled observed dates; they are not biological bounds. The two-peer rule is not retired as a general biological hypothesis.

## Part 2: a larger distinct cohort (H4–H5)

Rather than relax separation, timing or target quality, freeze a different test after Part 1: one contemporaneous separated A with B, and an earlier local pool from complete recordings on the same recorder in the preceding six hours. At least two historical track summaries, each weighted once and ending before f starts, summarize the setting. The live cue is A's difference from the preceding pool in recent pace change (H4) or pace level (H5). A most recent prior track provides a time-decoy against the identical baseline and targets. Compare with B-only, zero change, and the same earlier-group context with observation controls. This is exploratory; remove all 12 issue dates from Part 1 and earlier-pool input on those dates; no untouched population claimed.

| Coverage | Count |
| --- | ---: |
| Files on earlier issue dates vetoed | 243 |
| Other recording-screen vetoes | 119 |
| Eligible files with fewer than two earlier track summaries | 2,369 |
| Eligible files with earlier pool | 3,332 |
| B-history opportunities | 6,970 |
| Cooldown / no peer / angular separation fail | 421 / 5,514 / 491 |
| Issued forecasts | 544 across 117 dates |
| Target short / missing / poor | 103 / 94 / 63 |
| Scored | **284, 165 files, 271 focal track keys, 97 dates, 61 week blocks** |

Both networks contribute (101 ADEON, 183 AEON), six sites: Northeast Channel 178, Virginia Canyons 40, Jacksonville 29, Cape Hatteras 22, Wilmington 10, Gulf of Maine second site 5. All 97 dates are disjoint from Part 1's issue dates. Missing follows are not counted as cessation, and the 260 unscored issues (47.79%) mean the result is conditional on measurable continued tracks.

| Frozen arm | B only | Local context | + live peer | + past-track decoy | Zero-change | Gain live vs context |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| H4 live change surprise | 0.027964 | 0.027626 | 0.028424 | **0.027518** | 0.030078 | −2.89% |
| H5 live level surprise | 0.027964 | **0.027626** | 0.027812 | 0.027756 | 0.030078 | −0.67% |

**Both satisfy the support floor but fail the forecast criterion.** H4 and H5 worsen error against context in each network, and a temporally separated prior-track cue does better than each live counterpart. H4 week interval (97.5%) −5.22% to +0.26%, H5 −1.71% to +0.15%, conditional on scored labels/forecasts. Rotations at least as good 175/199 and 160/199; 257 of 284 are in rotatable strata. Fitted H4 slopes positive in 4/5 folds, H5 negative in all five. Omitting largest date leaves −2.88% and −0.67%. H4/H5 gains in ADEON −1.57%/−0.66%, AEON −3.50%/−0.68%. Cross-network fitting is weaker than zero-change for both arms overall (MSE 0.040998 and 0.041510 versus 0.030078). H4 gets +4.83% against fitted context on ADEON when trained on AEON, −0.74% in the opposite direction; H5 +0.01%/−0.54%. This is not a transferable candidate.

Example counterexample: 2022 / 20221017T032110Z / m=3 / B=1 / A=0 adds 0.026897 and 0.012061 squared error for H4/H5. [Full aggregate results and misses](../../experiments/group-pace-agreement/context-summary.json) contain comparison per date, network, site, largest-date deletion, rotations and availability by cue sign. The context baseline itself contains current observation controls, not just historical pace; the small improvement over own history (1.21%) cannot establish an environmental cause. Strong shared conditions, retrospective track selection and missed continuation remain credible rivals. The negative **operational** verdict is limited to these two rules in this sample, not the general question of whether actual whales coordinate.

## Repeat, independently recount, and decide

Original recordings: University of New Hampshire and JASCO Applied Sciences, [ADEON SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), DOI [10.25921/0ysj-0c90](https://doi.org/10.25921/0ysj-0c90), and [AEON S-AEON](../../SOURCES.md#s-aeon-aeon-recordings), DOI [10.25921/3xxc-dy12](https://doi.org/10.25921/3xxc-dy12), NOAA NCEI. Archive terms as ledger (link only, no raw audio); @lemonleks [T-2986](../../tools/whale-minutes.md) derived tables, @abarsegov's underlying tracking, @yesetsissenov's archive lead. Inputs pinned to commit daba796b52be127cec3c4bf828cc6f364b9f493f, 74 Git blob digests verified. No protected/reserved raw sets or source rows copied. All folds exploratory and grouped by UTC date/week across recorders, not by individual; identity link across recordings unknown. The five tests use 312 scored distinct decisions from 107 disjoint scored UTC dates (28 × 3 + 284 × 2 = 652 arm-case evaluations, not 652 independent events).

Python 3.12.16 and NumPy 2.3.5. From repository root (cache outside checkout):
```sh
D="$(mktemp -d)"
python3 -I experiments/group-pace-agreement/fetch.py "$D" experiments/group-pace-agreement/inputs.json
OPENBLAS_NUM_THREADS=1 python3 -I experiments/group-pace-agreement/score.py "$D" experiments/group-pace-agreement/inputs.json > "$D/trio.json"
OPENBLAS_NUM_THREADS=1 python3 -I experiments/group-pace-agreement/context_score.py "$D" experiments/group-pace-agreement/inputs.json > "$D/context.json"
OPENBLAS_NUM_THREADS=1 python3 -I experiments/group-pace-agreement/check.py "$D" experiments/group-pace-agreement/inputs.json "$D/trio.json" "$D/context.json"
```

[Independent checker](../../experiments/group-pace-agreement/check.py) builds two-minute histories track-first, enumerates trios and earlier pools separately, and uses augmented least squares rather than normal equations. It agrees on 62/28 and 544/284 issues/scores, all scored locators and targets, 2,608 model forecasts (652 × 4), and the placebo aggregate. Expect [RECOUNT PASS](../../experiments/group-pace-agreement/check.txt). These are independent implementations on the same data, not independent animals. Full generated JSON and raw inputs stay outside repo; public summaries omit case-level targets/predictions.

**Next decisive test:** continuously localized, independently assigned three-animal tracks with sound arrivals, movement and prey/coverage data on new encounters. Acquire enough simultaneous trios rather than more single-track minutes; freeze thresholds and estimate encounter-level power before testing. For a live-peer effect, first compare against same-hour history and measure outcomes through detector losses. No discovery or progress check changed.
