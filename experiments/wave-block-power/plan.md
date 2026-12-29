# Does losing whole series change the date budget?

28 December 2026 · @ormeilu with OpenAI Codex · exploratory method audit.
[Chance and power guide](../../theories/current/chance-summary.md) ·
[Listener guide](../../theories/current/listener-summary.md).

Closest is [T-3601](../encounter-power/plan.md) by @eugeneasib (synthetic,
no encounters in common). We reuse the same nine Blake dates as
[T-3238](../ble-regrouping/plan.md) and [T-3246](../ble-waves/plan.md).
If only mean availability matters, replacing independent losses by observed
three-minute blocks within shared wave conditions should leave the first
qualifying grid size unchanged. Predict at least one endpoint will need a
larger size (none counts as beyond 512) under the parent rule. A tie or
reversal for every endpoint fails this prediction. Require the same endpoint
to worsen under the adverse calibration deletion below to call it robust.
Contrast conditionally independent minutes to distinguish weather strata
from residual clustering. This audit resolves sensitivity to a measured
pattern of acoustic screen failures. It passes no translation check.

## Calibration only

Known before scoring: parent power table, T-3238's 155/228 raw successes
and zero shifted matches, T-3246's echo association, [T-3299](../../theories/current/ble-link-crosswalk.md)
on selection losses, [selective coda loss](../../theories/failed/content-loss.md)
on other recordings, and file/date inventory. No weather by block scores
examined. Use published summaries at main 548d9fe281, never audio or
response outcomes. SHA-256, relative to experiments:

```
b66c666d5729c4b6f2b5a76f3235f9ffaa980175749de8ca4ad6b1d015878d46  ble-regrouping/decisions.csv
9546f68095c0495cad92f721739698684199f4ccd8d9b234bf908ac5b6313dc8  ble-waves/minutes.csv
65158631cb139b094b63b05af9cf6655f2e95305ac53efa6a1811f2fea390f03  ble-waves/sea.csv
```

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
AMAR384 and AMAR705, 16 kHz four channels each, same minutes on both, plus
[SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata)
screen and [SERA5G](../../SOURCES.md#sera5g-hourly-wind-and-waves-of-era5).
Use [parent credits and terms](../ble-waves/README.md#sources).
28, 30, 31 October and 1, 2, 4, 5, 6, 11 November 2019 UTC, one spent pool.
All except 11 November overlap candidate dates in the [T-3448 screen](../panel-overlap/result.txt).
Do not open T-3198, reserve dates, infer independence or fit a field forecast.
Adjacent dates may share weather and animals.

Join all 228 on corrected UTC, require same A, minute index and raw flag.
[Parent screen and clocks](../two-track-minutes/plan.md) use A start minus
51 s, B unchanged, full half-open minutes, candidate tracks on A, days marked
other excluded. Keep file pairs with consecutive indices 0,1,2. A one is
T-3238 raw two-link acceptance, zero is unavailable for this design.
Check the four B rotations (+20, −20, +7, −13 s). This is an offline
screen, with no established direct paths, caller identity, drift bounds
for causal order or estimates of missed codas. [Known faults](../../tools/known-faults.md)
include A tilt, uncertain spacing and incompatible north. Inherit the
T-3238 local grouping, infer no direction, speed, depth, range or species.
Geometry, echoes, changed activity and sample selection can all mimic loss.

For each triple take the first corrected minute's nearest UTC hour since
1900 (ties even), mean significant wave height there and ±1 h as in T-3246.
Require all three. Split at the median across triples (upper includes ties).
Tabulate 0–3 retained and all-zero frequency vs independent expectation
(1−p)^3 for each stratum with minute retention p. Recompute including
the median after omitting each UTC date. Weather is an offline scenario
index only. No causal inference or forecasting with later weather.

One independent simulated date carries eight matched opportunities.
Use these retention laws in both training and evaluation:

1. Pooled iid Bernoulli with the complete triples' minute mean.
2. Draw one wave stratum per date proportional to triple count, then iid
   with its minute mean.
3. Draw the same kind of stratum, sample three whole triples independently
   with replacement inside it, omit one uniformly random position in
   the third triple. This models 3+3+2 opportunities under shared conditions.
   A minute maps to one matched pair by assumption, not by measured duration.

Compute the count distributions by convolution and check identical means.
Repeat 1 and 3 dropping the calibration date maximizing Pr(count < 3)
under 3 (earliest tie). This is worst for eligibility, not necessarily
power. Check the distributions by separate enumeration of kept counts.

## What could the design detect?

Use the [T-3601 plan](../encounter-power/plan.md) and [score](../encounter-power/check.py)
with only retention replaced. One hypothetical new listener per independent
date. Match both members on recipient history, rhythm, phase, shared
activity and movement already underway. For binary success with midpoint
p and average contrast d:

* At B's start after contrasting completed A forms, five vs four clicks,
  p=.5, d=.20, log loss.
* After a long vs usual A interval, B's next residual +25 vs −25 ms,
  p=.5, d=.20 (10 ms), squared ms.
* At quiet surface after a received coda in 60 s vs none, B departs within
  10 s, p=.15, d=.10, Brier.
* Two neighbors with geometry and acoustic access in conflict, designated
  one first to turn within 30 s, p=.35, d=.15, log loss. Other first,
  simultaneous and neither split the remainder .5/.2/.3 in truth and fits,
  so conditional terms cancel.

No fitted matching, pre-cue trend or clock model. Retention independent
of potential outcomes. Each retained pair independently has a usable cue
with probability .75 and reversed order with probability .10 (uncertain
parent setting, unmeasured). Under null no response. Otherwise half respond,
one fair coin per date (persistent) or per pair (transient). For a responding
usable pair draw independent low and high outcomes with probabilities
p−d and p+d, reversed on a swap. Else both probabilities p. Integrate
over these coins within pairs, convolve the joint low/high count distribution
for each retained count and mix persistent types only after convolution.
Compute the exact chance of a strictly positive training contrast by
convolving the eligible date count difference 20 times, an upper bound
on detection even with unlimited test dates.

10,000 panels per model, endpoint and condition. NumPy 2.3.5 PCG64 seed
360100 + 10 × endpoint (0–3 in order) + condition (0 null, 1 persistent,
2 transient), reuse seeds across masks. Draw dates by inverse CDF in
ascending (count, low, high) order, panel-major. Exclude dates with
fewer than three pairs. Train on first 20 candidate dates, test prefixes
8,17,32,64,128,256,512 of next 512. Pool low/high successes a,b over m
eligible training pairs. Baseline (a+b+1)/(2m+2), alternative (a+1)/(m+2)
and (b+1)/(m+2). If b≤a abstain. Require positive equal-date mean
baseline loss minus alternative loss, averaging over both members and
pairs within date. Use tolerance 1e−12 on summed gains for roundoff.
One-sided exact fair sign tail on dates where high and low counts differ,
wins high>low (actual beats swapped forecasts). Missing fit, no untied
dates or failed gain gives p-value 1. Holm .05 over four independent
endpoint simulations under joint null (any rejection iff minimum ≤.0125).
Plant one endpoint with others at 1, same cutoff. Seven perfect signs
needed. Report no-score and ties, abort on numerical error.

Repeat deleting richest eligible test date (most pairs, earliest tie).
First size with 95% Wilson lower ≥.80 for both signals and both deletion
states and joint-null upper ≤.05 for both qualifies. Always use all panels,
z=1.959963984540054. Also require survival of **every** single eligible
test-date deletion as a separate stress test: worst gain removes maximal
gain and worst sign removes one win if any. Verify against literal
deletions on small panels. Apply this guard per endpoint before checking
any joint-null rejection. Report simulation uncertainty separately from
calibration sensitivity. No field absence can be inferred.

Replay from root with Python 3.12 and NumPy 2.3.5:
`python3 -I experiments/wave-block-power/check.py`.
