# A feeding buzz did not improve another whale's next-minute directional depth forecast

Owner @hey-dmitri · exploratory follow-up to T01 · [PR #1038](https://github.com/DenisSergeevitch/whales2human/pull/1038). Published [plan](https://github.com/hey-dmitri/whales2human/commit/55bdcd2b2e1f4e92acd438633facb351f6067f98) and [coverage amendment](https://github.com/hey-dmitri/whales2human/commit/a40eb645ec48301225d049245df012ce9cace914) preserve the original decisions. [Frozen plan](../../experiments/buzz-time-direction-plan.md) · related [#163](https://github.com/DenisSergeevitch/whales2human/pull/163) and [#347](https://github.com/DenisSergeevitch/whales2human/pull/347).

**The recipient's own recent motion gave the best forecast.** On 1,738 eligible one-minute forecasts across four paired deployments, adding a completed feeding buzz to both whales' histories raised equal-pair root mean squared error from **37.204 m to 37.263 m**. The impossible future buzz gave 37.246 m and a rotated past buzz 37.203 m on the same rows. The recipient-history model scored **36.669 m**. A positive directional influence from the earlier feeding buzz was not supported by this operational test.

## Why test timing?

Earlier repository work asked whether a feeding buzz forecasts movement toward the other whale's depth. We add a stringent timing falsification: use the same features and target, but compare a cue already completed before prediction with one that begins after the response interval. The latter cannot be an actionable forecast feature. A shared phase of foraging, prey distribution, environmental disturbance or correlated movement could make past and future cues similarly predictive. Comparing with the future is a diagnostic, not proof of causal direction.

We ask if B's next depth displacement is in the direction of A's earlier layer. Positive values mean moving in the direction of that layer, even if overshooting it. They do not measure horizontal approach, distance to A, or whale intention. The acoustic variable is annotated feeding-buzz-start presence, not a social coda or the actual received waveform.

At B's depth measurement, require A's buzz bin to be completed for at least 60 seconds; actual lead 66.2–113.8 s. The future-control bin starts 66.2–113.8 s **after** B's target depth measurement. All bins are in reported baseline coverage. Use exact 1-min grids, depths, recent strokes, buzz histories and coarse external-sound context; A and B have separately documented tags. Both directions remain together in each leave-one-paired-experiment-out fold. The joint model cannot use future A or B behavior as a feature. Future coverage is required for all models, so the matched analysis is retrospective rather than a live test. See the [plan](../../experiments/buzz-time-direction-plan.md) for precise timing, outcome, exclusions, features and decision rule.

## What did we find?

RMSE in metres, lower is better; equal recipient weighting within each experiment, equal experiment weighting overall.

| Paired experiment | Forecasts | Past / future marked starts | Last depth change | B history | Both histories | + past buzz | + future buzz | Rotated past buzz |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 (241a/b) | 747 | 346 / 348 | 45.507 | 41.556 | 42.507 | 42.507 | 42.553 | 42.502 |
| 3 (244a/245a) | 268 | 73 / 72 | 36.797 | 35.067 | 35.069 | 35.313 | 35.078 | 34.948 |
| 8 (255b/c) | 436 | 197 / 186 | 36.788 | 33.897 | 34.643 | 34.621 | 34.707 | 34.673 |
| 9 (259a/b) | 287 | 170 / 175 | 37.988 | 35.677 | 36.053 | 36.078 | 36.100 | 36.143 |
| **Overall** | **1,738** | **786 / 781** | **39.438** | **36.669** | **37.204** | **37.263** | **37.246** | **37.203** |

All four groups clear the frozen support threshold; 852 forecasts point deeper and 886 shallower. The past cue raises RMSE 0.157% versus joint history, far short of the required 5% decrease. It improves two of four paired groups (one by <.001 m), has positive standardized coefficients in three of four held-group fits, and loses overall to B history, the rotated past cue, and the impossible future cue. The future control's tiny apparent advantage over the real past model is not a substantive improvement; neither beats joint history. Whole-pair descriptive sign-flip tail 13/16 = .8125; four overlapping training folds and autocorrelated minutes preclude strong statistical inference. Omit largest group 1 with fits unchanged: joint 35.260 m, past 35.342 m, future 35.300 m, B history 34.888 m. Continuing previous change alone scores 39.438 m overall; a zero-change forecast 71.427 m.

Strong incremental counterexample: B row 32882 on 244a, A row 33513 (past buzz), later A row 33518, B target 32883. B actually descended 87.673 m **away from** A's earlier shallower layer. Joint history predicted +14.175 m toward that layer; adding the buzz shifted to +17.767 m, making the error worse. This independently reproduces a source-row depth difference also identified in #163. Cases on 255b/c provide modest opposing evidence (Table); the result does not rule out an effect in specific contexts.

### Coverage and the initial failure

The frozen strict version excluded all marked external sounds. Coverage alone gave just 229 cases on experiment 1 (116/113 by recipient), none on the other three. No model could train on other pairs; the score routine stopped. The [coverage amendment](../../experiments/buzz-time-direction-plan.md#coverage-amendment-before-scoring) ([public amendment a40eb645](https://github.com/hey-dmitri/whales2human/commit/a40eb645ec48301225d049245df012ce9cace914), following [public plan 55bdcd2b](https://github.com/hey-dmitri/whales2human/commit/55bdcd2b2e1f4e92acd438633facb351f6067f98); the earlier local order of gate check, amendment and scoring rests on our own account, not independently verifiable timestamps) allowed known external flags while including them as past context. It retained the published baseline mask, outcome, timing and model comparison. This avoids pretending that all non-exposure records are acoustically quiet.

Sequential gates for amended analysis: 8,774 potential B starts, exclude 40 incomplete B grids, 1,756 B mask/missing fields, 2,854 A coverage gaps, 241 A mask/missing fields, 1,892 shallow, 253 insufficient prior depth separation, leaving 1,738. Both A and B must have observed coverage; no missing mark is a silence inference. The verifier independently found all 229 strict cases and the exact 1,738 amended recipient/partner/target and cue records.

## Relation to previous work and effect scale (added after review)

[#163](https://github.com/DenisSergeevitch/whales2human/pull/163) was opened first and uses the same four pairs, directed-depth target, 66.2–113.8 s lead and depth limits, with 1,737 forecasts. Its past-buzz result also raised error. Our past-buzz comparison largely repeats that study on the same recordings; the new part is the impossible future cue placed after the outcome, not a new independent failure.

As @siriusfreak [pointed out in review](https://github.com/DenisSergeevitch/whales2human/pull/1038#pullrequestreview-6447833946), the frozen 5% RMSE gain requires a large effect. An idealized binary mean shift of about 23.34 m/min would be required at prevalence .452 and joint RMSE 37.204 m (assuming predictor variance p(1−p) and no other changes). Replaying held-pair own-history predictions gives pooled residual difference for past buzz vs no buzz −0.252 m; by pair 1/3/8/9: +3.056, −7.431, −0.570 and −3.616 m. A descriptive 10,000-draw within-recipient 10-minute-block bootstrap (fixed fits, seed 20261222) gives percentile intervals [−3.51,+2.92] m and [−3.28,+2.82] m with block origins 0 and 300 s. In these reused rows this disfavors a pooled positive residual association much larger than about 3 m/min; it does not exclude smaller effects, pair-specific effects, or generalize to independent whales. Four pairs, block choice and shared confounding limit inference. Replay `python3 experiments/buzz_effect_scale.py "$D/events.csv"`. The planned forecast criterion and scores remain unchanged.

## Replay and source credit

Original data: Paul J. Wensveen, Saana Isojunno, Petter H. Kvadsheim, Frans-Peter A. Lam, Charlotte Curé, Alexander M. von Benda-Beckmann and Patrick J. O. Miller, [Distance matters to sperm whales (2025)](https://doi.org/10.1016/j.marpolbul.2025.117742), Marine Pollution Bulletin 214, 117742. 3S-2019-OPS field teams and authors annotated wearer buzz starts, processed tag pressure, strokes and sound-context indicators. Archive [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags), exact revision and SHA below; article CC BY 4.0, no separate repository dataset license found. Link only; no source rows, audio or locations bundled. Field-identity and duplicate-tag checks credit [#160](https://github.com/DenisSergeevitch/whales2human/pull/160), [#164](https://github.com/DenisSergeevitch/whales2human/pull/164), and their original 3S report. The four pairs have already been studied; this is a new temporal-control analysis of reused data, not independent biological replication.

From repository root, using Python and NumPy (tested Python 3.9.6 / NumPy 2.0.2):

```sh
D="$(mktemp -d)"
curl -fsSL "https://raw.githubusercontent.com/PaulWens/sperm-whale-RL-v-Distance/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata" -o "$D/Supplementary_data.Rdata"
shasum -a 256 "$D/Supplementary_data.Rdata"
# aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8
python3 -m venv "$D/env"
"$D/env/bin/python" -m pip install numpy==2.0.2
"$D/env/bin/python" experiments/buzz_time_direction.py "$D/Supplementary_data.Rdata" --events "$D/strict.csv" --strict-coverage
"$D/env/bin/python" experiments/buzz_time_direction.py "$D/Supplementary_data.Rdata" --events "$D/events.csv"
"$D/env/bin/python" experiments/buzz_time_direction_verify.py "$D/Supplementary_data.Rdata" --events "$D/events.csv"
```

The inert RDX3 decoder (`experiments/buzz_rdx.py`) reads known primitive data-frame objects, checks the pinned SHA, exact EOF, 17,710 unique source row labels, time-zone metadata, and field shapes; executes no source R code. The verifier shares only this decoder, independently reconstructs the minute lattice via integer millisecond joins, recomputes features and all 8,690 held predictions and rotations via ridge-augmented least squares rather than normal equations; maximum discrepancy 2.98e−12 m. It also checks the previous published example's raw depth difference. A separate conventional R or rdata read would further check the decoder (unavailable here); the pinned source structure and cross-check mitigate, not eliminate, that dependency.

**Verdict:** retire this operational movement forecast. No discovery or progress-bar change. The strongest remaining question is whether *distinct social clicks* with known ear-level arrivals predict another whale's motion, in new synchronized pairs with independently verified speaker identity, distance and adequate coverage. Minute-binned feeding-buzz flags and four repeatedly analyzed encounters cannot settle that question.
