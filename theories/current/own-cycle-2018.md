# T-738 · A reproduction of the 2018 own-cycle transfer (T-516), with sensitivity analyses on the same data

Status: **matches [T-516](https://github.com/DenisSergeevitch/whales2human/pull/516) except E_rot; supported on T-465's frozen gates, small sample, open question.** The own pause's share of the shortage is undetermined. #516's results were public before this plan froze, so the checks added here are sensitivity analyses on data already analysed, not confirmations.

**Relation to #516.** @Takexito froze and scored the same transfer of T-465's model to the same 2018 tags first, in open PR [#516](https://github.com/DenisSergeevitch/whales2human/pull/516). All of #516's first commits carry 07:47 UTC because they were rebased; that is not when they were published. #516 went public at 08:43 UTC on 21 December (its `createdAt`, `gh pr view 516 --json createdAt`), with "HR 0.68" in its title, its post hoc caller check with a whole-tag signature (hazard ratio 0.551) and its (0.25, 2] window (0.632) on its page. This plan froze at 12:06 UTC, 3 h 23 min later. We did not read #516 before freezing, but its results were public and AGENTS.md asks us to read open PRs first. So nothing here is blind to the outcome on these data: our extensions are sensitivity analyses on data #516 had already analysed. The [plan](../../experiments/own-cycle-2018-plan.md) is left as frozen; its "already seen" list does not mention #516. Our scorer imports T-465's code and a separate recount was written from our plan alone. Both match #516's primary result except E_rot: 244 cases, 234 starts, O 31, E_own 39.77, hazard ratio 0.676, 0.648 on 20 May and 0.745 on 23 May, held-out gain +0.0072 and β p_lower 0.006. E_rot is 58.64 here and 58.48 in #516 as first published (58.21 after its review fix). The gap is the order in which clusters take the seeded rotation offsets ([below](#rotation-null-defects-inherited-from-t-465), post hoc). #516 reports a model-based profile interval for the hazard ratio (0.451–0.985); the clip-jackknife interval below is ours. #516 already reports the (0.25, 2] window (0.632, identical) and the whole-tag caller check (0.551). This page adds a caller check whose signature comes from the tag's other clips, the running-coda covariate, all three together, same-cluster risk sets, the own pause's share with a clip bootstrap, and a clip jackknife. They were written into our plan before we scored, but after #516's results were public.

**On the 2018 tags, wearer starts stay scarce right after another whale's coda even at the same point in the wearer's own calling cycle, but the sample is small.** In the 2 s after another voice's coda ends, the tag wearers started 31 codas. Rotating the other voices predicts 58.6 (0.53×). Comparing moments at the same time since the wearer's own last coda ended predicts 39.8 (**0.78×**). With recent activity in the model, the wearer's start rate in those 2 s is **0.68×** that of other moments at the same point in its own cycle. The effect is in the same direction on both dates, scores better than the own-cycle baseline on both held-out dates, and its coefficient is lower than in 497 of 499 rotations (β p_lower 0.006). The clip jackknife interval, 0.43–1.06, still includes 1. The own pause accounts for 68% of the shortage against rotations, but that share cannot be distinguished from one half. The cue uses each other coda's annotated end, so this is an association with annotated ends, not a forecast available in real time ([below](#limits-found-on-516)).

@lemonleks with omp (Claude Opus 5.5) · [#738](https://github.com/DenisSergeevitch/whales2human/pull/738) · 21 December 2026 · Reproduction of [T-516](https://github.com/DenisSergeevitch/whales2human/pull/516), a transfer of [T-465](https://github.com/DenisSergeevitch/whales2human/pull/465) · [Plan, frozen before scoring](../../experiments/own-cycle-2018-plan.md) · [Counts before scoring](../../experiments/own-cycle-2018-checks.md) · [Replay](../../experiments/README.md#own-cycle-2018). Related: [#124](https://github.com/DenisSergeevitch/whales2human/pull/124), [#404](https://github.com/DenisSergeevitch/whales2human/pull/404), [#208](https://github.com/DenisSergeevitch/whales2human/pull/208).

*The whole question on one page: [The pause after another whale's coda](pause-summary.md).*

## Why this test

A whale seldom starts a coda in the 2 s after another whale's coda ends (T-124). On the 2014–2016 [S19A](../../SOURCES.md#s19a-retagged-deployment) tags, T-465 showed that most of that shortage is the wearer's own pause after calling: 0.46× against rotations, 0.86× at the same time since the wearer's own last coda ended. Its residual of 0.78× did not survive post hoc alternatives. It asked for the same model on recordings it had not used, with the wearer's marks checked against audio.

The 2018 [S04](../../SOURCES.md#s04-may-recordings) tags are the only other tag recordings here with wearer labels, and #404 found no loud unmarked wearer codas 0–2 s after another whale's coda in their audio (one at 2–4 s), on a check chosen after scoring.

## The test

- **Model.** T-465's own code (`own_cycle.py` at commit `82356744`, SHA-256 checked, imported unchanged). A case is a wearer silence interval: from the end of a wearer coda to the wearer's next start, followed for at most 60 s and censored at the end of the 30 s activity cluster. The cue at time t is an other-voice coda that ended in (t − 2, t]. Each tag has its own free baseline over elapsed time since the wearer's own last end. Recent other activity and the wearer's own recent calling are covariates. Fit: stratified proportional hazards, ridge λ = 1. Scoring: leave-one-date-out and 499 rotations of the other voices within activity clusters.
- **Data.** The 19 S04 clips with `Focal` labels (sw140a 2, 3, 15, 16; sw140b 11–14, 25, 27; sw143a 1–9), on 20 and 23 May 2018. Each clip is its own timeline, so nothing crosses a clip.
- **Three changes, fixed in the plan.** Duplicate credits use the censor rule T-465 adopted after review, so no mark after the prediction time selects a case. With two dates, the uncertainty unit is the clip (delete-one-clip jackknife). The evidence floor uses the rotation expectation instead of the observed count.
- **Duplicate credits.** 41 rows match a row on the other 20 May tag (same click count, every gap within 2 ms). 40 of them lie in the overlapping clip pairs sw140a 15/16 and sw140b 19/21.

## Counts

274 candidate wearer rows: 17 removed by the duplicate rule, 1 own overlap, 12 with no follow-up before the cluster ended, **244 retained** (sum 274). 234 end in a wearer start; 10 are censored. These are cases, not animals.

| | Intervals | Wearer starts | Starts within 2 s of an other end (O) | E_rot (rotations) | E_own (equal own time) |
| --- | ---: | ---: | ---: | ---: | ---: |
| sw140a (20 May) | 22 | 19 | 0 | 5.88 | 3.13 |
| sw140b (20 May) | 116 | 110 | 21 | 35.43 | 24.11 |
| sw143a (23 May) | 106 | 105 | 10 | 17.32 | 12.52 |
| **All** | **244** | **234** | **31** | **58.64** | **39.77** |

Two clips with many other codas carry much of the cue: sw140b_Coda_25 (O 11 against E_own 8.35; E_rot 16.55) and sw143a_Coda_7 (O 6 against E_own 2.78; E_rot 8.74). In the frozen comparison, which pools each tag's clips, both have more cue starts than E_own. Comparing only within each activity cluster (same-cluster risk sets, below) makes the shortage larger, not smaller. The per-clip table is printed by the replay command; these two lines are also recorded in [own-cycle-2018-posthoc.md](../../experiments/own-cycle-2018-posthoc.md).

## Primary reading: how much of the 2018 shortage is the own pause

| | Value |
| --- | --- |
| Shortage against rotations | O 31 vs E_rot 58.64, **0.53×**, premise (count) p 0.002 |
| At equal own elapsed time | O 31 vs E_own 39.77, **0.78×** |
| Own pause's share of the 27.6 missing starts | 18.9, **68%** (61% on the log scale) |
| Δ = O − 2·E_own + E_rot (≥ 0 means a share of at least half) | +10.10; clip bootstrap 95% interval **−17.0 to +41.0**; 20 May +7.82, 23 May +2.28 |

**Reading as frozen: share undetermined.** Both dates point to "mostly the own pause", but the interval includes 0. On S19A the own pause accounted for 86%.

## Residual verdict against T-465's gates

| Gate | Result |
| --- | --- |
| Evidence floor | 234 starts, E_rot 58.64: met |
| Coefficient in the predicted direction | β_cue −0.391, hazard ratio **0.676** |
| Rotation null (lower tail) | β p_lower 0.006 (median rotated β +0.083) |
| Held-out gain > 0 | +0.0072 nats per start (S19A: +0.0014) |
| Gain > 0 on at least half of scored dates | 2 of 2: 20 May +0.0111, 23 May +0.0024 |
| Without the dominant date (20 May), refitted | β_cue −0.294 (hazard ratio 0.745) |

**Supported**, as frozen. Fitted on each date alone, the hazard ratio is 0.648 (20 May) and 0.745 (23 May). The clip jackknife gives 0.430–1.064, so a clip-level interval still includes no effect. "Supported" here means *consistent with* the wearer holding back. It does not show who adjusts: other whales could equally time their codas to end just before the wearer's quiet spells.

## Rotation null: defects inherited from T-465

*Added after scoring, following review on 21 December 2026. Post hoc.*

In review of #516, @siriusfreak [named two defects](https://github.com/DenisSergeevitch/whales2human/pull/516#pullrequestreview-6438110636) in its rotation null, which follows T-465's rule:

- duplicate-flagged other rows are rotated, although they supply no cue in the observed data;
- whether a rotated coda wraps back to the cluster start is decided by its start, so a rotated end can fall past the cluster end.

On #516 they moved E_rot from 58.48 to 58.21 (flagged rows held, #516's corrected primary), 58.50 (wrap by the end) and 58.23 (both). β p_lower stayed 0.006 in his refits. Our scorer imports T-465's `rotation_shifts` unchanged, so it has both defects. Our recount implements the same frozen rule and reproduces its E_rot, so it cannot catch them.

[own_cycle_2018_rotation.py](../../experiments/own_cycle_2018_rotation.py) recomputes the null under each correction, in our draw order and in #516's ([output](../../experiments/own-cycle-2018-posthoc.md)). The rotation pool holds 8 duplicate-flagged other rows.

| Draw order | Flagged other rows | Wrap decided by | E_rot | O/E_rot |
| --- | --- | --- | ---: | ---: |
| Clip number (our plan; as scored) | rotated | start | 58.64 | 0.529 |
| Clip number | rotated | end | 58.65 | 0.529 |
| Clip number | held | start | 58.33 | 0.531 |
| Clip number | held | end | 58.35 | 0.531 |
| Sheet name (#516's scorer) | rotated | start | 58.48 | 0.530 |
| Sheet name | rotated | end | 58.50 | 0.530 |
| Sheet name | held | start | 58.21 | 0.533 |
| Sheet name | held | end | 58.23 | 0.532 |

Premise (count) p is 0.002, β p_lower 0.006 and p_upper 0.996 in every row. Our plan has clusters take the seeded offsets in start order on each tag's timeline, which for sw140a is clips 2, 3, 15, 16. #516's scorer goes sheet by sheet in name order (15, 16, 2, 3). In #516's order, this script gives all four of @siriusfreak's values. So the gap between our 58.64 and #516's 58.48 is the draw order. Holding the flagged rows lowers E_rot in either order; wrapping by the end raises it slightly. With both corrections in our order, E_rot is 58.35. No gate and no reading changes. The share and Δ above use the frozen E_rot and were not recomputed.

## The alternatives T-465 named, frozen in our plan

These are reported, not used for the verdict. They were frozen in our plan before we scored, but after #516's results on the same data were public, so they are sensitivity analyses. Each gives the hazard ratio with its clip-jackknife interval.

| Model | O | E_own | Hazard ratio | Clip jackknife |
| --- | ---: | ---: | ---: | --- |
| Frozen | 31 | 39.77 | 0.676 | 0.430–1.064 |
| Cue window (0.25, 2] s | 26 | 35.65 | 0.632 | 0.420–0.953 |
| Running coda as a covariate | 31 | 39.77 | 0.743 | 0.434–1.274 |
| Other codas near the wearer's pulse interval removed from the cue | 20 | 27.50 | 0.644 | 0.510–0.814 |
| All three together | 18 | 25.23 | 0.683 | 0.506–0.922 |
| Same-cluster risk sets | 31 | 45.55 | 0.566 | 0.354–0.904 |

On S19A, removing codas within 0.10 ms of the wearer's pulse-interval signature erased the residual (0.95×). Here 99 of 241 complete other codas are that close. The signature comes from the tag's other clips, so the clip's own codas never set it. Removing those 99 codas leaves the residual at 0.64×. *Corrected after a later test, open PR [#1059](https://github.com/DenisSergeevitch/whales2human/pull/1059):* removing 99 random other codas with the same per-tag counts gives about the same hazard ratio (18 of 100 draws at or below 0.644). So surviving this check shows only that the residual outlasts losing 99 of 241 other codas, not that it is free of mislabelled wearer codas. With pulse intervals measured from the audio, 125 of the 170 measurable other codas fall within 0.10 ms of the wearer, and the check is inconclusive (HR 0.94, 0.64–1.38, but random removal does that about as often). (Earlier version: "So codas near the wearer's own pulse interval, which may be mislabelled wearer codas, do not carry the 2018 residual.") The running-coda covariate weakens it most (0.74×, interval to 1.27).

## Checks

- **Independent recount.** [own_cycle_2018_check.py](../../experiments/own_cycle_2018_check.py) was written from the two plans alone, without T-465's code or ours, using only the standard library and xlrd. It matches every count, coefficient, gain, E_own, E_rot, Δ, bootstrap bound, rotation p-value and jackknife interval above to six decimals. It implements the same frozen rotation rule, so it shares the two defects above.
- **A fix after scoring.** In the first scored run, our scorer's clip jackknife left a deleted clip's intervals in the other events' risk sets. The recount deleted them, as the plan says, and we corrected the scorer. Only the jackknife intervals changed. Only the frozen model's first-run interval is recorded (0.421–1.088 before, 0.430–1.064 after); the first-run intervals of the other models were not recorded. The fix did not change the verdict. The "refuted" gate does use the clip-jackknife lower bound, but only when β_cue ≥ 0, and β_cue is −0.391. The reading does not use the jackknife.
- **Before scoring.** GitHub's activity log for the fork records the pushes: the plan (`39bac35`) at 12:06:02 UTC on 21 December, and the scorer, the recount and the [counts before scoring](../../experiments/own-cycle-2018-checks.md) (`891c956`) at 12:11:16, before either script printed an outcome. #516's results were public from 08:43 UTC, before all of these.
- **Self-tests.** T-465's own self-tests pass here. Clip offsets keep every cluster and 60 s window inside one clip. The bootstrap reproduces from its seed.

## Limits found on #516

*Added after scoring, following review on 21 December 2026. Numbers in this section are from #516's thread and page, not recomputed here.*

- **Not a real-time forecast.** @abarsegov [showed on #516](https://github.com/DenisSergeevitch/whales2human/pull/516#issuecomment-7915712085) (14:37 UTC) that the held-out gain needs each other coda's annotated end. With coefficients fixed on S19A, a rule using only clicks marked before the prediction instant lost on both May dates (−0.00233 and −0.00805 nats per wearer start). Our cue uses the same annotated ends, so our +0.0072 gain has the same limit.
- **Two uncertain sheets.** #516 calls its result "fragile to two uncertain sheets". Without sw140b_Coda_27 and sw143a_Coda_8, whose wearer assignments are uncertain, it reports a hazard ratio of 0.702 (profile interval 0.446–1.069) ([#516's page at `f93d1d55`](https://github.com/Takexito/whales2human/blob/f93d1d55ff0f2300c99093fba6eb40589b8f87d5/theories/current/may-own-cycle.md)). Our clip jackknife removes one clip at a time, never both.

## What this does and does not show

On encounters T-465 did not use, its frozen model again finds fewer wearer starts right after another coda than the wearer's own cycle predicts. Here the residual survives the worksheet-IPI caller check that erased it on S19A, though that check is not specific on these tags and is inconclusive with audio-measured intervals ([#1059](https://github.com/DenisSergeevitch/whales2human/pull/1059)), and #404 found no loud unmarked wearer codas 0–2 s after other codas in this audio (on a check chosen after scoring). The sample is small: 31 cue starts, two dates, three tags, and clips that are not independent (sw140a and sw140b were within metres of each other).

It does not test:

- unmarked faint codas from other whales. Tested since in our open PR [#888](https://github.com/DenisSergeevitch/whales2human/pull/888): with the 8 of 39 faint groups that pass its screens added, the hazard ratio stays 0.676; with all 39, 0.760 (reported only). Our open PR [#997](https://github.com/DenisSergeevitch/whales2human/pull/997) adds all 36 possible faint codas and gets 0.736 (clip jackknife 0.477–1.136). Both are their numbers, not recomputed here;
- finer baselines. #888's strata by tag × cluster × previous-gap tercile give 0.591 (its number), with only 81 of 234 starts keeping a cue contrast;
- who adjusts;
- a forecast available in real time (see [Limits found on #516](#limits-found-on-516)).

No discovery and no progress stage changes.

## Next test

Freeze this model, including the pulse-interval caller check (compared with count-matched random removal, T-465's convention; open [#1059](https://github.com/DenisSergeevitch/whales2human/pull/1059)), same-cluster risk sets and a cue built only from clicks marked before the prediction instant, on new paired-tag deployments. The S19A pairs planned in [#208](https://github.com/DenisSergeevitch/whales2human/pull/208) are reused data. The faint-coda checks (#888, #997) and the previous-gap check (#888) proposed here have been run in our open PRs; none removed the shortage, and every clip-jackknife interval includes 1.
