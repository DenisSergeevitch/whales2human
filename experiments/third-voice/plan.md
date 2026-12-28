# Does a third voice enter on the pair's projected beat?

2026-12-27 · @dKosarevsky with Codex · [T02](../../theories/current/shared-rhythm.md)
· exploratory on spent dates. No reservation.

[#51](../../theories/failed/thirdvoice.md) and
[#3320](../../theories/failed/third-listener.md) used prior outside
voices and selected a next start, #3264 [tested shortening](../../theories/current/before-third.md)
before a new number, and [#3756](https://github.com/DenisSergeevitch/whales2human/pull/3756)
examines the most recent other role. On these same Dominica dates,
can the projected beats of **both** active roles locate the second
in which an outside number appears, even if an incumbent starts
again first? If the pair's clocks jointly matter, predicting high
risk where their peaks coincide should improve on the two peaks
added separately and distinguish earlier from later seconds inside
the same bout. A busy recording, a previously marked third role
already due back, or a label change could masquerade as an invitation.
We know the 2 March dominance in #51 and our #3658 and #3670,
and the two-role [#1390](../../theories/failed/before-both.md)
and [#3853](https://github.com/DenisSergeevitch/whales2human/pull/3853)
results. This is a new risk set and target. No discovery, hearing,
translation or unmarked listener response claim.

## Frozen opportunities

Use all [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment)
rows in [inputs](../inputs.sha256), digest
17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856.
Group within Tag, REC and Bout as in #3264. No pooling numbers
between blocks. Separate annotation sensitivity on [Sharma et al.,
S01](../../SOURCES.md#s01-dominica-dialogues) sperm-whale-dialogues.csv
1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2,
exact REC, first six characters tag. Keep all views of each date
together. Use [register](../../tools/encounters.csv) tag days
106/114/119 in 2014 (Apr 16/24/29), 061/078/085/090/091/097/100
in 2015 (Mar 2/19/26/31 and Apr 1/7/10), 103/115/133/134 in 2016
(Apr 12/24, May 12/13), 103 absent in S01. Combine 090+091
and 133+134 as adjacent groups in every split. Do not mix sources,
transfer names, align clocks by raw time or interpret Focal or IPI.
May 2018 sheets have only two label bins and cannot supply this test.

Use integer 0.1 µs ticks rounded half-even separately on TsTo
and each ICI in seconds. Reconstruct marked clicks by accumulating
all positive ICI1–40 (S01 through 28). Sort by onset then CSV
line, header line one. Start from the first whole second t at
least 7 s after first block onset, through last marked click
inclusive. No extrapolation across block boundaries. Use only
marks strictly before t. Require exactly two distinct local Whale
values starting in [t−7,t), no tied onsets there and no click
in that interval from any other row's role outside the pair.
Thus 'quiet' means missing from these seven seconds of **marks**.
Name A the latest starter, B the other. No earlier C required.
Recompute features with all future marks removed and a synthetic
start exactly at t. Count dropped clocks and decisions.

Score Y=1 if any role outside A and B starts in [t,t+1), even
if A or B starts again first. Count only the earliest outsider
(line breaks ties), record lag, intervening incumbent, first
appearance in block vs return, and whether that outsider was the
most recent one historically. Y=0 otherwise. Censor a whole
decision after issue if t+1 exceeds the last marked click in
the block. Count those and show how many already have an outside
mark. Also refit scoring all issued ticks to the observed edge,
including partial seconds, purely as sensitivity. Missing marks
do not establish silence. The target is a table entry on a single
recorder. No preselection on future presence of three roles.

## The clocks and forecasts

Fit on all other date groups for each held group, no intercept
sharing or tuning across folds. Logistic regression, minimize
summed natural negative log likelihood plus sum of squared slopes,
unpenalized intercept, no scaling. Use a constant training
proportion as reference. Abstain on a single-class training fold.

* History uses log1p of block age, counts of all starts in the
  previous 7 and 30 s, outside starts and distinct outside roles
  in the previous 30 s, and age of the latest outside start capped
  at 30 s (also 30 if none). Include the indicator for an outside
  number ever seen before t, and its most recent role's projected
  peak (zero without history). All lookbacks left inclusive.
* Activity adds log1p of latest start age, gap between the last two
  starts and number of starts less than one second old, pooled.
* Separate adds, for A then B, log1p age, log1p count over 7 s,
  log1p estimated period, indicator at least two starts in 30 s
  and the projected peak. Period = median successive gap among
  the last at most four starts of that role in [t−30,t), falling
  back to 4.4 s (rounded #1390 typical) if fewer than two.
  For any role with a start in 30 s, at offsets u=.05,.15,...,.95
  evaluate exp(−2(age+u−period)^2), as in #1390, with ages in
  seconds. Peak = mean of these ten values. No wrapping forward.
* Joint adds the mean of the ten pointwise A and B products.
  Constrain only this slope to be nonnegative for a shared beat.
  As a contrary check refit it constrained nonpositive. As a timing
  decoy instead reverse the B grid in the product and refit with
  nonnegative slope. This preserves both one-role peak means.

Primary score mean (p−Y)^2 over ticks within group then equal
over groups. Give pooled counts, log loss, range omitting each
test group and results by date group. Report alarms above each
fit's own training 90th percentile (linear interpolation),
hits, false alarms and misses. To separate location from prevalence,
for each positive measure the fraction of negative ticks ranked
below it, ties within 1e−12 half, within the same block, unordered
active pair and ever-seen-outside flag. Average over supported
positives then equally over supported groups, count unsupported.
Report first appearances and returns separately.

Require at least 20 positive ticks in total across at least
five groups and 10 rankable positives in at least three groups.
Otherwise inconclusive. Require Joint at least 1% lower squared
loss than Separate, beating Activity, opposed and reversed,
positive gains vs Separate after every group deletion and on
the checks below, and a higher within-block rank than Separate.
No selected alarm cutoff or claims of negative biological evidence.

## Assignment and timing challenges

Refit separately on S01, excluding 061b on S19A, using the
alphabetically first tag present per date on S19A, shifting
the grid by +.5 s (same block limits), restricting to ticks
with at least two starts each for A and B in the 30 s history,
and a stricter S19A screen. For the strict check omit 078c/091a
(clock skips), 133b (missing Focal), 119 and 090/091 (wearer
conflicts), 061b (pooled labels and lost clicks). Exclude a
tick if a row starting in [t−7,t+1) has missing Focal, count
mismatch or a gap <15 ms, or two rows starting there with
different roles share any click within 2 ms. This retrospective
quality check can use future clicks. See [known faults](../../tools/known-faults.md).
S01 133a's time origin can change grid phase. S01 is a reused
alternate reading only. Report roles still unresolved.

For every scored S19A entry look up all [#3074](../../tools/coda-pairs.md)
other-tag matches of its line. For each match shift t to preserve
the exact lag between t and the entry on that view. In that block
report whether the matched role has any click in the preceding
seven seconds, whether a full lookback exists, and whether the same
two-role eligibility holds with that matched role outside. Do not
transfer numbers between tags. This alignment is retrospective,
depends on the supplied match, and cannot validate the source.
Count unique entries with links too. Shared clicks, echoes, time
errors, faint marks and masking can all change the labels. There
are no guaranteed direct arrivals, verified three-way localization,
movement or contact times. Check main counts and comparison by
a second implementation. Next seek continuous localized trios.

## 2026-12-27 · After scoring

Of 54 entry ticks in 4,670, 27 were first appearances. The joint
model gained one hit but lost .00000595 on squared loss. The
within-block rank was .803 vs .802 for Separate. Four of five
linked events had full history on the other view and all four
were already active there. Two are the #3264 first entries and
two are returns after a gap. The following checks are descriptive
only and retain every primary forecast.

* Could a simple timing cue do as well? Add the negative of
  elapsed time since last start as a ranking score (shorter
  predicts higher). Repeat the ranks using only negative seconds
  containing an incumbent start, and separately only earlier
  negative seconds in the same stratum. Give group sensitivities,
  report comparison counts, and quantify what the additional
  alarm changed. Count any incoming role tied with an incumbent
  and multiple outside starts in one window.
* For each link show previous onset of the matched label on
  either recorder relative to its local issue time, and all
  #3074 links joining starts in the two seven-second histories.
  Compare time offsets of each prior link from that of the
  target. When linked, check whether a preceding row and the
  target have different roles on the first tag and equal roles
  on the other. This cannot be repaired by renaming roles.
  Count how many linked targets have this witness even requiring
  four aligned clicks on both the prior and the target match
  and relative onset lag disagreement <=5 ms (#3074 click
  alignment tolerance used here as a descriptive filter).
  Vary the second tag issue by ±200 ms, #3074's search allowance,
  and check if at least one same-role **prior start** stays
  inside the lookback for every shift. Exclude the matched
  target itself. This tests history stability only, without
  claiming the target stays ahead of every shifted issue or
  proving the matching calls are the same acoustic event.

## 2026-12-27 · Same positives for the timing comparison

The all-control and incumbent-only ranks were .803 and .577
but covered 53 vs 40 positives. Compare all, incumbent-start and
no-start negative controls on identical positives where all
three are available. Also give all-control ranks on the exact
40 for comparison. No new forecasts. Joint sounded on 24/27
returns versus 8/27 first appearances. Break these counts and
all opportunities down by the ever-seen-outside flag known at
issue, also without 061b using the original predictions. Show
how many correct alarms had an incumbent intervene. These are
descriptions of selection and exposure, not a cue for the next
caller. Report blocks, lead ranges and outcomes by alarm.
