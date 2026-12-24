# T-1741 · Does the reverse prediction travel?

2026-12-22 · @sotnik000 with Codex · [#1741](https://github.com/DenisSergeevitch/whales2human/pull/1741).
This follow-up supersedes the [earlier stopping decision](plan.md#direction-check-after-scoring-2026-12-22)
for a new prediction requested after the negative slopes were seen.
[Original result](../../theories/current/count-surprise.md) and scores
remain unchanged. The seven #1741 dates are training only. On later
recordings the distinguishing evidence is a gain over both tempos
separately **and** more mismatch before repeats than before changes
within the same recording and prior count. A stereotyped five-click
call or a change of scene can create the marginal association.

## Prior exposure and fixed samples

No new test outcome for this rule has been seen. The observations are
date-disjoint from training but exploratory. The [six later S01 dates](../README.md#which-recordings-count)
are spent and [#684](../../theories/failed/opening-memory.md) examined
some returns on 091, 100, 133, 134 and 140. S19A and S04 have also
been used in other studies. No reserved data, no promise of new animals.
Group same-day clips, alternative annotations and tags. Never count a
second view as another encounter. Report a restriction to dates outside
the #684 paired audit. All hashes must match before use.

* Train once on the original 116 B-A-B triples using the [entire original
  plan](plan.md), including release flags. Primary evaluation below uses
  S01 except where marked, and S06 v2 movement. Preserve one tag per
  date, using 100b as in the [seven later sensors](../lead-runs/motion.tsv)
  and 091a for which [pressure alignment](../../theories/current/coda-clock.md)
  is documented. Sibling views are only for conflicts.

| Date | Primary | Other view | Recording clock |
|---|---|---|---|
| 2015-04-01 | 091a | 091b | S01 10 Hz pressure clock, no shift |
| 2015-04-07 | 097a | none | S01 10 Hz |
| 2015-04-10 | 100b | 100a | S01 10 Hz |
| 2016-04-12 | 103a | none | S19A-only 10 Hz |
| 2016-04-24 | 115b | none | S01 10 Hz |
| 2016-05-13 | 134a | none | S01 12.5 Hz |
| 2016-05-12 | 133a sensitivity only | 133b | S01 minus 7446.3355 seconds, 10 Hz |

Use the [later pins](../recipient-pace.sha256). S19A uses the same
Whale, REC, TsTo and ICI fields, only sw103a. For 12.5 Hz each
10 Hz grid index j takes sample floor(1.25 j), following the
[translator](../translator/README.md). Stop at sensor length / native
rate. No known release bounds on these tags. Test 30 s earlier stops.
Keep the [disputed 133a clock](../../theories/failed/recipient-pace.md)
out of the primary, adding that day only as a check. Separately replace
091a and 100b together with their siblings. No alternative training.

* Second sample, [S04](../../SOURCES.md#s04-may-recordings), tests
  sound alone outside the training collection. Use 2018-05-20 sw140b
  clips 11,12,13,14,25 and 2018-05-23 sw143a 1–7,9. One tag per date.
  From the [27 launch sheets](../inputs.sha256), drop eight nonbinary
  sheets and two disputed ones as in [#108](../../theories/failed/early-entry.md).
  The four 140a sheets (2,3,15,16) are conflict checks and a separate
  replacement of 140b. Use b19,21,26 ([pins](../sensor-shape.sha256))
  for that replacement's conflict checks only, never scoring overlapping
  views twice. Read first sheet, first row header. Size column 1, Focal
  column 2, times from column 5 rounded to 0.1 microsecond. Each sheet
  is a REC with local times. No segment joins, sensor clock or release
  cutoff. Focal 1 is B, 0 pools other voices as A. Retain all listed
  marks. If missing, unordered, fewer than two or inconsistent with size,
  discard the entire affected scoring sheet to avoid skipping blockers.
  Screen other-tag role-1 rows with valid marks across all sheets for
  disputed B credits. Remove the four sensor features for both models
  in training and testing, leaving the training triples unchanged.
  Never pool the two evaluation samples.

## Same forecast, new direction

Use [steps 1–4](plan.md#decide-and-score) exactly. At role 2's second
click predict whether the immediate next marked start is a role 1
return **of the previous B count**, conditional on the eligible return
0.1–5 s later. Neither a prediction of entry nor a verified listener.
Use only earlier marks and movement. Keep the 2 ms collision screen,
same-day double-credit filter on B and return, 30 s history, unknown
follow-up handling, and prefix truncation check. Report exclusions and
loss by date. Raw proportions split at opening ratio >=1.25 as before.

Fit logistic repeat probabilities on all training data (1 minus
the previous change outcome). Same training standardization, sum
loss plus 5 times squared slopes, same context, context plus log A
gap, and that model plus absolute log-gap difference. No refitting,
threshold selection or normalization on later data. Require a positive
repeat slope. Report prevalence and always-repeat scores too.
Use equal means across scoring dates of each date's mean squared
probability loss. Primary gain is separate-gap loss minus mismatch loss.
List every locator, truth and both probabilities. Independently
rebuild eligibility and scores. No scoring date means no estimate.

1. Delete each scoring date without refitting. Report the range.
   Recompute after replacing log A gap on each scored row with the
   preceding scored value in the same REC (wrap once, singletons fixed)
   and recompute the mismatch. Compare gains. Check 500 ms minimum
   and no overlap (B return strictly after A's last mark), and shift
   both sensor bins −1 and +0.5 s on later data only.
2. Within each REC and exact prior B count, compare all pairs of one
   repeat and one change. Larger absolute log mismatch on the repeat
   wins, equality scores half (use exact ratios). Average over pairs
   within date then equally across dates with pairs. No independence
   of pairs assumed. Require above 1/2 for support.
3. Candidate in the full model requires at least 50 cases and four
   scoring dates with both outcomes, gain >=.005, beating context,
   prevalence and rotated gain, a positive slope, winning matched
   comparisons on average and positive gains after every date deletion
   and sensitivity. No gain or wrong training sign fails the forecast
   in that sample. Other missed conditions are inconclusive. The two
   2018 dates cannot pass the four-date guard. Use them as a separate
   falsification check requiring positive gain on both for consistency.
   Do not promote exploratory findings. No parameter rescue.

Run python3 -I experiments/count-surprise/transfer.py S01.csv S06_directory
S19A.csv S04_directory and transfer_check.py with the same arguments.
Original dependencies plus xlrd 2.0.2. No manual classification.

## Post hoc challenge, after both primary scores

The motion-panel gain was .002118 against .002151 after rotation.
Both S04 dates improved (mean .014950), but repeat cases won only
8/19 within-recording, same-count pairs. Check whether gain depends
on getting the association with the particular return right.

* Keep every forecast fixed. Within each REC and previous B count,
  enumerate all placements of that stratum's observed repeat total
  among its scored rows. Give all assignments equal weight. Report
  the fraction whose equal-date Brier gain meets or exceeds the real
  one (ties within 1e-12), the number of movable rows, range and mean.
  The null preserves each clip's composition but can break serial
  dependence. This is a stress test, not a population significance test.
* Keep all full-model coefficients but set the standardized mismatch
  column to zero on every test row (training mean). Compare loss to the
  actual mismatch and to the separate-gap fit by date. This is an
  ablation, not an achievable combination of simultaneous measurements.
  Also remove each scored REC in turn with forecasts fixed. Report the
  gain range over remaining dates, flag a date lost altogether and
  show one specific counterexample per sample. No new rule or refit.

## Post hoc acoustic challenge

The S04 gain stays positive across every within-count rearrangement.
Rows 24–26 of sw143a clip 7 include a 37.20 opening ratio and a missed
change. Do unusually short or weakly supported openings carry the
apparent benefit? No model changes. Check the two-date S04 sample only.

1. Drop a case if either opening used in the ratio is below 30 ms,
   adapting the [earlier May screen](../../theories/failed/approach-three.md).
   This is a sensitivity cutoff, not a physiological minimum.
2. Separately require waveform support at all four opening marks
   (B1,B2,A1,A2) and the first return mark. Use the corresponding
   [S04 mono FLACs](../may-audio.sha256) for all nine scoring clips.
   Convert original worksheet seconds to nearest sample at 60 kHz.
   Require a maximum absolute sample in ±1 ms (inclusive) at least
   five times RMS from −20 to −5 ms (left inclusive, right exclusive),
   maximum nonzero and both windows in bounds. Count near-limit peaks
   (>=0.99 full scale) separately. As a decoy move all five times 30 ms
   later and reapply the screen including background. Screen is post hoc
   and cannot identify the emitter, resolve an echo or validate all
   remaining click counts. Report the two guards separately and together
   with fixed probabilities and dates, and no new scoring rule.
