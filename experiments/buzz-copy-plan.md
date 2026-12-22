# Plan · Does a feeding buzz forecast another whale's next minute?

@ildarshidullin-png · agent Claude Code (Claude Fable 5.2) · frozen 2026-12-20,
before any cross-whale statistic was computed. Parent tracks
[T01](../theories/current/dive-intention.md) and
[T-95](../theories/failed/shared-foraging.md). The PR number replaces `NEW`
once the draft exists. It is now [#339](https://github.com/DenisSergeevitch/whales2human/pull/339), track T-339.

## Why another buzz test

At least nineteen earlier forecasts on the Norwegian paired tags asked whether
one whale's feeding buzzes help predict the other's next minutes
([T-95](../theories/failed/shared-foraging.md),
[buzz depth](../theories/failed/buzz-depth.md),
[T-119](../theories/failed/buzz-peaks.md),
[T-101](../theories/failed/pursuit-rate.md),
[T-216](../theories/failed/regular-time.md) and open PRs #127, #148, #160,
#163, #170, #175, #179, #181, #191, #194, #228, #273, #280, #300). Each used
one to four pairs, its own score and its own baseline. Most ended "failed
here" or "inconclusive". None says **how large an effect the recordings
could have shown**, and none places the result between the two reference
points these archives happen to contain:

- **two tags on one animal** (sw19_248a/b and sw19_250a/b), which is the
  largest coupling the measurement can return, and
- **whales tagged on different dates**, who never shared a situation.

This plan pools every pair of separately tagged whales once, with one
estimator, and reports the answer as a *copy fraction* with an upper bound
and a demonstrated detection rate.

## The prediction

| Item | Frozen choice |
| --- | --- |
| Acoustic distinction | At least one terminal echolocation buzz start in whale A's minute, versus none. Buzz marks are the source teams' annotations of the tag wearer's own buzzes. |
| Caller and recipient | A is the other separately tagged whale. B is the tag wearer whose next minute is forecast. Every ordered pair is scored. |
| Prediction time | The start `u` of B's target minute. |
| Cue | A's latest minute that had **finished** by `u`: the A row whose start `s` satisfies `u − 120 s < s ≤ u − 60 s`. |
| Behavior | B starts at least one buzz (a prey capture attempt) in `[u, u + 60 s)`. |
| Horizon | One minute. The target minute starts 0–60 s after the cue minute ends. |
| Expected direction | Positive under eavesdropping or cue following: B is more likely to buzz after A buzzed. |
| Unit of comparison | The deployment date. Minute rows are correlated and are never counted as independent trials. |
| Strongest competing explanation | The shared situation. Both whales hunt the same prey field on the same schedule, and each whale's own buzzing persists from minute to minute. |

## Who qualifies

Sources, unchanged files, checked by SHA-256 before reading:

- [S148M](../SOURCES.md#s148m-norwegian-minute-records)
  `Manuscript_mtab_etab.Rd`, table `mtab`: `Tag_ID`, `Start_UTC`,
  `depth_first`, `nBUZZ`, `Session`. Buzz = 1 if `nBUZZ > 0`, 0 if
  `nBUZZ == 0`, unknown if missing. Baseline = `Session == "Baseline"`.
- [S160W](../SOURCES.md#s160w-norway-2019-paired-tags)
  `Supplementary_data.Rdata`, table `mtab`: `datetime`, `ind`,
  `depth_first`, `BUZZ_pres`, `SL_hrange_min`, and `fitBool_baseline`.
  Buzz = `BUZZ_pres`. Baseline = `fitBool_baseline`.

Seven dates with separately tagged whales:

| Date | Tags | Ordered pairs |
| --- | --- | ---: |
| 2005-07-18 | sw05_199a, sw05_199b, sw05_199c | 6 |
| 2017-07-01 | sw17_182a, sw17_182b | 2 |
| 2017-07-05 | sw17_186a, sw17_186b | 2 |
| 2019-08-29 | sw19_241a, sw19_241b | 2 |
| 2019-09-02 | sw19_244a, sw19_245a | 2 |
| 2019-09-12 | sw19_254a, sw19_255b, sw19_255c, and sw19_255d as caller only | 9 |
| 2019-09-16 | sw19_259a, sw19_259b | 2 |

sw19_255d never serves as recipient. Wensveen et al. report a depth sensor
failure on that tag and the recipient strata need depth.

Two reference dates with **two tags on one animal**: 2019-09-05
(sw19_248a/b) and 2019-09-07 (sw19_250a/b). They never enter the pooled
estimate.

A target minute `u` of B is eligible when

1. B has rows starting at `u`, `u − 60 s` and `u − 120 s` (0.5 s tolerance)
   with known buzz in all three and known depth at `u` and `u − 60 s`;
2. exactly one A row is the cue as defined above, with known buzz;
3. **primary analysis only**: the baseline flag is true for those three B
   rows and for the A cue row.

A date abstains if it has fewer than 100 eligible targets, fewer than 10
with a cue buzz or fewer than 10 without. Abstaining dates are listed and
count as "not positive" in the consistency rule.

## Score

B's own state defines strata, separately for each ordered pair:
buzz at `u − 60 s` (0/1) × buzz at `u − 120 s` (0/1) × submerged
(`depth_first ≥ 20 m` at `u`) × vertical trend from `u − 60 s` to `u`
(deeper by more than 10 m, shallower by more than 10 m, otherwise level).

The score is the Mantel–Haenszel risk difference

`RD = Σ w_k (p1_k − p0_k) / Σ w_k`, `w_k = n1_k n0_k / (n1_k + n0_k)`,

where `p1_k` and `p0_k` are B's buzz rates in stratum `k` after a cue buzz
and after no cue buzz. Numerators and denominators add across strata,
ordered pairs and dates for the pooled value. Each date also gets its own
value. If B copied A's last finished minute with probability `c` and was
otherwise independent of A given its own state, `RD` would be close to
`c`. The planted control below measures that relation instead of assuming
it.

## Comparisons

1. **Shared day (null).** Rotate the caller's whole series by `k` rows,
   `k` uniform on `[30, n − 30]`, drawn once per tag per draw. Each
   whale keeps its own rhythm and both keep the day. Only the minute
   alignment breaks. 2,000 draws, seed 20261220. One-sided
   `p = (1 + #{null ≥ observed}) / 2001`.
2. **Strangers (floor).** Replace A by every tag in the same file recorded
   at least two days away, moved by whole days so the clock time of day is
   kept. Same eligibility, at least 100 targets. Report the pooled value
   and the spread across stranger pairs.
3. **Same animal (ceiling).** On the two double-tag dates treat one tag as
   A and the other as B, both ways, without the baseline requirement.
   Report the agreement of overlapping minutes and the lagged `RD`.
4. **Time reversed.** Replace the cue by A's first minute that starts
   after the target minute has ended, `u + 60 s ≤ s < u + 120 s`. B cannot
   have heard it. A cue that B follows should give forward `RD` above the
   reversed `RD`. A shared situation gives similar values.
5. **Planted copy (positive control and bound).** Start from a shared-day
   draw. Walking forward through B's eligible minutes, with probability
   `c` overwrite B's buzz by the rotated A's cue value. Recompute strata
   and the pooled `RD`. Use `c` in {0, .01, .02, .03, .05, .075, .10, .15,
   .20}, 500 draws each. Report the mean `RD(c)`, the detection rate
   (share above the 95th percentile of the null) and the **95% upper
   bound** `c_up`: the smallest grid value such that for it and every
   larger value the observed `RD` lies below the 5th percentile of
   `RD(c)`.

## Decision, fixed now

- **Cue supported** only if all hold: pooled one-sided `p ≤ .01`; `RD > 0`
  on at least five of the seven dates; with each date left out in turn the
  pooled `RD` stays positive with `p ≤ .05`; forward minus reversed `RD`
  is positive with shared-day `p ≤ .05`.
- **Timing association without a cue** if the pooled test passes but the
  time-reversed or date rules fail. That is the shared situation
  showing up at the minute scale.
- **Refuted at the 5% scale** if `c_up ≤ .05` and the detection rate at
  `c = .05` is at least .80. If the detection rate at .05 is lower, the
  smallest grid value with detection ≥ .80 is the sensitivity limit and the
  refutation is stated at that value.
- **Inconclusive** otherwise. A pooled `RD` below zero with two-sided
  `p ≤ .01` is reported as an unpredicted reversal and is exploratory.

No threshold will be moved after scoring. Any later change is recorded
below with its reason and the earlier score kept.

## Listed in advance, never used for the verdict

- All rows with known buzz, including sonar and playback sessions, which
  can disturb both whales at once.
- Lag profile: cue offsets −15 to +15 minutes with the same strata. An
  offset peak away from +1 would point to a clock difference between tags
  (see [#148](https://github.com/DenisSergeevitch/whales2human/pull/148)).
- Without the 2005 trio, whose clocks rest on older records.
- Strata without depth and trend.
- Cue = any buzz in A's last three finished minutes.
- **Separation audit, 2019 only.** In minutes where both whales have a
  non-zero `SL_hrange_min` (range to the sonar source, km), report
  `|d_A − d_B|` as a lower bound and `d_A + d_B` as an upper bound on
  their separation. Whether B could hear A's buzzes is otherwise
  unknown.

## Guards

- Callers come from the wearer's own tag as annotated by the source teams.
  A buzz from the other whale credited to the wearer would inflate the
  overlapping-minute agreement, so that value is reported for separate
  whales too.
- Two tags on one whale are kept out of the pooled estimate. Identity was
  checked with depth only: median absolute depth difference 3 m and 18 m on
  the double-tag dates against 108–1,025 m for every other overlapping
  pair.
- All views of one date stay together. Nothing is fitted, so there is no
  train and test split to leak.
- Missing buzz annotation is "unknown", never "no buzz".
- A recorder position is known for neither whale in most minutes. No
  claim about hearing, intent or causation will be made from a positive
  score.

## Already seen

Before this commit I looked at: column names and types in both files;
tag lists, first and last times, row counts, counts of known buzz rows,
baseline and exposure mask counts, the minute phase of each tag, overlap
durations; `Session` label counts for the 2005 and 2017 paired tags; the
overall summary of `SL_hrange_min`; depth agreement between overlapping
tags (identity check above); Table 1 notes in Wensveen et al. No buzz
value of one whale was compared with anything from another whale.

All seven dates were scored for related forecasts in the PRs listed
above, and their summaries are public. As owner I also ran
[T-119](../theories/failed/buzz-peaks.md) and #228 on the 2005 and 2017
pairs. This is therefore a **reanalysis of used recordings**, exploratory
with respect to independence. It adds no encounter. The pairs of sw19_254a
with the three sw19_255 tags appear to be new to this repository. The new
elements are the pooled estimate, the two reference points, the planted
control and the bound.

## Verify

```sh
python3 -I experiments/buzz_copy.py "$D"            # primary and all controls
python3 -I experiments/buzz_copy_check.py "$D"      # independent recount
```

`$D` holds the two unchanged source files. The first command prints the
inventory of eligible and excluded minutes by reason, the 2 × 2 counts by
date (after a cue buzz: buzz, no buzz; after no cue buzz: buzz, no buzz),
`RD` by date, the pooled `RD`, each comparison and the verdict. The second
is a separate implementation that must reproduce every count and `RD` at
the primary setting.

## Decision log

1. **Before scoring, with the code written and tested on synthetic series
   only.** No real cross-whale value had been computed.
   - The planted copy overwrites every recipient minute that has a known
     cue, not only baseline minutes, so the recipient's own history in the
     strata stays consistent with what was planted.
   - On two synthetic persistent series the score read 0.002 with no
     copying, 0.022 at a copy fraction of .05 and 0.105 at .20. Because
     the strata hold the recipient's own last two minutes, part of any
     copying is already in its history. The score is therefore read
     through the planted curve on the real recordings, as planned, and
     never as the copy fraction itself.
   - For two tags on one animal the lagged score is nearly undefined: the
     recipient's own last minute is the cue. The same-animal reference is
     the raw difference in buzz rate at the overlapping minute and at the
     lagged minute. The same two raw differences are printed for separate
     whales.
   - The draft is [#339](https://github.com/DenisSergeevitch/whales2human/pull/339),
     so the track is T-339.

2. **First score, commit `7ad8370`, full draws, nothing changed.**
   11,795 eligible targets on seven dates, none abstaining. Pooled score
   +0.0265 against a shared-day null of +0.0001 (SD 0.0095), one-sided
   p = .0050. Positive on 3 of 7 dates. Without 2019-08-29 the score is
   +0.0102 with p = .165. Time reversed +0.0247, forward minus reversed
   +0.0018 with p = .43. Planted detection .81 at a copy fraction of .03
   and .998 at .05. Upper bound .075. Strangers +0.0019. By the frozen rule
   this is a **timing association without a cue**: the pooled test passes,
   the date rule, the leave-one-date-out rule and the time-reversal rule
   all fail.

3. **Independent recount, commit `57f2b44`.** [buzz_copy_check.py](buzz_copy_check.py)
   was written from this plan without reusing the scorer. It finds rows by
   searching start times and sums minute by minute. It reproduces the
   inventory, the four counts and the score on every date, the pooled
   score and the time-reversed score. Its first comparison run reported
   one mismatch that was a reused variable name in the checker itself.
   After that fix all values agree. This checks arithmetic on the same
   recordings.

4. **Post hoc checks, exploratory, behind `--explore`.** Added after the
   first score to ask why two dates carry the association.
   - Depth correlation of each pair at overlapping baseline minutes, with
     the same rotation null. One date passes p ≤ .01 (sw19_241a/b, +0.504).
     sw19_259a/b reaches +0.740 on four hours (p = .020). sw19_254a and
     sw19_255b run opposite at −0.679 (p = .019).
   - Dive starts and lengths for those three pairs, a dive being at least
     ten consecutive minutes at 20 m or deeper.
   - The score split by that date and the rest: +0.0921 (p = .0015) and
     +0.0102 (p = .18). Planted control on the rest: bound .05.
   - The caller's depth class at the cue minute added to the strata. The
     in-step date falls to +0.0195 (p = .23). Pooled +0.0239 (p = .019).
   - Lag profile and time-reversed score by date.

   Code changes after scoring: the `--explore` section, the `cdepth`
   option, a stratum table sized from the data, the count of distinct
   recipient minutes and the raw reference lines for separate whales. The
   primary output is byte-identical to the first score apart from the new
   first line. No threshold, stratum, date or exclusion in the plan
   changed.

5. **Where the result goes.** The frozen verdict is a timing association
   without a cue, and the bound of .075 misses the plan's stricter .05
   target. The cue prediction is filed under
   [failed theories](../theories/failed/buzz-copy.md) with the
   association, the bound and the in-step account kept visible.

6. **Correction to the separation audit, made before review.** The plan
   called `SL_hrange_min` the range to the sonar source in each minute and
   proposed a lower and an upper bound from the difference and the sum.
   Table 2 of Wensveen et al. defines it as the **minimum** source
   distance since the session began, and the article describes subtracting
   it from 25 km. The file agrees: across 30 sessions the value rises 888
   times, stays 271 times and never falls. The first output therefore
   mislabeled its columns. Its "lower" values were valid gaps. Its "upper"
   values bound nothing. The corrected audit converts to km, works by
   session and reports only the gap, which is a lower bound on the
   distance between the whales at the moment the source was closest to the
   nearer one. The two tags count minutes up to 30 s apart, which can
   shift the bound by about 0.2 km. The first printout, kept for the
   record (pair, minutes, lower min / median / max, "upper" min / median):
   241a+b 120, 0.06 / 1.16 / 2.04, 19.17 / 38.21. 244a+245a 80,
   12.53 / 20.43 / 23.56, 14.51 / 22.85. 255b+c 16, 5.03 / 5.32 / 5.55,
   23.53 / 27.12. The audit was listed as descriptive and never entered
   the verdict. The wording of the plan above is left as frozen.

7. **Review of `f5739c3`, 2026-12-21. The time-reversal requirement could
   not detect a lead, and the 7.5% bound is narrower than I wrote.**
   @DenisSergeevitch, citing [T-368](../theories/failed/buzz-direction.md)
   by @9yocat-rgb, pointed out that 11,050 of the 11,795 forward minute
   pairs recur in the time-reversed score with the two whales' roles
   swapped. My own count agrees: 11,771 reversed pairs, 11,050 shared.
   Row 43960 of sw19_259b and row 43661 of sw19_259a are one such pair.
   I designed that comparison and did not see this. Because both whales
   of a pair take both roles, the pooled forward and reversed scores are
   nearly one measurement, and the fourth requirement of the decision
   rule could not have told a leader from none. The frozen verdict keeps
   its label, since the date rule and the leave-one-date-out rule fail
   without it. The reading "no better forward than backward" is
   withdrawn from the title, the report and the records.

   Added behind `--explore`, after all earlier output, all post hoc:
   - The overlap counted by date.
   - **Recipient held fixed.** For each ordered pair, the forward and
     reversed scores on the recipient minutes eligible with both cues:
     11,741 minutes, pooled +0.0261 and +0.0251. Each difference has a
     two-sided tail from 2,000 draws that rotate every tag within its own
     record, so that both roles of a pair see one alignment. One of 25
     ordered pairs has p ≤ .05. The mean absolute difference, weighted by
     the forward weight, is 0.0382 against 0.0335 (SD 0.0071), p = .24.
   - **Planted one-way copy.** On each date one whale drawn at random
     leads and the others copy its last finished minute; every record is
     rotated. The pooled forward-minus-reversed difference stays between
     +0.0001 and +0.0018 at every copy rate up to 20%. The mean absolute
     difference detects a rate of 10% in 82.8% of draws and 5% in 29.2%,
     and its grid bound is 10%. The primary score's grid bound in this
     model is 15%.

   The 7.5% of entry 2 is a grid value for the planted model of this
   plan: every recipient copies every caller at one rate, on callers
   rotated within the day. It is now worded that way everywhere. The
   percentile rule cannot cap copying of other kinds. The note on
   sw19_255d now quotes Table 1, note 2 of Wensveen et al.: the tag
   "suffered a depth sensor failure during the baseline period". The
   4.3 hours released from it look regular, and the plan's choice to use
   it as a caller only stands as frozen.

   The output before the review section is byte-identical to the
   previous revision. [buzz_copy_check.py](buzz_copy_check.py) now also
   recounts the overlap and all 25 pairs of recipient-fixed scores and
   agrees. No threshold, stratum, date or exclusion changed.
