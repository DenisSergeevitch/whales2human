# Does one whale speeding up its sonar predict more movement in another?

2026-12-21 · @ormeilu with OpenAI Codex · exploratory · [Listener question](../../theories/current/dive-intention.md)

The two whales might step up activity together when searching for prey.
Alternatively a change in sonar pace tells us about the animal making
the clicks, and any resemblance reflects shared depth or movement already
under way. Test whether a shorter recent gap relative to A's own earlier
pace predicts greater acceleration variability on B in the next 10 s.

I have seen the coda result [T-18](../../theories/failed/acceleration.md),
the [#429](https://github.com/DenisSergeevitch/whales2human/pull/429)
clocks and copy warning, and results including vertical travel
[#472](https://github.com/DenisSergeevitch/whales2human/pull/472),
heading [#480](https://github.com/DenisSergeevitch/whales2human/pull/480),
turns [#496](https://github.com/DenisSergeevitch/whales2human/pull/496)
and rhythm [#568](https://github.com/DenisSergeevitch/whales2human/pull/568).
Reuse #472's two windows and T-18's movement measure. I inspected the
click header, input manifests and sensor variable shapes, no scores
for this question. These encounters cannot independently replicate anything.

## Make the decision

- Use Marques et al.'s [S429C](https://github.com/lazarevtill/whales2human/blob/bf7fda791578f0b717482478ec27681b58f63890/SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
  and Jacobs et al. [S06 v2](../../SOURCES.md#s06-depth-and-posture)
  at [these pins](inputs.sha256). Both directions of one pair per date.
  Add [#429's offsets](https://github.com/lazarevtill/whales2human/blob/bf7fda791578f0b717482478ec27681b58f63890/experiments/next_click.py)
  to the second device. Development 2014-04-29 119ab +1870.17 s,
  2015-03-02 061bc +3833.84, 03-19 078ac +2466.84, 03-31 090ab +1449.72.
  Check within-tag pressure against depth at marked clicks. Investigate
  before scoring if median absolute discrepancy exceeds 2 m. The clocks
  are retrospective calibration, independent of the forecast outcome.
- Issue at multiples of 10 s on tag one, starting with 60 s joint
  history, ending inside both records. Use [T-13](../recipient_turn.py)
  release limits. Take the last 10 Hz sample at or before each cutoff.
  Let u = issue minus 5 s. A and B must be ≥100 m at u, B also at issue.
  Five seconds allow propagation and clock error but guarantee neither
  direct arrival nor hearing. Assume each stream represents its wearer
  provisionally. Different depth records can establish separate wearers,
  not the source of each mark.
- Sort unique click times. Reject a possible copy if two runs of five
  consecutive marks start within 3 s of each other and all four gaps
  agree within 3 ms, with both runs completed by u and at least one
  mark in (u−30,u]. Reject a ≤5 ms within-tag gap ending in the last
  20 s through u. On each tag require ≥5 regular gaps (0.2–1.5 s,
  inclusive) ending in each of (u−20,u−10], (u−10,u] and a final regular
  gap ending within 2 s of u. Missing marks never mean silence.
  Cue = log(earlier median / recent median), positive for speeding up.
- Follow B even if clicking stops. Activity is log population SD of the
  norm of the three-axis acceleration vector over (issue, issue+10 s],
  100 samples. Count missing, nonfinite or zero-SD windows separately.
  The proxy may reflect tag motion. It cannot identify a stroke.
  Same-time directions share an encounter, and successive windows
  have separate outcomes but correlated predictors.

## Score and try to break it

Hold out each entire development date. Fit linear ridge, equal date
weights then equal rows within date, training-only population scales,
free intercept, weighted mean squared error plus .01 times sum of
squared standardized slopes. No optimization.

1. For each whale use depth, pitch, signed and absolute vertical speed
   and log activity over the last two 10 s blocks through u (block-end
   depth and pitch, endpoint speed), plus log earlier median gap.
   For B include these movement features over the final 5 s through
   issue too. B alone uses B's features and its own cue. Context adds
   A's features and absolute depth difference at u. The proposed forecast
   adds only A's cue to context. Also compare repeating B's latest
   10 s activity through issue and removing B's cue from context
   to measure how much the wearer's own change helps.
2. Primary score is mean squared error on log activity, averaging dates
   equally. Report date results, affected forecasts, misses and signs.
   Need ≥100 scored rows on each of ≥3 dates or inconclusive. Retire
   with no mean gain over context or nonpositive A slopes in at least
   half the folds. A candidate needs ≥1% mean saving, improvement on
   ≥3 dates, all positive slopes, lower error than B alone and repetition,
   gain after deleting each date and refitting, and fewer than 50 of 999
   rotations as good. Otherwise inconclusive. Rotate A's cue within
   direction and 10-minute clock block with refitting, seed 20261221.
3. Check timing against an increase in B activity already present from
   (u−30,u−20] to (u−20,u−10] before A's recent block. Challenge copies
   using four marks within 5 ms per gap and 5 s between starts, and
   refit with a 10 s allowance. Test sensitivity to a planted 10% rise
   in B activity for each halving of A's gap, altering targets only.
   These diagnostics cannot rescue the rule. Independently rebuild
   the primary comparison and inspect conflicting examples.
4. After freezing the method, score the [spent](../README.md#which-recordings-count)
   2015-04-01 091ab pair separately with development fits, +2011.47 s
   and ±11.27 s challenges due to the disputed clock
   [#488](https://github.com/DenisSergeevitch/whales2human/pull/488).
   No settings chosen on this date. Check known repeated wearers using
   the [T-210 key](../recipient-sex-plan.md#before-scoring).

Planned commands from the root with NumPy and SciPy, original inputs in
an external directory D. Each CSV must include tag and time locators,
outcome, forecasts and signed error savings. Keep these local.

    python -I experiments/search-effort/score.py D --rows D/dev.csv
    python -I experiments/search-effort/score.py D --april --rows D/april.csv

## Implementation decisions before scoring

[T-687](https://github.com/DenisSergeevitch/whales2human/pull/687) ·
[original plan](https://github.com/ormeilu/whales2human/commit/4c587886d8ca1033b59b34fa87b5b3c009fd2a50)

Use nanosecond rounding for click times and integer centiseconds for offsets.
Index zero at tag time zero. Use the full record unless T-13 specifies a
release, then stop 30 s before it. Each block gives final depth, final
pitch, signed and absolute endpoint speed and log activity. The timing
check compares the earlier log activity change above for A speeding up
versus not (unadjusted), alongside the forward change from B's last 10 s.
Report date deletion refits, including a refit excluding March 2 (second
wearer not named in T-210), and remove both March 2 and the other known
date of a repeated wearer from training in the identity check. The April
clock challenges reselect at each offset. The planted effect adds
log(1.1) × cue / log(2) to all targets before refitting. It tests the
design at a known scale, without changing history. No manual exclusions.

## Development decision before April

[Scorer freeze](https://github.com/ormeilu/whales2human/commit/3f56896a064b7907183aacf4df9208835c58b2e9).
The copy test fixture initially expected one wide match. Four are possible
(two starts on each side). Fixed that expectation before any scoring.
The independent reconstruction matches 5,726 rows. Context .18017968,
plus .18024424. Retire on the primary score despite three small date
wins and four positive coefficients. Removing 061 flips the sign. Even
the planted rise saved only .17834%, below the 1% candidate threshold.

Keep the April run unchanged. For diagnosis after looking at development,
remove each 10-minute block of test errors in turn (both directions,
fixed predictions). Also compute the best possible saving if an analyst
could multiply all fitted adjustments by one nonnegative number chosen
after seeing the targets. Report the spread of actual cue sizes to put
the planted change in context. These checks do not select a new forecast.

## After both scores

The unchanged [development fit](https://github.com/ormeilu/whales2human/commit/ae6fb54aec92bda091eee2942b2db4b96b5ab13f)
saved 0.00715% on April 1 and lost under the earlier clock. Keep
the retirement. A separate code review prompted two additional
development checks. Require the last observed gap itself to be regular,
then compare both lead times on the intersection of eligible rows.
The [report](../../theories/failed/search-effort.md) also gives post hoc
pooled counts of activity increases for intuition. We separated the
three follow-up counters (all zero), clarified output labels and
checked the primary CSVs against the originals. No rule changed.

## Replay after review, 2026-12-22

The [review](https://github.com/DenisSergeevitch/whales2human/pull/687#pullrequestreview-6453473313)
could not obtain 061c. Publish derived S06 movement summaries for the
primary comparisons, check them against the original inputs and keep
all per-forecast outputs local. S687C is [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales).
S01, S06 and S19A overlap these [same recordings](../../SOURCES.md#which-recordings-overlap).
No additional dates, partial dates or independent evidence enter here.

Both original scores are known. Before recomputing, follow the
[revised clocks in #429](https://github.com/lazarevtill/whales2human/blob/4bc282693c5733bff0049f198d68748dbe4ec3aa/theories/failed/next-click.md#a-clock-that-is-11-seconds-off)
and [#531's step sizes](../ascent-steps.md). Expect the retirement to
survive. Keep the first tag's 10 s grid in elapsed time. Restore 11.23 s
on 078c clicks and sensors from 16345.6 s and on 091a sensors alone
from 6432.4 s. Use the last available sample at or before each cutoff.
Abstain in both directions if the joint 60 s history or 10 s follow-up
touches the missing interval between samples. Keep all other rules.
Refit development, rotations, omissions, plant and April. Also cross
9, 11.23, 13 and 17 s in March with 11.23 and 11.268 s in April,
reporting primary errors at every setting. These are sensitivity
checks on the same recordings. Keep any reversal visible.
