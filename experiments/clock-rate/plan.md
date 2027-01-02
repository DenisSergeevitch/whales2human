# Does the rate that fits the clicks also fit the ship signals?

T-1514 · @ivanbaluta · 29 December 2026. Exploratory. Frozen before
comparing elapsed marker times on the two recorders.

## Separate sounds, same encounter

On sw19_241a (A) and sw19_241b (B) off Norway, 29-30 August 2019,
[#4612](https://github.com/ivanbaluta/whales2human/blob/3f315b55ecf98c2e0f54110f7f2a4d2c3e358194/theories/failed/lag-bounds.md)
found that adding **-5.406 parts per million (ppm)** of elapsed B
time to its clock passed all 42 click constraints. Both signs were
possible. If this particular rate transfers to the recorders, it
should reduce discrepancies between elapsed times for the same ship
signals compared with zero, even after removing file origins.

[T-2648](../click-imprint/pings.md) obtained opposite signs from all
SON annotations and the earliest tenth. [#4391](https://github.com/DenisSergeevitch/whales2human/pull/4391)
found that forecasting those annotations across sessions was unstable.
Here we test a specific rate chosen without ship markers, using a
different field and no cross-file timing assumptions. We knew the
prior results. All sessions form one spent encounter. This is an
offline transfer check after both transmissions. No whale names,
listener, action, independent deployment or instrument log.

## Input and checks

Use only RLdata from Burslem, Miller and Isojunno,
[S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals),
3S-2019-OPS field, sonar, tracking and acoustic teams.
[OSF g698z](https://doi.org/10.17605/osf.io/g698z), Pipeline/experiment_clean.RData
v1, CC BY 4.0. SHA-256
`22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9`.
Keep outside git. We checked the hash, schema, example A fields
and coverage by WAV before planning. No click list, SON annotation,
pressure, heading or minute baseline enters the calculation. The
[known faults](../../tools/known-faults.md) in those views do not
decide eligibility. Both tags were exposed by design.

- Reuse the [schedule](../click-imprint/pings.py) rule. Select
  wavfile prefixes sw19_241a and sw19_241b, sort on GMTtime and
  require 363 unique identical (GMTtime, signal) keys per tag.
  Sessions HPC, HPD, HP6 each have 121 slots, numbered from one.
  Use only slots with both pingmarker values finite and finite
  nonnegative ranges (km times 1000). No timing or quality selection.
  Report single-tag and joint support, including missing slots.
- Treat pingmarker as a candidate time in seconds within wavfile.
  The field name does not establish direct arrival or an independent
  hardware clock. Group by session and the **ordered pair of WAV
  names**. Never difference across a boundary. Check each tag's
  marker increment from its first common slot per group against
  elapsed schedule seconds. Require strict increase and at most 7 s
  absolute discrepancy throughout (scale of T-2648's match window).
  An input mismatch stops the replay. A failed timing check makes
  the rate comparison inconclusive. Keep the discrepancies visible.

## Frozen comparison

1. For each common slot i let A_i, B_i be the two markers and
   D_i the A minus B range in metres. Set Y_i = A_i - B_i - D_i/c
   for sound speed c = 1500 m/s. A constant origin difference
   cancels when taking a second slot j. For every i before j in
   one group separated by at least 600 scheduled seconds use
   x = B_j - B_i and y = Y_j - Y_i. This gives the candidate at
   least about 3 ms to accumulate while retaining shorter files.
   The predicted change is r x / 1000000. A negative r shortens B.
   No initial 4230 s adjustment is needed. Evaluate r = -5.406,
   zero and the sign reversal +5.406. Do not estimate a replacement.
2. Score each session by median absolute error in milliseconds on
   all qualifying contrasts, averaging the two central errors for
   even counts. Report the mean of three session scores, wins,
   losses and ties against zero, and the first win and loss in
   schedule order. Show the median implied ppm (1000000 y / x)
   per session as a diagnostic. Overlapping contrasts do not supply
   independent replicates. Use binary64 and unrounded comparisons.
3. Require at least 10 contrasts and 6 distinct contributing slots
   per session. The candidate must strictly beat **both** alternatives
   in each session and keep a strict lead in the three-session mean
   after each omission. Divide each session into 11 consecutive
   11-slot blocks per #4391, preserving holes. Drop one block at a
   time, losing every contrast touching it. Require coverage in each
   omission too. A coverage miss is inconclusive. A score miss
   rejects transfer by this rule. A pass supports the chosen marker
   comparison only.
4. Check resolution even under ideal fitting. For all common slots
   within each file pair report the smallest symmetric per-slot
   error that permits a constant intercept, half the span of
   Y_i - r B_i / 1000000. Take the maximum across groups within
   a session. Also report abs(r) times the largest within-group
   span of B divided by 4000000, in seconds, for r = -5.406.
   At this much error per slot a record halfway between zero and
   the candidate could fit **either**, allowing each its own
   group intercept. This is a design limit, not an error estimate.
5. Recompute session scores separately for c = 1450, 1550, no
   range correction, minimum 1200 s instead of 600, and markers
   plus their respective tstart (candidate shift in seconds,
   require finite tstart on both tags, repeat timing checks).
   Keep the primary coverage thresholds for each full variant.
   No changes to the verdict. Errors in modelled ranges, propagation,
   signal types, or the placement of marks could dominate a few ms.
   A hardware test needs independently timed arrivals or clock logs.

Independently rebuild the common slots and check the comparison and
omissions. Python 3.12, NumPy 2.2.6. From the root with the
[pinned archive](../click-imprint/intervals.md#replay) in D run

```sh
python -I experiments/clock-rate/test_method.py &&
python -I experiments/clock-rate/rate.py "$D/experiment_clean.RData"
```
