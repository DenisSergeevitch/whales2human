# Can two early recording groups predict the lag in three later ones?

T-3278 follow-up - @ivanbaluta - 28 December 2026.
Exploratory. Fixed before making new links or scoring late errors.

## What is new?

On the same 31 March 2015 encounter, [T-3278](../hear-who-copies/clocks.tsv)
fit all 176 retained coda pairs from 090a/b together, after screening
by the observed lag. Its -5.647 ppm slope and 1.495 ms residual SD
are known, as are the [excerpt summaries](../hear-who-clocks.tsv).
Can a line fitted on the first two numbered groups alone predict
every retained difference in the next three within 100 ms, even
when the matching rule never checks the lag?

[T-596](../../theories/failed/early-clocks.md) checked calibration
available before particular forecasts. [T-660](../../theories/failed/lag-window.md)
extrapolated from two recent anchors. [#3259](https://github.com/DenisSergeevitch/whales2human/pull/3259)
held out excerpts. Here a single early fit must transfer without
updates across complete later groups. A stable rate predicts a
gain over holding the most recent group's offset. Variable sound
paths, timing errors or an accidental rhythm match could defeat it.
The target is an arrival difference between two lists. It includes
sound travel. No independent clock, source, listener or future
action is observed. The 100 ms scale is one 10 Hz sample as in
[#4296](https://github.com/DenisSergeevitch/whales2human/pull/4296).
This cannot measure alignment between sound and movement in a tag.

## One reused date

Use the original [S19A](../../SOURCES.md#s19a-retagged-deployment)
retagged table by Maor Assayag, Shane Gero, Orr Paradise and Roee
Diamant, from Dominica Sperm Whale Project recordings.
[CSV at aab40e2](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv),
SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`
as in [the manifest](../inputs.sha256). Local use, separate terms
unclear. No redistribution. S01, S82R, other tags, photos,
S06 movement and S429C search lists on the same date are related
views. Use none for scoring. No new animals or encounters.

1. Read UTF-8 CSV, header line 1. Take sw090a (A) and sw090b (B).
   Verify the two date spellings 31-03-2015 and 31-מרץ-2015.
   Group by the three digits after the tag in REC before the
   underscore. Pool all suffixes within a tag and number. These
   are table groups, with no independent check of WAV boundaries.
   We inspected fields and row counts only for this replay.
   Expect A/B counts 131/83, 66/69, 13/13, 74/73, 49/57 in
   groups 001 through 005. Stop on unexpected counts or dates.
2. Use decimal seconds. Require finite nonnegative TsTo, integer
   nClicks from 4 to 41 and all nClicks-1 consecutive ICI fields
   starting at ICI1 finite and at least 0.015 s. Drop other rows.
   Ignore padding. See [known faults](../../tools/known-faults.md).
   Use neither Focal nor Whale. Both tags can credit their own
   wearer. A click shared between nearby rows or an echo can
   still mislead this test. Missing links do not imply silence.
3. Within each number link A and B rows of the same length if
   every corresponding interval differs by at most 0.002 s,
   following the [T-3278 gap comparison](../hear-who-copies/score.py).
   Both rows must have exactly one candidate before any rejection.
   Count each accepted pair once. No onset difference, lag mode,
   coda type, annotated pair table or order filter. This strict
   screen can miss real copies as [T-3074](../../tools/coda-pairs.md)
   shows. Report losses and ambiguous edges. For a decoy repeat
   the whole search with B gaps in reverse order, keeping the
   group and counts. Count accidental links without fitting them.
4. Freeze the prediction after groups 001 and 002. Require every
   eligible later onset to follow every eligible early onset on
   its own tag. Fit y = TsTo(A) - TsTo(B) against x = TsTo(B)
   on all early pairs by ordinary least squares with an intercept,
   equal weight per pair. Compare to the median y in 002 and to
   the pooled early median, averaging middle values for even n.
   Predict A onset as B onset plus predicted y. This is an offline
   timing audit. Matching itself requires the completed coda.
   Never refit on groups 003, 004 or 005.
5. For each test group and rule report median and maximum absolute
   error, count within 100 ms inclusive and the worst pair by
   original CSV line (lowest A then B on ties). Average the three
   group medians equally. Report the gain over the 002 median
   after omitting each test group. Also drop each distinct early
   B REC in turn, refit the line and report the worst late error
   over those fits. If a refit lacks two distinct B times, flag
   it as missing. These are sensitivities within one date.

## Decision

Need at least three links in each of five groups, nonzero early
time variance and strictly later test times. Otherwise inconclusive.
Require every late error of the line at most 100 ms, its median
absolute error strictly below the 002 constant in every later
group, and at least five times as many original as reversed links
over the three test groups together. Otherwise retire this joint
claim. The pooled comparison and omissions are descriptive. No
trial-level uncertainty or physical drift inference. No second
filter for implausible lags. Check boundary ties, ambiguous links,
a known time trend and an outlying late arrival on artificial
data first. Independently rebuild links and scores.

Python 3.12, standard library only. From the repository root run
`python -I experiments/coda-clock-transfer/test_method.py` then
`python -I experiments/coda-clock-transfer/run.py retag.csv`.
