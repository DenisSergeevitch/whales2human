# Does another table mark trains missing from the coda worksheet?

T02 · @weals-theater with OpenAI Codex · 21 December 2026

## What is known

This is an exploratory measurement audit. In [#126](https://github.com/DenisSergeevitch/whales2human/pull/126)
@vezmenov found one usable clock among twelve file names shared by
[S62R](../SOURCES.md#s62r-remote-codas) and
[S120](../SOURCES.md#s120-dominica-pulse-intervals). Subtracting
20 s on CETI23-225 left 180 S120 marks in range, 56 sharing
peaks with worksheet marks. [#220](https://github.com/DenisSergeevitch/whales2human/pull/220)
also cautions against treating reused pulses as other callers.
[@storozhukkk's #579](https://github.com/DenisSergeevitch/whales2human/pull/579)
found 61 waveform and 63 spectral candidates in this file. Its main
question concerns quiet overlaps. I read these reports and the code
and checked the input hashes. The match of the *remaining* S120
marks to the *unmarked* trains has not been scored here.

If genuine pulses are missing from the coda sheet, I expect at
least one clear train with three or more of its peaks independently
locatable from a second table. Detecting the same loud pulses in
both searches, copies, coincident clicks, echolocation or multiple
whales could all generate agreement. A set of pulses need not be
a coda. No independent observers, channels or biological replicates
are assumed. This is retrospective. There is no identified sender,
recipient, behavioral target, prediction time or forecast horizon.
Its use is to test the interpretation of an apparent wait between
marks before trying a response forecast.

## Freeze the screen

- One mono file, 13 March 2023, 96 kHz, 130 s. Use both CETI23-225
  files from [the #126 manifest](coda-sonar.sha256) and Mevorach
  et al.'s IPI_dataset.xlsx at 547f93d (SHA-256
  `8e54f3e28d422e004c0f9be8ede57bc4be7744584ef63f45cf6561229749927e`).
  No split, tuning or search for a better offset. Abstain on a
  failed hash, count or #126 clock replay. Do not extend this clock
  to any other file.
- First reconstruct the two audio-only searches of #579 pinned at
  [45724424](https://github.com/storozhukkk/whales2human/tree/45724424a0884a73d4ac19bf0831be9cc3a3cdd0/experiments).
  Use A (quiet_detect.detect) as primary, B (quiet_spectral events
  and runs) separately as sensitivity. Preserve their 7 and 6
  decimal time formats. No pooling. Freeze candidates before the
  join. Deduplicate exact rows of positive first-sheet XLS times.
  Show #579's zero hits at ±1 ms, then require **every** candidate
  click to be strictly more than 5 ms from **all** worksheet
  marks for primary eligibility.
- For each S120 first-click mark (sheet R, trimmed file name),
  round TOA to nanoseconds and subtract 20 s. Keep [0,130).
  For any timestamp choose the earliest absolute maximum within
  ±192 samples inclusive of the nearest sample, clipped to the
  file, once on raw samples and once on the causal 4th-order
  Butterworth 2–20 kHz bandpass of #126. Withhold S120 marks
  within 2 ms of a worksheet mark or sharing either corresponding
  maximum with any such sheet entry anywhere. A match requires
  centers within 2 ms **and** identical maximum indices on both
  signals. Reject ambiguous links if either side has multiple
  matches. Veto reuse of either physical peak within a detector.
- Flag a candidate as a possible copy if one worksheet row has
  at least three distinct matching mark pairs with signed offsets
  within ±350 ms, spanning at most 3 ms in offset. Use one-to-one
  chronological pairs. Show scores before and after removing these
  candidates. No attempt to infer direct paths.

## Decision and checks

Primary statistic is the number of eligible **non-copy A trains**
with at least three distinct matched clicks. Report all misses,
complete trains and matches including the first click separately.
The primary count must be positive and exceed every one of 40
controls shifting all retained S120 times together by ±50, ±100,
…, ±1000 ms. Clip without wrapping, recompute peak matches at the
shifted times on the fixed candidate set. These are clock checks.
For support beyond individual coincidences also require beating
at least 950 of 999 controls that keep the same number of matching
clicks per 10 s block. In increasing block order roll the observed
binary hit stream of eligible non-copy candidate clicks in time
order to the right, drawing numpy default_rng(225579).integers(n,
size=999) for every block of n ≥ 2 clicks, including zero shift.
Recount trains with at least three hits. These descriptive controls
can preserve entire runs. They do not supply an exchangeable null
or independent encounter uncertainty. With at least one eligible
train, zero is a failed prediction. No eligible trains or a positive
count missing a control is inconclusive. Separate the factual
inventory of matches from any claim about their concentration.

Report B and the 1 ms exclusion as diagnostics only, also tighten
match tolerance to 1 ms, and remove each occupied 10 s candidate
onset block in turn from the primary count. For each primary hit
train whose first click matches, show its position between adjacent
distinct worksheet starts, if bracketed. Report how much earlier
that candidate would interrupt the gap, conditional on counting it.
These are intervals between pooled marks. No inference about a
whale's silence, identity, hearing or reply. Check the counts and
sample indices with a separate implementation.

## After the count · 21 December 2026

[Run before these diagnostics](https://github.com/weals-theater/whales2human/commit/49cc51e5ffa38bc70345b2680894a18402c08695).
The first three of five A26 clicks matched, the sole qualifying train
among 27. It would split a 2.592 s interval at 1.417625 s. All 40
clock shifts lost but 577/999 local rolls tied. B gave 0/28. The
primary verdict stays inconclusive. Both analyses and all outcomes
above are known. The following post hoc challenges use those same
inputs and do not supply a new test date or change any threshold.

1. Why did so many rolls tie? For each eligible train enumerate all
   circular offsets of the 10 s click blocks that touch it. Report
   which can reach three, and the exact fraction reaching three for
   any such train. If only one block can contribute, list the fate of
   all its offsets. Compare to the frozen simulation.
2. Where does detector B first lose the A26 sequence? At ±1 ms trace
   all five across its event list and retained trains. At the event
   stage check the fixed B amplitude, spacing and autocorrelation
   requirements as needed, then B grouping if all three shared
   peaks survive. Report agreement at the click level separately
   from agreement on a group. Do not tune or rerun with looser cuts.
3. Could the first three matches share a strong precursor outside
   the worksheet? Test the specific rival of a near-constant delayed
   replica. For each raw maximum, use 96 samples [−48,+48) around
   it on the causal filtered trace of #126. At integer lags from
   6 through 50 ms inclusive, compare to earlier 96-sample windows
   using absolute cosine similarity (either polarity) with earlier
   energy at least equal. For one shared delay allow ±24 samples of
   lag variation per click. Maximize the weakest of the three best
   similarities at each common delay. Flag at ≥0.70. Check the same
   test on all five clicks, and the reverse direction separately.
   Validate on a synthetic copy at 20 ms with inverted polarity and
   ±24 samples of jitter, and an isolated synthetic target. The
   6 ms lower bound avoids most within-click lags used by the two
   searches. A failure can exclude only this narrow copy model.
   A match could also be repeated pulse structure. No claim about
   a direct path, caller or coda. Check independently.

## Do the published pulse measurements show the same change?

[Diagnostics](https://github.com/weals-theater/whales2human/commit/8fe5c95afcca3c4a59f09f1b5d945960fb5299d7)
put all five A26 peaks in B's event list. B's lags are 259, 259,
274, 274, 259 samples. The third and fourth each miss B's running
0.12 ms tolerance by 0.03625 ms. The narrow replica screen found
no equally energetic window on either side. Only one block can
supply a qualifying train, with 8/14 possible offsets.

Last post hoc attribution check on the same 13 March clip. The three
matched pulses have known workbook row numbers. I have seen the
S120 column names and [#120](https://github.com/DenisSergeevitch/whales2human/pull/120)'s
published method. I have not compared the IPI values of these rows.
For each of the phase, cepstrum and autocorrelation columns in ms,
would a rise of more than 0.12 ms from the median of the first two
to the third survive? Require all three columns to show that rise
to call it robust across these measurements. Also report whether
the second would have passed the same running limit from the first.
This is an audit of one numerical criterion only. Do not change
either detector. A measured failure in any column contradicts
unanimity. Otherwise missing or invalid inputs leave it unresolved.

For scale, compare B event lags to each column on all in-range S120
peaks in this recording. Use the same unambiguous dual-maximum
match within 2 ms, using the actual sample time of each B event.
Tabulate the 56 shared and the other 124 separately, coverage and
agreement within 0.12 ms among valid pairs and median absolute
difference. For each method keep numeric finite IPI in [1.5,5.5] ms
as in the phase range of #120. Do not replace missing values.
Events before grouping, workbook estimators and the detector can
share measurement errors. No source identification or change to the
primary verdict. Verify from the original sheet separately.
