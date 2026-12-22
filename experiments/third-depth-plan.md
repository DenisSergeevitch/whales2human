# Does a feeding mark on A predict B and C closing their depth gap?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

A feeding buzz could signal a productive layer. If both companions
approach it, their vertical separation may shrink. Predict that a
marked start on A raises the chance that B and C are at least 10 m
closer in depth two minutes later. Both may already be converging
or sharing a dive phase. Neither endpoint includes A.
[#199](https://github.com/DenisSergeevitch/whales2human/pull/199)
selected one companion, [#334](https://github.com/DenisSergeevitch/whales2human/pull/334)
chose between donors, [#578](https://github.com/DenisSergeevitch/whales2human/pull/578)
tested the third whale's buzzing after a change of source and
[#617](https://github.com/DenisSergeevitch/whales2human/pull/617)
tested speed convergence within a pair.

## Two Norwegian trios

Use the two sets in #578. Train on the single July 2005 encounter
with A successively 199a, b and c. Keep midnight together. Test
on 12 September 2019 with A = 255d. Its pressure record is
unreliable. Use only the acoustic flag and released baseline mask
there. Exclude 255a on the same animal as 255b and 254a from a
different experiment. Treat metadata conflicts, mask construction,
unmeasured range and assignment as limits. Use published wearer
annotations. A zero allows an ongoing buzz or other clicks.
No waveform, direct-path check or identified reception.

- S148M, Isojunno and field teams, `S148M/Manuscript_mtab_etab.Rd`
  SHA-256 `966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb`.
  Use Tag_ID, Start_UTC, Session Baseline, nBUZZ > 0 and depth_first.
- S160W, Wensveen and field teams, `S160W/Supplementary_data.Rdata`
  SHA-256 `aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8`.
  Use ind, datetime, fitBool_baseline, BUZZ_pres > 0 and depth_first.

We know the recordings from related work. A clock and completeness
check found at most 660, 664 and 659 windows for the three training
roles and 232 in the test. Of all 235 baseline flags on 255d,
116 were positive. No outcome or score for this comparison examined.

## Frozen comparison

Let B be the alphabetically first of the other two tags. At its
boundary t take the most recent C boundary u at or before t, age
under 60 s. Use contiguous minute grids in tenths of seconds.
Take A's last boundary s at or before u−60 s, less than 120 s
before u. Require valid depth and baseline at offsets −3 to +2
minutes on B and C and known flags on both at −3 to −1. Require
three complete baseline minutes of A flags ending at s. Predict
at t whether the absolute difference between B and C depths at
their respective +2 boundaries is at least 10 m smaller than now.
These are lagged samples. This cannot establish horizontal closing.

For k = 0, −1, −2 use absolute B–C depth gap and their mean depth.
Add absolute gap at −3, the absolute gap projected two minutes
ahead by continuing both latest changes, and summed B+C buzz
flags at −3, −2, −1 separately. Include A's two earlier flags.
Add A's latest flag. Expect a positive slope. Fit on 2005 only,
equal weight per A then per decision. Standardize by weighted
training mean and population SD, dropping constants. Minimize
weighted squared error plus .01 times sum of squared standardized
slopes and free intercept. Clip to [0,1]. Compare Brier loss to
the baseline, training prevalence and the straight projection
under the same 10 m rule. Lower is better.

Report all misses, largest help and harm, cases by A flag and
fixed-prediction loss after deleting each successive 30-minute
block starting with the first eligible t. Also keep decisions
greedily two minutes apart. Rotate the test A cue through every
cyclic offset in time order at fixed fits. Count the fraction
matching or beating observed gain within 1e−12 including zero.
As a separate timing control repeat everything with B and C
interchanged on both trios. No pooling the two grids.

Require 100 training and 100 test cases and at least 20 of each
test flag and outcome. Otherwise inconclusive. Retire if slope or
primary gain is nonpositive. A candidate needs ≥1% relative gain,
lower loss than both simple comparisons, positive gain on every
block deletion, in the spaced subset and with the alternative
clock, and rotation fraction ≤.05. Otherwise inconclusive.
Only one test encounter. No inference from independent minutes.
Run `python3 -I experiments/third_depth.py DIR` with NumPy and
rdata. Independently verify the assignments and forecast scores.
