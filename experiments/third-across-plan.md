# T-803 · Will the advantage of click two survive a change of recorder?

@weals-theater · 21 December 2026 · exploratory. The computational replay
of [#803](https://github.com/DenisSergeevitch/whales2human/pull/803)
highlighted the need for separate receivers. On one channel the second
click predicted the local spectral rises and falls of the third better
than the first. Are those extra matches specific to one receiver?
A shared source might carry fine spectral structure across paths. Local
echoes, changing gain, orientation or a special first click could instead
make nearby spectra similar only on one tag.

Both collections and the #803 within-channel result have been examined.
We know the timing links and contradictory credits from #202, overlapping
audio from #83, March placement from #2/#552 and the selection history
in #803. No new cross-view scores inspected. #811 tests path calibration
and broadband ratios, #766 and #603 look for order, #834 matches portions
of calls. This compares the exact same spectral signs from #803 across
and within devices on identical triplets, with no calibration or fitting.

## Frozen sample

* Primary [S04](../SOURCES.md#s04-may-recordings), 20 May 2018. Reuse the
  seven worksheet/FLAC pairs pinned in sensor-shape.sha256. Use the
  [#202](../theories/failed/sensor-shape.md) timing links. First sheet,
  binary role, count matches, increasing times rounded to 60 kHz samples.
  Across sw140a and sw140b require equal length at least four, each gap
  within 120 samples, unique both ways across all files. Within file
  pairs with at least four such links require start lag within 900 samples
  of the median of the other links. Keep conflicting credits. Each link
  is one observation. No verified source, listener or behavioral target.
* Within both views require all gaps at least 20 ms, at least 20 ms
  margin before the first and after the third and nonzero signal and
  background cuts. Within file pair order by third mark on A then A and
  B sheet lines. Keep spans from 16 ms before first to 4 ms after third
  greedy in that order, requiring start at or after last retained end
  in **both** views. Show unthinned too. The links use later times.
  This is a reconstruction with the first two waveforms, conditional on
  matched rows. It cannot justify a real-time forecast.
* Instrument comparison only. On the **same tag** compare stereo channels
  1 and 2 of [S07](../SOURCES.md#s07-wham-clips) for sw061b, 2 March 2015.
  Use the 47 placements in recipient/wham.csv, lead-runs/clips.sha256
  hashes, and [S19A](../SOURCES.md#s19a-retagged-deployment) marks.
  Join PCM once per listed group at 120 kHz, rounding offsets relative
  to its earliest start, checking every overlap and full coverage. Use
  binary roles, at least three declared clicks, first two intervals each
  at least 20 ms. Use TsTo and cumulative intervals as decimal seconds,
  nearest sample relative to group start. Apply the same first-three
  margins, window tests and disjoint selection per group. Exclude rows
  eligible in multiple groups. Do not pool with May or infer the same
  acoustic paths. These channels cannot replicate separate tags.

## Score and decision

Use [#803's rule](https://github.com/weals-theater/whales2human/blob/e2f3a0c9936ccbb42e8e430cd8ca8da1d2c5d689/experiments/spectral-rank-plan.md).
From each of the first three marks use 4 ms of samples. No taper. Zero pad
to 256 (512 at 120 kHz). Magnitudes in bins 9–68 inclusive, subtract
centered nine-bin average replicating edges, signs of 59 consecutive
differences. Compare the second versus first with the other view's third.
Score 1 for same, 0 for opposite, half for any zero. Average steps then
directions then links. Primary gain in percentage points, separately for
a15/b19 and a16/b21. Also score both within-view comparisons and report
each direction. Use all the same operations for background cuts starting
16 ms before the marks. Rotate the third targets forward by floor(n/2)
in kept order within file pair as a decoy. Also report rotation within
joint binary-role strata on those with at least two links.

Require at least four retained rows per May window or call underexposed.
Expect at least +1 point **cross-view** gain in each window, greater
than background gain, with second-click score beating rotated targets.
A miss retires this transfer rule. If within-tag gain also misses +1
on the same subset do not attribute failure to changing receivers alone.
Report March descriptively, without a rotation across groups. No fitted
or selected alternative. A passing primary still needs positive gains in
both directions, omitting each link in turn and under each guard below.
Sparse or mixed checks leave such a pass inconclusive. No bin-level tests
or population interval on one paired date.

Guards on the retained May sample, individually. Exclude full scale
(absolute PCM >= .999 full scale in any signal cut), require exactly
one focal credit, move all cuts 1 ms earlier then separately 1 ms later,
and restrict to links still uniquely recovered by recomputing the full
timing match after deleting mark three in both views (allow three remaining
marks, compare the combined 2–4 gap with the same tolerance). Show counts,
file and link omissions, strongest reversals and ties. An empty guard
is unsupported. No rescue by dropping links. Independent implementation
from the raw marks and samples. Run python3 -I experiments/third_across.py
DATA with DATA/S04, DATA/S07 and DATA/S19A/roles.csv.
