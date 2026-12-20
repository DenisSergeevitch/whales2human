# Does the next pitch cycle run late after another whale's coda?

@ildarshidullin-png · 20 December 2026 · exploratory

[Listener question](../theories/current/dive-intention.md). A brief
interruption could change timing without changing stroke count
([#106](https://github.com/DenisSergeevitch/whales2human/pull/106))
or spectral power ([#96](https://github.com/DenisSergeevitch/whales2human/pull/96)).
Predict that an established oscillation of B's pitch will run **0.3 s
late** after the first recorded click of an incoming coda. Three samples
give a measurable fraction of a cycle. This is a proposed forecast,
not an estimate of reaction time. The strongest rival is a cycle
already slowing as both animals change their activity.

I read earlier PRs including #31, #37, #59, #71, #76, #85, #96, #106
and #128, the papers and file inventories. I checked CSV schema,
tag and date counts, missing intervals and MAT field shapes. I have
not examined pitch trajectories or scores for this test. My
[#119](https://github.com/DenisSergeevitch/whales2human/pull/119)
used Norwegian feeding buzzes. This test uses Caribbean social codas.

## Recordings and timing

Use the [Assayag et al. table](../SOURCES.md#s19a-retagged-deployment)
at aab40e2 (SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`)
and [Jacobs et al. v2](../SOURCES.md#s06-depth-and-posture) pitch and
pressure on the same tag. Use the fixed one-per-date views and release
rules of [T-37](entry-motion-plan.md), 106a, 114b, 119b, 061b, 078a,
085a, 090b. Keep all six spent launch dates out. Hold 103a (12 April
2016) aside for one transfer after freezing code. It was used by other
studies. One extra date cannot establish generality. No cross-date fits.

- Anchor t at TsTo of a non-focal mark on B's tag. Use published Focal
  assignments, established retrospectively. Reject a first mark within
  2 ms of another row's already arrived mark, or within 1 s after
  any earlier start on that tag. Sort by t then CSV row. Predict at
  the first arrival without using later clicks or waiting for the end.
  The tag records reception, with unknown path and possible echoes.
  This cannot prove hearing, identify A or demonstrate a motor response.
- At 10 Hz let k be the last sample strictly before t (sample 0 at
  tag-on). Require finite pitch and depth from k−169 through k+44
  before the T-37 cutoff. Use degrees. Fit the last 120 pitch samples
  ending at k to a line plus sine and cosine at each 0.20, 0.21, …,
  0.40 Hz. Choose least squared error, lower frequency on ties.
  Require ≥50% reduction from line-only residual sum of squares and
  fitted sinusoidal amplitude ≥1°. Keep the first qualifying t then
  require ≥50 samples from the previous kept k. Report exclusions.
- Extrapolate just the sinusoid at k+5…k+44 and compare to evaluating
  it three samples earlier. Score each by Pearson correlation after
  removing a least-squares line separately from trajectory and template.
  Flat target scores zero. Higher means closer timing and shape. This
  target is pitch variation over four seconds, not a fluke stroke label.

## Rival forecasts and decision

For each retained event match one reference k on a five-second grid
(multiples of 50 from tag-on), 20–120 s away on that tag, with no
annotated start within 5 s either side. Match without replacement in
time order. Same coverage and rhythm gates. Require depth within 30 m,
frequency within .05 Hz and amplitude ratio within [0.5, 2]. Minimize
the sum of absolute differences in depth / 30 m, frequency / .05 Hz,
log2 amplitude, vertical speed over 5 s in m/s, fit fraction and phase
at k (shortest angle / π using cosine convention), then time distance,
then earlier k. Select before comparing outcomes. Later references are
retrospective controls. No mark does not establish silence.

- Primary gain = delayed minus ordinary correlation on all kept events,
  average first by date then equally across dates. Count wins, misses,
  abstentions, dates, distinct recordings, and give every row. Report
  each date deletion and the fraction of all date sign flips reaching
  the observed gain including ties, descriptive only. Report unmatched
  events and paired difference in gains (actual minus reference).
- Does the same delay help **before** the signal? Refit at k−50 and
  score the corresponding four seconds wholly before t, no second
  rhythm gate. Check the reverse (0.3 s advance). Show all lags
  −0.5 to +0.5 s by sample with the same model. Only +0.3 s is primary.
  As a sensitivity exclude interleaving by other rows in the first
  0.5 s and any focal start within 5 s either side. As a source check
  require ≥3 valid within-click pulse intervals (0 < IPI < 10 ms)
  in A and ≥10 focal calls with such medians on the tag. Require A's
  median to differ by >0.10 ms from the median of those focal medians.
  These are retrospective subsets only. Also omit 119b for role disputes.
- Check sensitivity to a known delay by scoring the same template
  against measured samples k+2…k+41 (target shifted by 0.3 s). Compare
  delayed vs ordinary on that target. No animal signal is simulated.
- Require ≥40 events across ≥4 development dates and ≥5 on transfer
  to assess both stages. A nonpositive primary gain on a supported
  stage defeats the delay there. A candidate needs ≥.03 gain on each
  stage, positive gain deleting any date, development flip tail ≤.05,
  ≥20 matched development pairs with positive excess, larger gain than
  before and than advancing, positive source and isolation gains and
  a successful delay check. Otherwise inconclusive. Keep every failure.
  Independently verify the score. Next seek synchronized raw tag audio
  and continuous independent movement tracks on new dates.

Run from the root with NumPy and SciPy, original CSV as calls.csv
and sensor files in an external directory D.

```sh
python3 -I experiments/pitch_delay.py "$D" --details
python3 -I experiments/pitch_delay.py "$D" --transfer --details
```

## T-132 · After development, before transfer

[First plan](https://github.com/ildarshidullin-png/whales2human/commit/dbc04d912f3bd5d187d6310376f612d31f711ab2)
· [PR #132](https://github.com/DenisSergeevitch/whales2human/pull/132).
At 5b061e2 the delay improved 90/213 forecasts. Mean correlation
.350118 → .349820, gain −.000297. All seven on 119b improved, but
the delay also helped before those arrivals on average. All seven
fitted the slowest allowed frequency. The 52 matched pairs gave
−.055190 at calls vs +.042434 at reference times. No transfer outcomes
seen. Keep the primary rule unchanged.

- A second implementation agreed on every primary forecast but flagged
  rows 3659, 996 and 2557. The IPI differences are exactly .10 ms.
  Floating point admitted them in error (125 cases, +.020010).
  Use decimal medians for the original strict test. The independent
  result was 122 cases, +.017316. Also report it without 119b.
- Could the delay compensate for fitting too fast? On **unchanged**
  accepted rows split by original frequency (lower edge, interior,
  upper edge). Extend only the lower limit to .15 Hz on the same .01 Hz
  grid. Refit histories on the same 120 samples without reselecting.
  Compare the two forecasts on all original cases and on 119b. Apply
  these diagnostics on transfer as well. This cannot rescue the rule.
- Check source assignment on 106a, 119b, 078a, 090b using the other
  tag(s) recorded that day in S19A. Following
  [#76](https://github.com/DenisSergeevitch/whales2human/pull/76),
  link only complete equal-length series of ≥3 clicks with every gap
  differing by <2 ms. Use the median onset offset in the densest
  two-second window (earliest on ties, ≥5 pairs). Within ±1 s of it
  require a unique match in both directions. Count B once if any
  matching tag marks A focal, repeat with the IPI guard, and shift
  the offset by +30 s for decoys. This uses later marks only to audit
  source attribution. No new sensor files. A second tag can still
  reflect the same assignment error. Keep all dates and misses visible.

## Last development check

With the lower limit at .15 Hz the ordinary forecast outscored the
delayed one on all seven development dates. 65/213 fits moved below
.20 Hz. On 119b the gain reversed from +.297249 to −.031960. The
two-tag check gave 18 cases on two days with opposite signs. Before
revealing 103a show the extended fit in those same linked cases and
repeat the known delay check under the extended fit. Report this
alongside the original fixed test regardless of the transfer result.

## After transfer at f10dec0

The 23 transfer events gave +.012681 (14 wins) and no references.
The earlier window gave +.100234. The IPI subset gave +.131257 on
13 events. The extended delay lost on all eight dates and even the
shifted measured target gave negative extended gain in both stages.
No reserved data remain. Keep those failures.

Two final diagnostics. Delete each REC in turn to assess dependence
of the transfer gain and its IPI subset on one recording. And test
the measurement itself with clean sinusoids. Use .18 Hz (the most
frequent extended fit on 119b) and .30 Hz (center of the planned range),
amplitude 3°, 360 evenly spaced phases, same history and score. Compare
unchanged timing and an exact three-sample delay in the scored segment.
Apply the original rhythm gate and compare both frequency grids on
the same accepted synthetic cases. Can a fully continuous trace with
no acoustic event reproduce an apparent advantage? This tests a
possible artifact only. Do not equate synthetic gains with animal behavior.
