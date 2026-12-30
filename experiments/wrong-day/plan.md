# Can recordings from different days corroborate a missing beat?

29 December 2026 · @Serouce with OpenAI Codex · exploratory instrument audit

[Blake #4624](https://github.com/DenisSergeevitch/whales2human/pull/4624)
found pulses in 1,172/1,439 apparent gaps. [Norway #4664](https://github.com/DenisSergeevitch/whales2human/pull/4664)
found a one-beat mismatch despite close agreement. We reuse their
exact excerpts. **If matching the four other times already selects a
likely local beat, even a witness recorded on a different day should
point to pulses more often than its two 120 ms controls.** Every
cross-date link is wrong as evidence of a common emission. The local
pulse itself could be quite real. No claim of verified silence.

This is a check on using a detected pulse to repair a
[listener's clock](../../theories/current/listener-summary.md).
We wait for two subsequent marks and have the full slice for detector
noise estimation. No forecast of behavior, assigned caller or recipient,
independent voices, new encounters or translation stage. A genuine
pulse, a return, a second train, noise and a bad timing link remain
distinct possibilities. A miss does not identify a pause.

## Data known before scoring

All dates spent. No training, reservation, manual inspection to choose
windows, or biological replication. Checked the [exchange](https://github.com/DenisSergeevitch/whales2human/issues/1062),
[overlap register](../../tools/encounter-register.md) and open studies.
Prior work includes the two parents' counts, gap tables, shifted-link
counts and examples. [#3326](../../theories/current/ble-missing-middle.md)
tested simultaneous mixtures, [#4559](https://github.com/DenisSergeevitch/whales2human/pull/4559)
hid peaks and [#4683](https://github.com/DenisSergeevitch/whales2human/pull/4683)
checked bearing sensitivity. [#4506](../../theories/current/planted-gaps.md)
explains why a hidden mark need not act like a miss. Neither the parents'
±5 s link counts nor their ±120 ms waveform scores measure hits **after
selecting four flanks on unrelated dates**. That is the new comparison.

Use the entire [split table](views.csv). The two sites stay separate.
Use one UTC date for both sides of a real pair. Treat multiple views,
earlier analyses, simultaneous or repeated windows and identical
target events as dependent. Device is always the local recorder,
never an individual. Locations, raw samples and private joins stay
outside the contribution.

* Primary [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive).
  University of New Hampshire and JASCO Applied Sciences (2020), ADEON
  team, [NOAA NCEI](https://doi.org/10.25921/0ysj-0c90), accessed
  29 December 2026. The 128 Blake Escarpment pairs and their numbering
  are fixed by [these rows](https://github.com/Serouce/whales2human/blob/595c455abd7e090590280ac80424a20b46466756/experiments/across-the-gap/counts.csv).
  Oct 28, 30, 31, Nov 1–6 2019, respectively 8, 16, 13, 13, 37, 1,
  12, 17, 11 pairs. On 384 take seconds [0,180), on 705 [325,516).
  Treat the start on 384 as 51 s earlier than its stamp. For each view
  the origin in the table is its sample on that pair's 384 grid.
  Four 705 file names refer to the preceding day. Use the extracted
  interval date. Keep the 20 pairs overlapping #3326 tagged. Check
  42-byte FLAC headers and SHA-256 of interleaved little-endian int32
  samples, scale by 2^−31 as float32. Thanks to @lemonleks for the
  inventory, @abarsegov for lander and @wargoblin for #3326.
* Descriptive transfer [S09](../../SOURCES.md#s09-whalesonic).
  Jörg Rychen et al., [WhaleSonic](https://doi.org/10.3929/ethz-b-000722140),
  ETH Zürich 2026, CC BY 4.0. Use A, B, C in all eleven
  [main](https://github.com/Serouce/whales2human/blob/3050db16298255f133a99ce334b471f1ad053875/experiments/third-buoy/slices.csv)
  and then eight [supplementary](https://github.com/Serouce/whales2human/blob/3050db16298255f133a99ce334b471f1ad053875/experiments/third-buoy/supplement/slices.csv)
  slices of #4664 in given order. These reuse @rskvazh's #2110 and
  @meowfield's #1469. Keep the 19 four-minute windows on 13 UTC dates
  together for this new diagnostic only. No D, no seafloor recorder.
  100 kHz calibrated Pa in Top, A, B, C order. Reorder to A, B, C,
  Top. Resample each complete channel in float64 with SciPy resample_poly
  4/25, Kaiser 5, zero padding, divide by 512 and cast to float32.
  Hash raw and converted contiguous little-endian float32 matrices,
  channels first, no header. Origin zero. Use both N windows of a
  repeated date as one date. No selection by parent scores.
* [Fault register](../../tools/known-faults.md). No published ranges,
  speed, headings, source counts or joined track IDs. The disputed
  Blake separation, installation tilt, missing compass and local
  track identities cannot set a clock or link here. Only within-array
  relative directions. Neither Blake cut reaches the reported hum
  around minute 52. Existing activity and fit screens can miss slow
  or faint trains. No species inference. Keep the parent S09 equipment
  exclusions and stop at any digest disagreement.

## Matching and measurement

Use the same detector on the unchanged slices for real and unrelated
pairs. Integer sample times at 16 kHz, nearest ties to even. Inclusive
limits unless otherwise noted. All time widths below are samples.

1. [Current](../past-noise/detector.py) with [lander](../adeon/lander.py).
   Fourth-order 2–7.6 kHz Butterworth. Mean summed power [t−4,t+4),
   noise median every eighth sample of each slice second, nonpositive
   disables detection. Pick >15 times noise, ≥ previous and > next.
   Peaks closer than 128 compete with the last kept, stronger wins,
   earlier on ties. Require t>59 and t≤length−72. Six delay fits on
   [t−24,t+72), Hann, FFT 256, ±9 then ±1 in 1/16 steps and quadratic
   refinement. Residual <0.5, raw vector norm strictly 0.4–1.6, minimum
   correlation >0.35. Float32 detector rows. For Blake use #4490's
   transform in calibration from corner and centimetre arms in
   [recorders.csv](../whale-minutes/recorders.csv). Subtract the
   corner from the other nonzero vertices in order then vertex 0,
   divide by x, y, up arms in metres. In Norway scale raw vector by
   0.589×1468/(0.385×1500). Transformed norm within <0.12 of 1,
   minimum correlation >0.4, SNR >11.8 dB, centroid <4.6 kHz.
   Compare unit vectors. Use raw vectors for steering.
2. On each witness W mark A at [8,172) s (Norway [8,232)) take the
   nearest preceding P then next three M, B, N in the 6° cone about A,
   ≥2400 from the last chosen mark. Four intervals 5600–19200 and
   within 20% of their median. Match each target T anchor a in the
   same time range within ±32000 of A. Require exactly one mark in
   the 6° cone of a within ±96 of each of P, B, N shifted by a−A.
   Call those p, b, n. No extra cone mark in [p+2400,a−2400] or
   [b+2400,n−2400]. Keep only links where M and (a,b) each occur
   once among all candidates for that ordered pair of files and
   devices. No selection on the middle at T.
3. Compare original simultaneous pairs and **all different-date
   pairings** of W and T from distinct devices within site. Retain
   each excerpt's original relative grid. No lag optimization. Either
   Blake direction, six ordered Norway directions. 256 vs 27,604 file
   directions in Blake, 114 vs 1,980 in Norway. Never pair repeated
   dates as negatives. Drop repeated (T file, device, a, b) within
   each arm separately, first W file in roster order then alphabetical
   W device. Report all views too. In Norway this recovers the parent
   rule for simultaneous pairs. One apparent event may still have
   more than one target bracket. Enumerate such overlap.
4. Count T marks in that cone in [a+2400,b−2400]. Zero is a gap,
   one a visible control, more an abstention. Predict the time
   q = a + (b−a)(M−A)/(B−A), halfway h = (a+b)/2, local linear tempo
   h + ((a−p)−(n−b))/6, mirror 2h−q and q±1920. Round only at the
   end. Count visible marks within ±64 of each prediction.
5. On gaps use the fixed four-channel probe from #4624. Align each
   filtered channel j at t − 16000 VERT[j]·v/1500 with linear
   interpolation, mean raw delay fit v at a and b. In ±64 about
   each suggestion pick the earliest maximum of the eight-sample
   mean (x1+x2+x3)²/3. Require ≥4 times the positive median of the
   unsteered eight-sample mean (x1²+x2²+x3²)/3 every eighth sample
   in the prediction's second. In [peak−12,peak+20) require signed
   normalized dots ≥0.35 for each side pair and ≥0.50 for channel
   four against the side sum. Fail a zero norm. Veto any absolute
   scaled raw value ≥0.999 in [peak−32,peak+32). Also reverse v at q.
   The fourth channel never selects the peak but enters the detector.
   Probes can overlap. No silent padding of gaps.

## Two decisions in Blake

**False corroboration.** Among distinct cross-date target gaps, how
often does q find a pulse? Each would falsely corroborate the proposed
same emission if accepted. The numerator is a waveform hit, never
a biological absence. A material problem means at least one in ten
and an excess of ≥5 percentage points over the better of q±120 ms.
Choose the better control on each subset. Require strictly positive
excess at each target and after every leave-one-date-out check. Require
≥100 distinct gaps, ≥15 per target and ≥5 dates on each role. Anything
less is inconclusive. With coverage and a missed criterion the
prediction fails. Also show local tempo, halfway, mirror, reversed
direction, hits per 1,000 W sequence opportunities before collapsing,
and wins, ties and losses against each shifted search. Do not use
the artificial prevalence of wrong pairs as a real error rate.

**Can the outer marks screen the wrong links?** Under a steadily
changing path difference the delay should vary smoothly across a few
seconds. Before consulting either middle, linearly map P,N to p,n.
Require both A,B predicted within 16 samples (1 ms) of a,b. This
leaves three quarters of the ±4 ms budget for other errors. Compare
with a constant offset from A to a, requiring the same tolerance at
P,B,N. No fitted speed. Flag fixed links only. No new winners.
Take as positive controls the simultaneous visible cases where q
already predicted the ordinary target mark within ±64. Preserve
≥80% of those and ≥70% of original simultaneous q gap hits, while
rejecting ≥80% of cross-date q gap hits. Require the retained
fraction of visible positives minus that of wrong hits to exceed
50 points on each device and on every date deletion. Require ≥30
wrong hits, ≥5 on each target, ≥100 visible positives per target,
≥5 dates with wrong hits in each role. Otherwise inconclusive.
Evaluate the constant rule identically. If it also passes, claim
no need for a slope on this evidence. No claim about rejected true
clicks in unlabeled gaps.

Keep both results even if negative. Report Norway separately without
a new verdict. For both sites show counts per target date, delete
each date from **both** roles at once without replacing cases, and
report descriptive 95% linear percentile ranges (20,000 draws of all
dates with replacement in chronological order, NumPy default_rng
4624 reset for each site). Weight each simultaneous observation by
its date multiplicity and each different-date observation by the
product for its two dates. Count and omit empty draws. Clustering
within a date cannot account for the same whale returning on other
days. This is a fixed-panel stress test.

## Same-bracket challenge and checks

A bad match might select especially regular local intervals. On the
**same simultaneous gaps**, drop the ±2 s search limit just for a
second diagnostic. Align each candidate witness from any other date
on the same W device at a. Require the exact same p,a,b,n under
the flank and uniqueness-within-cone tests. Use no one-to-one filter
here. Choose the train minimizing the sum of the three absolute
errors at p,b,n under that shift, ties by W file order then A. Also
try the median unrounded projected sample across qualifying trains
then round. Neither selection sees T audio or M beyond membership in
a train. Compare the true-time suggestion with these two and the
three local alternatives, plus the subset where the nearest and
simultaneous searches are disjoint (>128 apart). Keep cases without
donors explicit. This stress test can distinguish shared timing
information from flanks alone. It cannot certify a speaker.

Recount all key cases independently from verified samples with a
different link enumeration and timing arithmetic. Test simple
constructed cases including one where a false link really does pass.
Check both simultaneous panels against the published gaps and timing
counts before interpreting the controls. Report anomalies, rejections,
specific counterexamples and limitations. Run the offline recount
with `python -I experiments/wrong-day/score.py`. Full reconstruction
commands will accompany the output. Stop after these checks.
