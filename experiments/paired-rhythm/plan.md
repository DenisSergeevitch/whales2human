# Which of two tags carries the finer search rhythm?

28 December 2026 - @ivanbaluta - T-2648 follow-up, exploratory.
Plan before matching or scoring these pairs. No new encounters.

## Two different questions

[#4268](https://github.com/DenisSergeevitch/whales2human/pull/4268)
distinguished two rhythms matched in thirds on nine other dates.
On the paired dates here, [T-2648](../../discoveries/click-imprint.md#does-the-trace-identify-a-caller)
compared a train with its reversal after scoring. It gave 66.84%
on the listing tag and 51.20% on the other tag. Reversal can change
a gradual speedup. We use the same clocks and ask whether the listing
tag still has a larger advantage over a time shift when both sensors
face the same two candidates at the same average pace in each third.

If so, does subtracting the substitute's score also **improve the
choice of tag** over comparing the two scores for the listed train
alone? We will test both rules on exactly the same windows.
Either sensor can favour either rhythm. We know previous results,
the [T-2648 counts](../click-imprint/paired.txt), the
[magnitude check](../../theories/failed/clicks-without-direction.md)
and the [grid control](../motion-phase/README.md). No tuning.

The label means "this file lists this train". The wearer need not
have produced the clicks. This check uses both complete recordings
after the train. It cannot establish sound arrival, hearing, caller
identity, a listener response or a new translation checkpoint.

## Inputs and split

Use [T-2648's files and checksums](../click-imprint/README.md#inputs-and-commands)
and its [paired diagnostic](../click-imprint/plan.md#diagnostic-on-the-same-mechanism-after-the-train)
at `8c7be21d2867c3aacb1f1f42d9c9fc5aca8b942b`.
Dominica Sperm Whale Project recordings, Tiago A. Marques supplement
[S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
for sorted unique sss times, Jacobs et al.
[S06 v2](../../SOURCES.md#s06-depth-and-posture) for 10 Hz A and M
and @yesetsissenov [S1821W](../../SOURCES.md#s1821w-wear-estimates)
for wear. Verify hashes. Use only local inputs, no source rows in Git.

Use first-tag seconds. Add the offset to the second list and subtract
it when reading that sensor. The [parent's table](../click-imprint/plan.md#same-five-records-no-reserved-dates)
gives native wear limits. H is the midpoint of their untrimmed
intersection on the common clock. Add 11.23 s to the end of 091a
for H. When reading 091a, reject blocks whose closed interval padded
by 18 s touches [6432,6443.23]. After it subtract 11.23 s for this
sensor only. All views and reannotations of each date are spent.

| Date | First / second | Offset (s) | Early blocks | Late blocks |
| --- | --- | ---: | ---: | ---: |
| 29 Apr 2014 | 119a/b | 1870.17 | 249/116 | 303/272 |
| 2 Mar 2015 | 061b/c | 3833.84 | 172/199 | 99/202 |
| 31 Mar 2015 | 090a/b | 1449.72 | 148/202 | 203/209 |
| 1 Apr 2015 | 091a/b | 2011.47 | 148/152 | 192/203 |
| 19 Mar 2015 | 078a/b | 1224.22 | 31/0 | 173/211 |

- Use [bouts](../click-maker/click_maker.py) on the two lists. Seek
  five-mark runs with second start minus first in [-3,3) s, first
  gaps >0.2 s and corresponding gaps differing by <0.002 s. Sort
  unique (first time, delay) tuples for all five marks. Append to
  the most recently created chain ending within 60 s with delay
  change <0.02 s, else start one. Keep at least 12 tuples. Expect
  1, 2, 3, 3, 0 chains respectively.
- Cut each common-clock list at gaps outside [0.25,1.5] s. From each
  run start take disjoint blocks of 48 marks, dropping remainders.
  Exclude blocks touching a first-clock chain span expanded by 60 s.
  Apply the skip rule and require the block inside both native wear
  intervals trimmed by 48 s. Keep blocks ending strictly before H-60
  or starting strictly after H+60. Verify the table above. Require
  20 blocks per list per half. Thus exclude 078 throughout scoring.
- For each tag fit on all its own blocks of the opposite half of
  that date. The split is within-mount calibration, not a claim
  about generalization to unseen whales. Never pair across halves.
  Require at least 20 matched pairs per listing direction per date
  combining halves and all four complete dates, else inconclusive.

## Choice of schedules

Use the [#4268 matching rule](https://github.com/ivanbaluta/whales2human/blob/a84a4eb50138dad580509120d34cb106f25b852d/experiments/matched-search-rhythm/plan.md#match-without-the-sensor)
separately per list and half without movement data. In time order take
each unused block and an unused partner starting at least 36 s after
its end. Require longer/shorter duration at most 1.05 overall and
1.10 for each section (indices 0-16, 16-32, 32-47). Minimize the
largest section ratio, earlier partner on a tie. Discard unmatched
blocks. Exchange in both directions, mapping donor times linearly
inside each section to preserve the four receiving anchors exactly.
Apply both schedules to both sensors. No file label enters the vote.

## Scores

Use [score.py](../click-imprint/score.py) vector and template unchanged.
Take second differences on the three axes. At each click interpolate
linearly at its sample position (10t) and two samples each side.
Normalize the 15-vector (zero stays zero), then average over clicks.
On each calibration block subtract the mean vector at shifts of -17
and +17 s. Solve for the mean contrast through its population
covariance plus 0.1 times the mean diagonal on the diagonal. Normalize
to unit variance under that matrix. Abort on nonfinite used samples,
failed calibration or missing pins.

1. Dot each test vector with its own sensor's fitted template. The
   margin is the listed score minus the substituted score. Each tag
   votes for the listed timing if its margin is positive. Count ties
   as half throughout. Show joint votes, losses and block locators.
2. L and C are the proportions choosing the listed rhythm on the
   listing tag and companion. For each subtract its mean at -17 and
   +17 s, moving both candidates together. Primary D is the resulting
   lift on L minus that on C. A common trace on aligned clocks should
   give little difference. A list-specific trace predicts positive D.
3. Also pick the tag with the larger margin. Compare its accuracy F
   with picking the tag with the larger listed score alone (B).
   Evaluate both at the original and shifted times. Fold exchanges
   together per pair, then pairs equally within listing direction
   across both halves, the two directions equally per date, dates
   equally. Counts pool decisions. Report each date, single-date
   omissions, a second mean grouping 090/091 and the fraction of
   all date sign flips giving at least the observed D. Even 4/4
   positive dates can only reach 1/16 under exchangeable signs.
4. For timing sensitivity keep all assignments and fits fixed.
   Move only the companion's readout (including both shifts) by
   -0.25, -0.10, +0.10 and +0.25 s separately. Give all four D
   values and the adverse bound allowing either direction on each
   date its largest companion lift including zero offset. These are
   stress tests, not travel-time bounds. Repeat the nominal test
   on M. Both sensors share a mount.

## What could this study detect?

Before reading sensors, check the same pipeline using synthetic
10 Hz records. In table order give tag j (zero based, first then
second) a fresh NumPy default_rng(28122028+j). Draw standard normal
samples in row-major order, (native wear end + 50) * 10 rows by three.
Add 0.5 on axis one at the nearest sample floor(10t+0.5) for each
mark of **all eligible blocks** on that list, using native time.
For a second version start with the same noise and give both tags
the same pulses from both lists, adding overlaps. Refit separately
in each version. This checks sensitivity and timing-grid bias at
one arbitrary strength. It does not measure biological power.

Require own-only D of at least five points and absolute equal-pulse D
below five, else inconclusive. On real acceleration require D and
listing lift each at least five percentage points overall and after
omitting any date, D positive on all four dates, with 090/091 grouped
and under the adverse timing bound. Require D at least five points
above equal-pulse D overall. A miss retires this fixed contrast.
Separately call the margin useful **over B** only if F reaches 55%,
beats its shifted mean and B by at least five points overall and
keeps a positive lead over each after every date deletion. Report
failures even if the primary contrast holds.

Clocks, filtering, sound paths, vibration, list construction and
other unmarked animals could all affect this comparison. We need new
calibrated recordings with an independently identified source to
test attribution. No inference from missing marks to silence.

Python 3.12, NumPy 2.2.6, SciPy 1.15.3, one BLAS thread.
Run `python -I experiments/paired-rhythm/run.py clall.txt --control`
then `python -I experiments/paired-rhythm/run.py clall.txt S06`.
Rebuild the main counts and scores independently before review.
