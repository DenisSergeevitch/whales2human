# Does a pair of clicks share a recording path when the delay changes?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

Exploratory method and a field challenge. [T-603](../../theories/failed/click-permutation.md)
found little stable order in May clips even with cross-convolution.
[T-3118](../../theories/current/shared-echo-path.md) ranks 200/200
fixed-path replays but 50/200 with delay and polarity changes.
[#3710](https://github.com/DenisSergeevitch/whales2human/pull/3710)
recovered the ranking by fitting the filter before alignment, with
limits on absolute decisions. We share its 2 March 2015 recordings.
Can a **filter-free** identity keep this ranking, distinguish equal
power spectra with different phase, and recover the order of actual
candidate reflections against wrong clicks on the same instrument?

Our field comparison uses the already selected 43 remeasurements
of [T-3326](../ble-missing-middle/echoes.md) on five different Blake
dates. The earlier failed inverted-pulse comparison, selection rules
and the local timing results in [#3971](https://github.com/DenisSergeevitch/whales2human/pull/3971)
are known. We inspected code, headers, support and pins. No waveform
scores for this test. These data are separate from the synthetic
donors, already used in the project, and have **no verified source
labels**. No S04 sound, reserved sample, listener, behaviour, forecast
or progress claim. Decide after observing every nominated window.

## Quantity derived before scoring

For clicks i and j on a receiver take proposed direct signals X and
returns Y, real vectors of length n. Transform each with a 2n-point
DFT padded on the right. Take only bins 1 through n−1. Set
`U = X_i Y_j`, `V = X_j Y_i` in the frequency domain, Z = U conj(V).
Use all positive integer separations d within this band, no wrap.

```text
M = sum |Z| / (norm(U) norm(V))
P = sum_d |sum_k Z[k+d] conj(Z[k])| / sum_d sum_k |Z[k+d] Z[k]|
Q = M P
```

Norm means Euclidean. M tests magnitudes. P checks whether differences
of phase agree across frequency at common separations. A common linear
filter on each side permits either recording to have its own arbitrary
frequency response. If every input reaches each side with unchanged
filter, arbitrary scalar and linear phase shift, full support and no
noise, expect Q = 1. Prove or withdraw, give a false match and report
the effect of finite windows. Q is primary. Compare M, P, and direct
absolute correlation of X with its assigned Y maximized over all linear
lags with zero padding and full-vector L2 normalization. Larger wins.
A zero denominator, nonfinite value or missing window loses the whole
paired comparison for all methods. Report ties at 1e−10, counted
as half in paired ranking and misses for exact order.

## Controlled inputs and a timing-free attack

Use [S07](../../SOURCES.md#s07-wham-clips), DSWP recordings via
Paradise et al., WhAM, CC BY 4.0, 1204–1422 at revision
`a2e5d6dd02fc60343e1288c33314e14e8b7aa5be`. Verify against
[the manifest](../stereo-caller-label.sha256). Treat all clips and
S19A views as a single spent deployment. Keep T-3118's exact
[overlap, patch, pairing and mixture rules](../recheck-shared-echo-path/plan.md)
and use its [generator](../recheck-shared-echo-path/score.py) unchanged
(LF SHA-256 `cd1850b58523a4d413cece739d539cf700b1b620b9cb02b85077dba4c2e3ff8f`).
Stop if the published inventory differs. In particular:

- Link any exact 6,000-frame stereo boundary block with ≥16 distinct
  first-channel integers to the other clips containing it. Take connected
  components. Exclude 1390 from donation only. For each 120 kHz clip
  rank centres by summed two-channel energy in [−12,12) frames,
  earliest first. Require positive and ≥10 times median across centres
  with a full [−480,480) patch, no rail in the patch and ≥5,400 frames
  from earlier picks. Take four in time order after selection. Demean
  channels, symmetric Hann, scale each patch to joint unit norm. Use
  lowest qualifying clip per component. Expect 219 clips, 150 components,
  100 donor components and 200 pairs (sorted IDs, offsets +1 and +7
  modulo 100). No source or role information in the classifier.
- Use both 960-frame channels separately. Direct arrivals at 100, 200,
  300, 400 ms are donor A. Late windows are 32 ms later. In both
  alternatives the first two are filtered A. In the last two compare
  filtered A to filtered B through the **same** channel. In tap order
  0,6,12,18,24 frames use .4 times (.55,0,−.8,.2,0) and
  (−.45,.75,0,−.25,.1), exchange for odd sum of clip IDs. Fixed panel
  unchanged. Drift panel delays the last two by 12 then 24 more frames
  on channel one, 6 then 12 on channel two, and flips the fourth
  candidate on channel one. Zero outside each window. Use T-3118's
  PCG64(812912) independent direct and delayed standard-normal arrays
  per click, fixed then drift for each sorted pair. Joint norms −25
  and −15 dB relative to clean A. Rescale filtered B to filtered A
  norm before adding identical delayed noise, then rescale both noisy
  candidates to that norm. Available through synthetic frame 52,319.
- Compare each of the first two pairs with each of the last two.
  Average four Q values and then channels equally. Same for M and P.
  Correlation averages the last two local matches and channels. Also
  replay the shared and relaxed scores from T-3118 as a fixture check.
  Separately keep the delayed A windows but (i) swap late windows three
  and four or (ii) reverse samples inside both of them. Compare with
  the original assignment. The latter preserves every spectral
  magnitude, testing whether phase can actually help. No re-filtering.
- Predict ≥95% paired Q credit against the different input and ≥90%
  against the two distortions separately, in each panel and positive
  advantage over M on reversal after every donor-component omission.
  Require 200 scored pairs per panel. Missing support is inconclusive,
  missing any effect threshold fails this controlled prediction.
  Report omissions on either side. Also test absolute decisions.
  For each pair take the 80th percentile in descending order (ceil(.8n)
  from the top, starting at one) of fixed-path true scores from all
  pairs sharing **neither** component. Count scores ≥ that threshold
  in both panels and all alternatives. No threshold optimization.

## Independent material, uncertain labels

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
UNH, JASCO, ADEON and NOAA NCEI. Use the original 16 kHz four-channel
FLACs at [T-3326's hashes](../ble-missing-middle/replay-echoes.md#blake-escarpment)
for both recorders in each retained file pair. Keep T-3326's
[worksheet](../ble-missing-middle/echo-pairs.csv), LF digest
`7373256a63499984e9774d436613df6ee0323a57250ebd5994dc5f3d80d1a34d`.
Require both E (candidate echo) and D (two tracks) complete in every
`raw_` field. No timing or geometry reclassification. Out of 67 expect
43 complete matches across 13 file pairs, 26 FLACs, in 2019 on
28 October and 1, 2, 5, 11 November. Treat dates as dependent within
site. Keep every view of an encounter together. Known direction,
tilt, old range and speed faults can affect parent selection. No use
of those fields here. No date marked other, 384 on 11 November
unclassified. Both classes can include incorrect assignments.

Take the third channel, as in T-3326. For each zero-based peak p take
128 first differences `x[i]−x[i−1]` for i in [p−64,p+64), multiply
by a symmetric 128-point Hann. This reduces slowly changing background
and window edge effects. Require six complete, disjoint windows on
each station within each row. Position 0,1,2 are the three X peaks
(a on 384, c on 705) and their three Y candidates (b and d). Average
the three unordered pairs of positions, then stations equally.
Correlation averages the three X/Y local matches then stations.
Ignore lag sizes, bearings, levels and order as predictors.

**Primary field question.** For all six permutations of Y, common
to both stations, does the supplied order score uniquely highest?
Count E and D separately. Use exact successes per date divided by
matched comparisons there, then average the five rates. Predict ≥50%
in E (uniform reference 1/6 only by symmetry), at least 20 percentage
points above D and above D omitting each single date. Require ≥30
matches across ≥4 dates, otherwise inconclusive. Failure rejects this
level of transfer. Include per-station results, ordinary correlation,
M, P and the fraction with higher E than D score on the supplied
order. Also reverse every Y waveform in place as a phase control and
repeat the order test. Peaks used to define the windows, shared sound
and source rhythms can favour the supplied order. This is not a blind
detector or test of animal number.

Use a second calculation for phase and order, ideal full convolution
tests and a counterexample with different sources. Replay with
`python3 -I experiments/phase-products/score.py S07 FLAC`.
Store no audio. A decisive follow-up needs separately attributed
reflections, measured transfer changes and new encounters.
