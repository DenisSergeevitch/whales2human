# Can two arrivals recover the depth change of a known source?

29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

**Prediction before extracting sound.** Two arrivals at a four-sensor
buoy will identify the 2 m and 4 m settings of an underwater speaker
at three or more of four Lake Zurich stops. In both noise windows the
depth error must be at most 0.75 m at **each** setting and the estimated
increase at least 1 m. No more than one stop may pass with the channels
of the second arrival cyclically shifted. A missing answer fails that
stop. Failure of either count defeats the prediction.

The [WhaleSonic fourth-sensor test](https://github.com/DenisSergeevitch/whales2human/pull/2292)
missed most measurable gaps on a second playback. In
[#4934](https://github.com/DenisSergeevitch/whales2human/pull/4934)
different maxima could match a predicted delay. Here a real change
of source depth should change the **spread across receivers** of the
squared path differences. No common recordings. This tests one way
to challenge the shortest-path assumption behind
[#4890](https://github.com/DenisSergeevitch/whales2human/pull/4890)
and [#4935](https://github.com/DenisSergeevitch/whales2human/pull/4935).
There is no animal, listener, behavioral horizon or new encounter.

## Four stops, one morning

[Jörg Rychen, Patrick Paitz, Pascal Edme, Krystyna Smolinski, Joeri
Brackenhoff and Andreas Fichtner, Zenodo 7886409](https://doi.org/10.5281/zenodo.7886409),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
I have seen the [paper](https://arxiv.org/abs/2306.04276), including
the published demonstration at another stop, compilation and example
code, the map, boat track, file headers and archive indexes. The two
settings and order are known. Withhold settings, GPS, buoy depth and
stop order from the peak picker and depth formula. No fitting.

Freeze the following **zero-based filenames** from 27 January 2022,
both `2022-01-27--2m` and `2022-01-27--4m`. The map numbers start at 1.
Score the assigned buoy even if another turns out closer.

|File number|Buoy|Approximate horizontal range at 2 and 4 m|
|---|---|---|
|09|B|17, 12 m|
|12|A|39, 41 m|
|15|C|24, 24 m|
|20|B|62, 60 m|

These are the four smallest worst ranges across the two settings
to a single map star. I used relative star positions A (366,56),
B (364,−109), C (172,−109) m and averaged the 1 Hz track in
`Situation.h5` from the filename second inclusive to 25 s later
exclusive. This favors separable arrivals. In `Python.zip`,
`Explore/ShowSituation.ipynb` uses B's mean Y for C on this map.
Check all actual ranges from each HDF5 file. Keep the other two buoys
per stop as harder comparisons, never replacements.

The eight DEFLATE members total 1,724,639,928 compressed bytes.
Use ZIP64 directories and HTTP ranges for those members only,
checking member CRC, size and recording digests. The source comes
after the strain and buoy data. Keep originals outside the tree.
Publish attributed derived measurements for a small local replay.
Pair by filename and confirm metadata including times, rates, channel
order and array size. Flag discrepancies before scoring. Do not fill
missing records. Treat all stops as one date with consecutive depths
in fixed order. Count stops, never windows or buoys as replicates.

## Choose the two arrivals without a depth model

Use 50,000 Hz, c = 1425.45 m/s from `Situation.h5` and subtract the
1.388 ms converter delay from `Explore/Transmission.ipynb` after
finding peaks. Primary source intervals are [2.25,2.45) and
[3.47,3.67) s from sample zero. Reserve [1.03,1.23) s for the
direction test. They sample three different drive levels and disjoint
relative portions of the white noise. Check and report correlations
between their reference segments. These are repeat measurements.

1. Apply a zero-phase fourth-order Butterworth 10–20 kHz bandpass
   (SciPy SOS forward and backward, default padding) to each full
   track in double precision. Use `Source` against each of Top, A, B,
   C separately. At integer lags 0 through 20,000 inclusive take the
   dot product of the source interval with the equally long shifted
   pressure interval, divided by both Euclidean norms. Zero energy
   or nonfinite inputs give no answer.
2. Use the magnitude of the analytic signal of that correlation
   (FFT Hilbert transform over all 20,001 values). Take interior
   maxima strictly above the left neighbor and at least as high
   as the right. Require amplitude ≥0.08 and ≥20% of the global
   maximum. In decreasing amplitude, earlier on ties, retain at
   most three maxima at least nine samples apart. The band and
   nine-sample spacing follow the authors' transmission example.
   Our normalization, envelope and cutoff differ. Interpolate each
   maximum by the vertex of a parabola through it and its neighbors.
3. In each channel take the first two retained arrivals in time.
   Missing either in any channel gives no answer. No search for
   a better pairing across sensors. Let D_i and S_i be their
   corrected delays times c, in metres. Require positive D_i.
   Give results before and after the following physical check.
   For each vector L = D or S let b_i = L_i² − mean(L²). Require
   mean(L²) > 3a²/8 and

       0.8 ≤ ||b|| / (a sqrt(2 (mean(L²) − 3a²/8))) ≤ 1.2 .

   A regular tetrahedron of side a has vertex radius squared
   3a²/8 and centered vertex matrix X with XᵀX = a² I/2.
   For any point p, b = −2Xp so the ideal ratio is one. This
   checks both fronts independently of their predicted separation.
   Use each file's `Array Size (m)` as a. The paper's recording
   system section explicitly calls 0.7 m the side length. Figure
   19 shows 0.7 m on A. This is a nominal frame dimension, with
   no guarantee of equal distances between acoustic centers.

## Depth and rival explanations

In straight paths above a flat reflecting plane,
Q_i = (S_i² − D_i²)/4 = z h_i for speaker and receiver depths
z and h_i. Since the four centered depths have squared norm a²/2,
predict z = sqrt(2) ||Q − mean(Q)|| / a. Apply the primary count
above, also shifting S one channel left with wraparound **after**
selection. The shift keeps both individual front checks and mean Q
unchanged. Show the two other nonzero circular shifts too.

Report the same stop scores with the following separate replacements.
No alternative rescues the prediction.

* Remove the mirror path. Use the early front alone and choose 2 or
  4 m by the closer predicted slant range from measured horizontal GPS
  distance and `Array Depth (m)`, compared with sqrt(mean(D²) − 3a²/8).
  Require only the early front check and at least one retained peak
  per channel. Ties abstain. This uses outside information.
* Treat the late front as a delayed repeat from the same position.
  Replace S by D + mean(S−D) before the two checks. Also score
  mean(Q)/array depth, which ignores the intersensor variation.
* Take the earliest and the latest of the retained peaks, including
  ties with the main rule when only two exist. Report how often that
  changes the answer. Repeat the main measurement with the second
  pressure interval paired to the first reference and vice versa.
* Vary one input at a time. Use side lengths 0.8a and 1.2a, c of
  1420 and 1430 m/s, zero converter correction, front tolerances of
  ±10% and no front check. List the implied side scale for each front.
  Report each stop omission and all unassigned buoys separately.

## Does keeping the early arrival change direction?

On each physically accepted pair, the angle between the two centered
squared-distance vectors is the angle between the two directions in
the array frame. In the reserved window compute those directions
again with the drive. Also choose the strongest single retained peak
per sensor. Apply the single front check to that choice.

For a pressure-only comparison use the reserved interval at **each**
of 10–20 and 2.5–7.2 kHz (same filter order). Start both pressure
segments at 1.03 s plus the nearest integer sample to the mean early
**uncorrected** lag of the first primary window. This is a supplied
onset, so it tests a local direction estimate, not detection. For
each of six pairs i < j take the highest signed normalized dot product
over shifts of j by −26 to 26 samples, earlier lag on ties, 0.20 s
of i. Reject a boundary or value below 0.15. Use the same parabolic
refinement. Fit the six differences t_j − t_i to four delays summing
to zero by least squares. Require maximum absolute residual ≤1 sample
and sqrt(2) c ||t|| / (50000 a) in [0.8,1.2]. Compare t with the
two centered squared-distance vectors of the reserved window.

For this separate test require the stop to pass the primary depth
rule and the reserved depth to be within 0.75 m. Count a resolved
split when all three windows give angles ≥5° at that setting. Call a
direction late if it is within 5° of the reserved late direction
and at least 5° closer to it than to the early one. Reverse the test
for early. Otherwise leave it ambiguous. For each method separately,
require late choices on at least two different stops to claim a
recurrent effect of refusing the later direction. Count omissions
and early choices too. A common peak across sensors can be a later
arrival. Agreement alone does not establish a direct path.

Bottom images, another source, moving reflectors, clipped signals,
unequal sensor spacings, source filtering and a biased converter
delay can all defeat this test. The formula is symmetric under
exchanging the two fronts. Only time ordering identifies the earlier
one. This experiment cannot certify which path a whale click took.
