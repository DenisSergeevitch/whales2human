# Does a third buoy agree about a missing beat?

29 December 2026 · @Serouce with OpenAI Codex · exploratory measurement test

[Our Blake test, #4624](https://github.com/Serouce/whales2human/tree/595c455abd7e090590280ac80424a20b46466756/experiments/across-the-gap)
found extra pulses in apparent gaps. No recordings here overlap Blake.
If real variation in timing travels across instruments, the witness
should beat local tempo and its own reflection on new equipment, and
**a third recorder matched without the middle should independently put
a mark near the predicted time and the selected peak**. A broad window
around a regular beat or tuning the peak to local noise would not
explain a directional timing gain on that third recorder.

We audit the measurement behind a [pause](../../theories/current/listener-summary.md).
Wait for two subsequent marks. No live forecast or assigned caller,
listener, reception, behavior or species. A shared reflection, another
source with a similar rhythm or synchronized noise could pass all checks.
No individual identification or proof of the direct path. A missing
link, missing mark or missed waveform test cannot establish silence.

## Panel before looking at this answer

Use [S09 WhaleSonic](../../SOURCES.md#s09-whalesonic), Jörg Rychen et al.,
ETH Zürich, [2026](https://doi.org/10.3929/ethz-b-000722140),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
All four drifting recorders, four hydrophones each. One 240 s interval per
date from @rskvazh's [#2110 manifest](../s09_wideband_fetch.py) at
[59fe8f20](https://github.com/DenisSergeevitch/whales2human/tree/59fe8f20f227def9ce4a68dff7a800191b8255b3/experiments).
Use the following file start times UTC and start offsets in seconds.
Include the first sample and exclude the end.

| Date | File UTC | Offset | Date | File UTC | Offset |
|---|---|---:|---|---|---:|
| 2023-12-18 | 23:53:51 | 60 | 2024-01-01 | 17:01:42 | 120 |
| 2023-12-19 | 21:55:13 | 600 | 2024-01-02 | 18:17:17 | 660 |
| 2023-12-24 | 23:05:40 | 2400 | 2024-01-04 | 20:55:35 | 120 |
| 2023-12-28 | 17:08:10 | 60 | 2024-01-05 | 11:30:00 | 780 |
| 2023-12-29 | 17:12:53 | 120 | 2024-01-08 | 16:57:00 | 120 |
| | | | 2024-01-11 | 08:00:48 | 600 |

Out of 19 slices exclude missing recorders (Dec 1, 3, 14, 22),
reported loose or missing D side sensors (also Nov 30, Dec 11), broken
B Top during the Dec 7 window and the Jan 12 calibration day. No screen
on detected activity. Prior exposure includes archive headers,
[project discussion](https://github.com/DenisSergeevitch/whales2human/issues/1062),
#2110's earlier B click totals including zero on Dec 28, @meowfield's
[#1469](../s09-3of4-pace-slices.tsv) coverage and the
[competing delay check](../id-buoycontest/README.md). The same events
can have many views. All dates spent, one test panel, no training.
Verified range access and decoding before this plan. Keep D out of the
pair analysis apart from file integrity and fixed conversion. Commit
the pair outcomes before extracting any D marks in this study.

Match filenames and source hashes to the ETH SHA256SUMS.txt
(`d7287c580b60cfe8e07f210d67327cd11735b0e2ad9eb6a4e5183366ac4fa699`).
Read only the requested HDF5 ranges. Check the [earlier digests](../s09-wideband-slices.sha256)
of B's four channels and each other Top as NumPy files. Also pin SHA-256
of each 4 × 24,000,000 matrix of little-endian float32 Pa in Top, A, B, C
order, channel first, no header. Stop on mismatch. No full-file rehash.

## Same timing test with different hardware

All times on the common recording grid. No shift or learned clock.
Resample each full channel from 100 to 16 kHz with SciPy resample_poly
(float64, 4/25, Kaiser 5.0, zero padding), divide by 512 Pa and cast to
float32. Reorder to sides A, B, C then Top. Use 512 Pa as a fixed common
scale for the excursion veto, a conservative proxy, no claim about ADC
saturation. Use the [descriptor](https://doi.org/10.64898/2026.11.02.763576)
hydrophone spacing 0.385 m rather than the frame edge. Assume a regular
tetrahedron and 1,468 m/s for every file (nominal, near the calibration
profile). Relative directions only within each short sequence on one buoy.

Keep [#4490 Current](../past-noise/detector.py) and
[lander](../adeon/lander.py) as in #4624. Fourth-order 2–7.6 kHz
Butterworth, eight-sample mean summed power [t−4,t+4), median every eighth
sample per slice second, nonpositive median disables picks. Require >15×
noise, ≥ previous and > next. Peaks <128 samples apart compete with last
kept, stronger wins, earlier on ties. Use peaks >59 and ≤ length−72,
six-pair delay fit (96 samples starting 24 before peak, Hann, 256 FFT,
±9 integer samples then ±1 in 1/16 steps and quadratic refinement).
Keep residual <0.5 sample, raw norm strictly between 0.4 and 1.6,
minimum correlation >0.35. Cast detector rows to float32. Multiply the
raw direction fit v by (0.589 × 1468)/(0.385 × 1500) for the calibrated
norm only. Require distance of that norm from 1 <0.12, minimum correlation
>0.4, SNR >11.8 dB and 2–7.6 kHz centroid <4.6 kHz. Compare unit vectors.
Round times to nearest sample, ties to even. Limits inclusive unless stated.

1. All six ordered witness W → target T pairs among Rec-A, B and C.
   For each W mark A in [8,232) s take preceding P and next three M, B, N,
   nearest in time within 6° of A and ≥150 ms from the last chosen mark.
   All four intervals 0.35–1.2 s and within 20% of their median.
2. For each T mark a in [8,232) s within 2 s of A, require exactly one
   mark within 6° of a and ±96 samples (6 ms) of each of P, B, N shifted
   by a−A. Call these p, b, n. Reject any other mark in the cone between
   p and a or b and n, counting from 150 ms after the left to 150 ms
   before the right. Keep only links where both M and (a,b) occur just
   once within this ordered pair and file. Repeat from scratch adding
   ±5 s to W for the 2 s search only. For the main unit count each
   (file,T,a,b) once across W, keeping the alphabetically first W.
3. Count T marks in that cone in [a+150 ms,b−150 ms]. Zero is a gap,
   one a visible comparison regardless of timing, more an abstention.
   No use of the middle to choose a bracket. Noise estimates and peak
   competition can still see the middle.
4. Predict q = a + (b−a)(M−A)/(B−A), halfway h = (a+b)/2,
   linear h + ((a−p)−(n−b))/6, mirror 2h−q and q±120 ms. Round
   each only at the end.
5. Align each filtered T channel j at t − 16000 VERT[j]·v/1500
   by linear interpolation in float64, using the mean raw fit v at a,b
   and the original lander VERT. In ±64 samples (4 ms), choose the
   earliest maximum of the eight-sample mean of (x1+x2+x3)²/3. Require
   ≥4× the positive median unsteered eight-sample mean of
   (x1²+x2²+x3²)/3 every eighth sample in the prediction's second.
   In [peak−12,peak+20) require signed normalized dot ≥0.35 for each
   side pair and ≥0.50 for Top vs the side sum. Zero norm fails.
   Veto absolute scaled unfiltered value ≥0.999 in [peak−32,peak+32)
   on any channel. Top enters the detector but never selects the peak.
   One hit at most. Also test q with v negated.

## Two separate decisions

**Transfer.** Subtract the best aggregate hit rate of halfway, linear and
mirror from q, recomputing the best on each subset. As in #4624 require
≥40 gaps across ≥10 file pairs (file,W,T), ≥5 dates, ≥10 per target,
≥10 with disjoint q and halfway searches (rounded distance >128), ≥40
visible comparisons with ≥70% q hits. All are outside the earlier Blake
cases. Less is inconclusive. Require ≥5 percentage points gain pooled
(one extra lead per 20 inspections), strictly positive per target, on
disjoint gaps and after each date deletion, plus ≥10 points over each
±120 ms and reversed control. Otherwise fail.

**Third buoy.** For every gap, including misses, transfer p,a,b,n from
T to Rec-D by the same four-mark rule as step 2. Require a unique D
bracket for this gap and a unique gap for this D bracket within file
and T, counting *all* candidate links before exclusions. Repeat ±5 s.
Keep unlinked, zero, one and crowded D middles separate. Where exactly
one ordinary D mark m occurs by step 3, project it back to
r = a + (b−a)(m−aD)/(bD−aD), rounded once. Do not search around q
to choose m. Compare each prediction with r within ±64 samples.

Primary third-buoy denominator is **q waveform hits with one D mark**.
Require ≥20 such cases on ≥4 dates, ≥5 disjoint and more than twice
as many unique D links on all gaps as at either shift. Below this,
inconclusive. Require a majority within 64 samples for q, a majority
also having the selected T peak within 64 of r, ≥10 points timing gain
over the best aggregate alternative, positive after each date deletion
and on disjoint cases. Otherwise fail. Report all D singles including
q misses to show the effect of conditioning, and the fraction of *all*
q hits with both kinds of agreement. Do not count unobserved outcomes
as contradictions. Show how often two targets reuse one D mark.

For both decisions give the full date table, paired wins and losses,
influence of dropping each date, and descriptive 95% linear percentile
limits on gain from 20,000 whole-date draws with replacement (all 11
dates in order, NumPy default_rng 4624 reset for each comparison, count
and omit empty draws). Repeat grouping adjacent calendar dates together,
seven groups including singletons. Neither measures independent animals.

Diagnostics, no change to verdicts. Show visible timing accuracy, all
ordered gap views before collapsing W, then drop both members of every
pair of q searches overlapping on one target in one file. Also restrict
to gaps where none of the four main searches contains an ordinary T
mark in **any** direction. Count hits whose entire q search is below or
at the original energy threshold. Check for an in-cone ordinary mark
within ±64 of q after shifting noise boundaries (prepend 8000 zeros,
subtract afterwards) or separately reducing spacing to 32, links held
fixed. Report the gain surviving both. For D timing also keep only
one use of each (file,m), alphabetically first T then earliest a.

If either decision lacks the specified counts, apply the same test
separately to a fixed supplement, the first 240 s of the first
full segment listed per date in [#1469](../s09-3of4-pace-slices.tsv).
Start offsets 180, 840, 480, 1800, 1740, 1740, 840, 4200 s on Dec 7,
11, 24, 29 and Jan 2, 4, 8, 11 respectively. Earlier than the Dec 7
fault and a different file on Dec 11. No matching prior four-minute
digests there, pin decoded matrices before scoring. These slices are
disjoint in time but six dates repeat. No pooling to change a decision.

From the repository root run `python -I experiments/third-buoy/audio.py CACHE`,
then `python -I experiments/third-buoy/run.py CACHE pairs` and repeat with
`third`. Keep cache outside the tree. Independently reconstruct links,
time comparisons and decisive waveform scores. Report disagreements,
counterexamples and limitations, then stop.

## 29 December 2026 · additional path check before scoring recordings

After the synthetic test, located the complete 1 Hz [#2110 tracks](../s09-wideband-rows/README.md)
for the main panel. All 11 × 4 × 240 positions are present. No tracks
needed for the supplement. Add a diagnostic for the strongest ambiguity,
wrong links across instruments. Keep both decisions and denominators.

Interpolate the published x,y,z at each corresponding arrival separately
(linear between integer slice seconds). In metres compute
1468 × |time difference in seconds| minus Euclidean sensor separation.
For a common emission under straight-line constant-speed propagation this
cannot be positive with exact times and positions, by the triangle
inequality. Report both nominal violations and those exceeding a 20 m
allowance. That allowance is an illustrative screen to cover a few metres
of positioning uncertainty and several milliseconds of picking differences,
not a measured error bound. On each gap check W vs T at all four flanks.
For linked D also check W vs D and T vs D. Where q hits, check W's middle
vs the actual T peak. With a single D mark check all three middle pairs.
Count cases with **any** failure per set and show the two comparisons again
on cases within the allowance. A feasible delay alone cannot establish
a common source. No coordinates in the output.

Implementation note. Source blocks use HDF5 Fletcher32. The first reader
treated a positive multiple of 65535 as zero. The Dec 19 Rec-C Tetra-B
second at file offset 648 exposed the difference. Corrected the one's
complement representation and verified the full slice against native
HDF5 before scoring. No block was skipped.

## 29 December 2026 · positive control chosen after the first two tests

The main result was 38/41 vs 23/41 for local tempo. Only two of the
38 hits had a comparable D mark. Both q and halfway agreed with both.
That triggers the eight specified additional slices. At this point
supplementary acquisition has begun. No supplementary scores and no
D comparisons on visible T middles have been computed. We already know
365 of 380 T marks alone were near q on the main panel.

Do we have enough resolution on D to distinguish the times even when T
has a visible middle? Add a **separate positive control**. It does not
change either gap test, select a replacement for D or relax any gate.
The idea is retrospective on the main panel. Use the same check on the
supplement, keeping the panels separate.

* Take the retained visible T cases from the original pair step, no
  filter on waveform hits or timing. Withhold the time of the single T
  mark from matching. Use only date, T and p,a,b,n to find D flanks.
  Repeat the original third-buoy match and ±5 s controls, including
  one-to-one competition among these visible cases per file and T.
  Keep all missing and ambiguous cases. D has already been processed
  in the main gap check. It never supplies a prediction.
* Among cases with one D mark, report timing within 64 samples of r for
  each of q, halfway, linear and mirror, then count each prediction
  that is within 64 of **both** r and the ordinary T mark. This joint
  score is the control of interest. Also report how often r and the T
  mark are within 64 of each other. We withhold times only after the
  ordinary detections. Their existence conditions this easier task.
* Use the same day and adjacent-day resampling, disjoint subset and
  individual day deletions. Count one use of each D mark as a check,
  alphabetically first T then earliest a. To interpret a positive control
  require ≥20 comparisons on ≥4 dates, ≥5 disjoint, more than twice the
  shifted D links at either shift. Require a majority of joint q matches,
  ≥10 points gain over the highest aggregate alternative, positive on
  disjoint cases and after each date deletion. Otherwise call it failed
  with enough comparisons, inconclusive with fewer. No inference from
  visible cases to the probability a gap is a pause or to the correctness
of a proposed insertion.

## 29 December 2026 · inspect a clock slip before the supplement

The visible control gave 50/53 joint matches against 11/53 at best.
After seeing that result I ran the same path check on the visible
triples, substituting the observed T time for a waveform peak. Two of
the three misses reuse one D mark on Dec 19. The A and B middles are
827.0625 ms apart with only 132.58 m between sensors. Even the flanks
violate the bound in both transfer directions. This is a post-result
counterexample. Keep both rows, every miss and all earlier decisions.

Before any supplementary scoring, extend the descriptive path check to
all retained visible and gap cases in both panels. For the supplement
use x,y,z at 1 Hz from the same HDF5 intervals, linear interpolation and
the same 1468 m/s and 20 m allowance. Use the ordinary T middle when
visible, otherwise the selected peak for q hits only. Report how many
cases exceed the allowance on any W/T flank, on any of the three paired
flanks when D links, and separately on middles. Show the paired gap
scores and the visible joint comparison keeping only cases within the
allowance on all available flanks **before consulting middles**. This
is a flag on fixed links. Resolving collisions anew or changing which
witness wins would be a different experiment. No new success threshold.
Keep all counts even if no more such cases occur.

## 29 December 2026 · after both panels, check joint consistency

The supplementary replay gave 9 vs 7 hits in 12 gaps. Its one D mark
agreed with the Jan 4 C peak. At that peak all six pairwise delays
passed the spacing check. This prompted a stricter question. Could
one point give all four times together? This check was chosen after
the scores and the Jan 4 power inspection. It changes no decisions.

Use both panels. Take every retained gap hit with a single D mark and
a second witness for the same target bracket, even if that witness
misses. Two qualify, Dec 18 and Jan 4. For the middle take the actual
times on both witnesses and D, and the selected peak on the target.
Also check each of the four flanks separately. Keep the same 1 Hz
tracks, interpolation and nominal 1468 m/s. No new time corrections.

At each time test for any common point in 3D under this exact model.
Relative to A let b be the displacement of each other buoy and d its
arrival delay times speed. If R is distance to A and x the point
relative to A, solve the three linear equations
`b·x + d R = (b·b − d²)/2` together with `x·x = R²`.
Use the solution line of the linear system and both roots of the
resulting quadratic. Check nonnegative distances and all original
range differences to 0.00001 m, a numerical check only. Record whether
a solution also exists at negative z. No search across other possible
peaks or speeds. Report no positions. Exact incompatibility can come
from measurement error. Existence says nothing about bottom depth,
source identity or reflections.

No exact root occurred at any of the ten sets of times. To put that
result on a scale, also report the largest absolute delay error in
metres across the six pairs at **one approximate point** per set.
Fit only the point by unweighted least squares on all six range
differences minus speed times delay. Hold observed times, positions
and speed fixed. Use SciPy least_squares, trf, linear loss, analytic
Jacobian, all three tolerances 1e−11, at most 2000 evaluations.
Start at the sensor mean displaced down in z by half the largest
pair separation. Bound z above by zero. Report the achieved error
even on nonconvergence. This is an upper bound on the best possible
worst discrepancy, no success cutoff or inferred uncertainty.
