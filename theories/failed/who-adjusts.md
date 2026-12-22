# T-901 · Can codas that began before the wearer finished show who adjusts?

@lemonleks with omp (Claude Opus 5.5) · [#901](https://github.com/DenisSergeevitch/whales2human/pull/901) · 21 December 2026 · Test proposed in [T-465](https://github.com/DenisSergeevitch/whales2human/pull/465) · [Plan, frozen before scoring](../../experiments/who-adjusts-plan.md) · [Counts before scoring](../../experiments/who-adjusts-checks.md) · [Replay](../../experiments/README.md#who-adjusts)

*The whole question on one page: [The pause after another whale's coda](../current/pause-summary.md).*

*Update, 22 December 2026: [T-1232](../current/wrong-labels.md) finds opposite patterns in the two sets pooled here, but does not show that they differ. In 2014–2016 the silence follows mostly codas near the wearer's own pulse interval, as wrong caller labels would make it. In 2018 it follows mostly the others, but only with the worksheets' pulse intervals.*

**No. Under the frozen rule the test cannot separate the two accounts.** At the same point in the wearer's own calling cycle, the wearer starts less often after another whale's coda ends: T-465 on the 2014–2016 tags, T-516 and T-738 on the 2018 tags. T-465 itself now reports that this residual is not robust to post hoc alternatives (0.89–0.95×, intervals include 1; [its page](https://github.com/Takexito/whales2human/blob/b1daba0c6b0e5234198f6692c4275d58c72fbc21/theories/current/own-cycle.md) in open PR #465). The two accounts are a wearer that waits and callers that time their codas to the wearer's quiet spells. If a coda's length is fixed when the caller begins it (an assumption, see Limits), a coda that began before the wearer's own coda ended could not have been timed to the pause. After the ends of such codas, the wearer started 30 times against 34.6 expected (hazard ratio **0.91**, date jackknife 0.52–1.60). This estimate is uninformative. It fits no effect, and it fits an effect as large as the one after other ends (0.75). All 30 of those starts fall in the first 3 s of the pause, so these codas cannot reach the later part of the pause, where T-465 already placed the shortage. @abarsegov posted the same split on the 2014–2016 tags ten minutes before this plan was frozen, so that part of the test is exploratory ([added after scoring](#added-after-scoring-following-review)).

## Added after scoring, following review

*21 December 2026. The plan, both scripts and the scored numbers are unchanged. Post hoc numbers come from [`who_adjusts_posthoc.py`](../../experiments/who_adjusts_posthoc.py), which imports the scorer unchanged. Every output is recorded verbatim in [who-adjusts-output.md](../../experiments/who-adjusts-output.md).*

- **Earlier work, not cited when the plan was frozen.** @abarsegov posted the same split on open PR #465 at 14:36:04 UTC on 21 December ([comment](https://github.com/DenisSergeevitch/whales2human/pull/465#issuecomment-7915684233)). This plan was pushed ten minutes later, at 14:46:16. He split T-465's cue at the wearer's last click on the 2014–2016 tags, with T-465's code at `82356744`. His results (his numbers, not recomputed here):
  - calls yet to begin: 111 starts vs 131.80 expected, HR 0.764 (0.641–0.911);
  - calls already underway: 19 vs 21.03, HR 0.865 (0.497–1.506);
  - calls already finished: 5 vs 4.70, HR 1.033 (0.374–2.852).

  His comment also scored a rule, with coefficients locked on S19A, on the two May 2018 dates of #516. Those are the S04 dates here. The plan's sentence "Nobody has split the cue by when the other coda began" was false when it was frozen. The plan did not cite the comment, and we cannot show whether it had been read before the freeze. **The S19A part of this test is therefore exploratory.** That covers the 2014–2016 row below and S19A's share of the pooled score. The plan itself is left unchanged.
- **Reconciliation.** Our pre-committed cue joins his "already underway" and "already finished" categories, and our post-committed cue is his "yet to begin". On the 2014–2016 tags alone, this PR gives:
  - post-committed: 111 starts vs 132.78 expected, HR 0.764 (0.559–1.045). His "yet to begin" has the same count and hazard ratio, with a slightly different expectation (131.80) and a narrower interval;
  - pre-committed: 25 starts vs 26.57, HR 1.033 (0.556–1.921). This equals his "already finished" HR, but it is a different quantity. It covers both of his smaller categories (19 + 5 = 24 starts in his split, 25 here), in a model that adds running and onset covariates.

  Both analyses find that most of the shortage follows calls that began during the pause. Neither can say anything about the calls that began earlier.
- **The late-pause result repeats T-465.** T-465 already split its cue at 3 s since the wearer's own end: HR 1.20 before and 0.575 after ([own-cycle.md](https://github.com/Takexito/whales2human/blob/b1daba0c6b0e5234198f6692c4275d58c72fbc21/theories/current/own-cycle.md) in open PR #465). The plan lists that split under "Already seen" and took the 3 s band from it. The band model's post-committed late term (HR 0.64) is a sensitivity re-run of that post hoc split, with running and onset covariates and S04 added. It is **exploratory** and is not a finding of this PR.
- **p = 0.056 is not a near miss (post hoc).** The two uncertainty measures disagree. Under the 499 rotations, β_pre has median +0.278 and SD 0.177, and 13 rotations fall at or below the observed −0.090. The date jackknife SE is 0.285. The rotation p therefore measures distance from a null centred at +0.28, not at 0. The jackknife is 1.6 times wider and puts 0 well inside its interval. For β_post, the rotation median is +0.073 (SD 0.085) and the jackknife SE is 0.127. We have not established why the rotation null for β_pre sits above 0.
- **Minimum detectable effect (post hoc).** At two-sided 0.05 with power 0.8, the pre-committed cue would detect only a hazard ratio of 0.45 or lower with the jackknife SE, or 0.61 or lower with the rotation SD. A pre-committed effect as large as the post-committed one (0.75) would probably be missed. The self-tests do not show more. The listener world is all-or-nothing: the wearer never starts within 2 s of any end (β_pre −3.76). The caller world asks only that |β_pre| < 0.2, which the observed −0.09 also meets.
- **Recount scope.** The recount prints the pooled, per-cohort, band and no-run-on coefficients with their intervals, the O, E_own and E_rot counts, the rotation p values and the verdict, and these agree with the scorer to six decimals. It prints the caller-check coefficients but not that row's counts or intervals, which come from the scorer alone.
- **Gate counts that do not match.** The plan requires the two scripts' gate counts to match exactly. They disagree on one row, other codas that began after the wearer's end: 7,865 vs 7,969 on S19A and 1,426 vs 1,444 on S04. The definitions differ. The scorer counts codas that end within 60 s of the wearer's end, because it walks other ends in (E_j − 2 s, E_j + 60 s]. The recount counts codas that begin within 60 s, wherever they end. The post hoc script prints both counts. The difference is the 104 and 18 codas that begin inside the window and end after it. The plan's wording ("within the 60 s window") allows either reading. These counts describe exposure only and enter no score, and every other gate count matches. Neither script was changed.
- **By date (post hoc).** Pre-committed and post-committed starts against E_own on each date of the pooled primary:

  | Date | Starts | Pre O | Pre E_own | Post O | Post E_own |
  | --- | ---: | ---: | ---: | ---: | ---: |
  | 2014-04-16 | 73 | 0 | 0.41 | 3 | 5.86 |
  | 2014-04-24 | 23 | 3 | 1.39 | 4 | 2.91 |
  | 2014-04-29 | 2 | 0 | 0.00 | 0 | 0.00 |
  | 2015-03-02 | 378 | 14 | 13.31 | 69 | 76.90 |
  | 2015-03-19 | 60 | 0 | 1.32 | 8 | 8.14 |
  | 2015-03-26 | 184 | 3 | 5.43 | 10 | 14.78 |
  | 2015-03-31 | 59 | 0 | 0.99 | 2 | 7.13 |
  | 2015-04-01 | 21 | 0 | 1.13 | 2 | 2.40 |
  | 2015-04-07 | 13 | 0 | 0.00 | 3 | 3.87 |
  | 2015-04-10 | 67 | 5 | 2.17 | 5 | 6.81 |
  | 2016-04-12 | 40 | 0 | 0.05 | 1 | 2.90 |
  | 2016-04-24 | 6 | 0 | 0.00 | 1 | 0.65 |
  | 2016-05-12 | 18 | 0 | 0.00 | 0 | 0.00 |
  | 2016-05-13 | 15 | 0 | 0.36 | 3 | 0.43 |
  | 2018-05-20 | 129 | 5 | 6.58 | 16 | 21.07 |
  | 2018-05-23 | 105 | 0 | 1.43 | 10 | 11.13 |

  Pre-committed starts occur on five dates, and 14 of the 30 fall on 2 March 2015. Three dates run against holding back, with more starts than expected: 24 April 2014 (3 vs 1.39), 2 March 2015 (14 vs 13.31) and 10 April 2015 (5 vs 2.17).
- **Other wording changes in this revision.** "Failed on one condition only" is dropped. An O = 0 cell now reads "no events". The fixed-end premise moved to Limits as an assumption. The early-window caveat was added. The self-test β values are credited to the scorer.

## Why this test

Timing alone cannot show who produces the shortage. Assume a coda's end is set when the caller begins it (see Limits). Then a caller that began before the wearer's own coda ended could not use anything the pause revealed. Under "callers adjust", ends of such pre-committed codas carry no association with the wearer's next start. Under "the wearer adjusts", they carry the same association as other ends at the same point in the wearer's cycle.

## The test

- **Cohorts.**
  - S19A: T-465's cohort on the 2014–2016 [S19A](../../SOURCES.md#s19a-retagged-deployment) tags, with T-465's post hoc duplicate rule: 1,002 intervals and 959 starts on 14 dates.
  - S04: T-738's cohort on the 2018 [S04](../../SOURCES.md#s04-may-recordings) tags: 244 intervals and 234 starts on 2 dates.
  - Pooled: the two together. Both use T-465's and T-738's code unchanged, and reproduce their hazard ratios (0.776 and 0.676).
- **Model.** T-465's model, with one free baseline per tag over elapsed time since the wearer's own last end. The cue is split:
  - **z_pre:** another coda ended in the last 2 s and began at or before the wearer's end;
  - **z_post:** it began after.

  The model also includes:
  - recent other activity and the wearer's own recent calling, as in T-465;
  - a coda still running (T-465's recommended covariate);
  - a coda begun in the last second, #737's onset effect. Without it, the onset excess would load onto z_post alone.
- **Scoring.** 499 rotations of the other voices, each coda moving as a block, and a delete-one-date jackknife. A band model splits both cues at 3 s since the wearer's own end, so the two kinds of ends can be compared at the same point in the wearer's cycle.

## Results

| Cue | Starts with the cue (O) | Expected at equal own time (E_own) | Expected under rotation | Hazard ratio | Date jackknife | Rotation p (two-sided) |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| Began before the wearer finished (pre-committed) | 30 | 34.58 | 39.70 | **0.914** | 0.523–1.598 | 0.056 |
| Began during the pause (post-committed) | 137 | 164.98 | 315.48 | **0.751** | 0.585–0.963 | 0.004 |

**Frozen verdict: not separable with these data.**

- **The rule for "the wearer adjusts" was not met.** It needed a two-sided rotation p of at most 0.05 and got 0.056. Its two sign conditions held: the hazard ratio is 0.750 without the dominant date (2 March 2015), and 0.639 on the 2018 tags alone (5 starts against 8.0 expected). HR_pre is uninformative. The rotation null sits above 0, and the date jackknife puts 1 well inside its interval ([added after scoring](#added-after-scoring-following-review)).
- **The rule for "consistent with caller timing" failed too.** It needed post-committed ends to show a shortage early in the pause, at the same point where pre-committed ends occur, and they did not.

**Where the shortage sits** (band model; **exploratory**, a re-run of T-465's 3 s split with running and onset covariates and S04 added):

| Cue, by elapsed time since the wearer's own end | O | E_own | Hazard ratio | Date jackknife |
| --- | ---: | ---: | ---: | --- |
| Pre-committed, first 3 s | 30 | 34.10 | 0.945 | 0.533–1.674 |
| Pre-committed, after 3 s | 0 | 0.48 | no events | |
| Post-committed, first 3 s | 48 | 42.59 | 1.052 | 0.452–2.447 |
| **Post-committed, after 3 s** | **89** | **122.39** | **0.639** | **0.497–0.822** |

A coda that began before the wearer finished can cue only within about one coda length plus 2 s of the wearer's end. Only 11 of 308 such codas end more than 1 s after it, so after 3 s the pre-committed term has no events. Its fitted value (0.737, with a narrow interval) comes from the ridge penalty, not from the whales. In the first 3 s, with running codas and onsets in the model, neither kind of end comes with fewer starts than expected. The frozen cue window (t − 2, t] includes the first 0.25 s after an end, where T-465 found an excess (O/E_own 1.47). The early-band values near 1 may therefore combine an excess and a shortage.

**Reported, not decisive.**

| Variant | Pre-committed: O / E_own, hazard ratio (interval) | Post-committed: O / E_own, hazard ratio (interval) |
| --- | --- | --- |
| 2014–2016 tags alone (**exploratory**: same split posted earlier by @abarsegov) | 25 / 26.57, 1.033 (0.556–1.921) | 111 / 132.78, 0.764 (0.559–1.045) |
| 2018 tags alone (clip jackknife) | 5 / 8.01, 0.639 (0.309–1.321) | 26 / 32.20, 0.709 (0.357–1.406) |
| Without the running and onset covariates | 0.808 | 0.746 |
| Caller check: other codas near the wearer's pulse interval removed | 25 / 21.14, 1.305 (0.766–2.222) | 105 / 120.32, 0.821 (0.602–1.122) |

The pre-committed estimate leans towards holding back on the 2018 tags, and without the dominant date. It sits near 1 on the 2014–2016 tags and above 1 once codas near the wearer's pulse interval are removed. In the same pooled model the onset covariate has a hazard ratio of 2.33 (1.47–3.70), #737's effect.

## Checks

- **Independent recount.** [who_adjusts_check.py](../../experiments/who_adjusts_check.py) was written from the plans alone, reusing the earlier blind recounts of #465 and #738 and no scorer. It matches, to six decimals, every number it prints: the coefficients and jackknife bounds, the O, E_own and E_rot counts, the rotation p values and the verdict. It prints the caller-check coefficients only; that row's counts and intervals come from the scorer. Its gate count of codas that began after the wearer's end uses a different definition ([added after scoring](#added-after-scoring-following-review)).
- **Before scoring.** GitHub's activity log for the fork records the plan (`a339230`) at 14:46:16 UTC on 21 December. The scorer, the recount and the [counts before scoring](../../experiments/who-adjusts-checks.md) (`c1cf02d`) follow at 14:52:24, before either script fitted a model.
- **Self-tests.** Both scripts check the window edges, rotation of whole codas and two synthetic worlds. The β values in this item come from `who_adjusts.py --test`. The recount builds its own balanced worlds (`Random(17)`) and prints only pass or fail. In the scorer's world where the wearer waits after any end, both coefficients come out negative (−3.76 and −5.99). In its world where callers place only their in-pause codas before the wearer's quiet spells, the pre-committed coefficient stays at −0.03 and the post-committed one falls to −4.78. These worlds are all-or-nothing. They show that the code separates the two accounts at extreme effects, not that this sample detects a realistic one.
- **No change after scoring.** The plan, both scripts and the gate are unchanged since `c1cf02d`. The post hoc script was added after review.

## What this does and does not show

The test refutes neither account, and it says nothing about meaning or cause. Codas begun before the wearer finished end almost only in the first 3 s of the pause, so they cannot test who produces the later shortage that T-465 reported. The pre-committed estimate (0.91) is uninformative: its interval includes both no effect and the post-committed effect. Where the shortage sits within the pause repeats T-465's post hoc split, and here it is exploratory.

Limits:

- **Assumption: a coda's end is fixed when the caller begins it.** No source here shows this. A caller could stop early or add clicks after hearing the wearer's end, which matters most for codas that span it. Such codas would be counted as pre-committed even though their end was timed to the pause, and the contrast would shrink.
- **The early window.** The frozen cue window (t − 2, t] includes T-465's excess in the first 0.25 s after an end. T-465 recommends (0.25, 2] for new tests. This test did not use it.
- **Low power.** The pre-committed cue detects only a hazard ratio of about 0.45 or lower (post hoc, above).
- **Prior split.** The 2014–2016 split was posted before the freeze and is exploratory here.
- **Data.** The recordings are reused, other voices are not identified, and sw061b dominates the 2014–2016 tags.
- **Travel time.** It classes a few codas that the caller began before hearing the wearer's end as post-committed. That dilutes the contrast without creating one.

## Next test

The lever must reach the late pause. On paired tags, each whale's codas come from the tag it wears, so the other whale's own calling rhythm can be measured on its own tag. Split late ends by whether the other whale's own rhythm made that end due. If the wearer still holds back after ends its partner's rhythm set, the partner did not time them to the wearer. [#208](https://github.com/DenisSergeevitch/whales2human/pull/208) planned the own-tag design on the S19A pairs; open PR [#979](https://github.com/DenisSergeevitch/whales2human/pull/979) found it can be built only on sw091a/b, so this needs new synchronised tags.
