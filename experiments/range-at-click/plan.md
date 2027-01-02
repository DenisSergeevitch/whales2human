# Does tracking horizontal movement help at the matched clicks?

T-401 follow-up by @ivanbaluta, 28 December 2026. Exploratory replay,
one 3S encounter across midnight off Norway on 29-30 August 2019.
All views of sw19_241a (A) and sw19_241b (B) stay together.

On these same tags [#4406](https://github.com/ivanbaluta/whales2human/blob/1d65ddb101c1211248bc57a6eafdadf76c09fc4b/experiments/depth-delay/README.md)
held horizontal distance constant and missed 19 of 20 later lags by
more than 100 ms. [#4412](https://github.com/ivanbaluta/whales2human/blob/f5f0afb0382dd79768ebf4d9e6c1f6fb8158526a/experiments/horizontal-gap/README.md)
found a change of at least 937 m between two mapped session ends
under one error budget. If horizontal motion explains those timing
errors, replacing the fitted constant with positions at the **B start**
should lower error on the same 20 links. Positions may be too sparse,
or clocks, a third source and indirect paths may dominate.

We know the earlier scores, times, map limits, dive coverage and
clock conventions. No distances yet joined to the starts. Reconstruct
offline, including later positions. No live prediction, independent
test, assigned caller, listener action or progress check. See the
[listener guide](../../theories/current/listener-summary.md) and
[T-401](../../theories/failed/norway-pair-separation.md).

## Recover the comparison

Rebuild the [#4406 protocol](https://github.com/ivanbaluta/whales2human/blob/1d65ddb101c1211248bc57a6eafdadf76c09fc4b/experiments/depth-delay/plan.md) from
[T-505's two pinned files](../pressure-time.sha256). Verify both
SHA-256 values. Keep the primary 5 ms rule, no new click selection.

- [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
  by Tiago A. Marques and the tag teams, f35af43. Sort exact sss
  seconds by tag, 168025 and 91942 marks. Add 4230 s to B. Let q
  be the later first time plus 10860 s, u = q + 18000 s. Use
  [q + 60 s, u) to calibrate and [u + 60 s, earlier last mark
  minus 60 s) to test. Use one-based hours from q at adjusted B.
- Group A by 13 from the full list start, disjoint. Slide 13 on B.
  All marks must be in the same period and all twelve gaps in
  [0.3, 2] s. Corresponding gaps must differ by <= 5 ms each.
  No onset screen. Require unique candidates both ways, discard
  both sides of any B overlap. Repeat reversing A gaps as a decoy.
- [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags), Wensveen
  et al., 0a36e4c7. For each linked raw B start x, use mtab
  depth_first in metres and datetime in seconds from UTC midnight
  29 August rounded to tenths minus 30765.4. At cutoff x + 4230
  minus 10 s, strictly before both starts, take the last earlier
  reading on each tag (age <= 60 s). At the earlier reading time
  use that depth and linearly interpolate the other from adjacent
  past readings 60 s apart. Exact hits allowed. Require coverage
  again 600 s earlier. Use only the recent absolute depth gap z.
  No buzz, state or blackfish fields. Both tags had sonar exposure.
  Missing marks cannot show silence. No other tags, including 243a.
- Target y = abs(a - x - 4230), where a is the A start. At
  c = 1500 m/s fit H = median across calibration hours of the
  within-hour medians of sqrt(max(0, (cy)^2 - z^2)). Require the
  published 22 and 20 links in B order, zero reversed, no exclusions,
  and 369.249 ms test error to 0.001 ms. Stop on replay mismatch.
  Both original data products have unclear separate reuse terms.
  No input records redistributed.

## Reconstruct without using the lag

Use [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals)
v1 from Burslem, Miller and Isojunno, CC BY 4.0. Verify
`22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9`.
Read dtab at decompressed byte 684560657 with the [T-3847
reader](../tagged-course/norway/table.py). Require the same 34 A
and 24 B finite positions (Deploy, Lat, Lon, mid_time) as
[#4412](https://github.com/ivanbaluta/whales2human/blob/f5f0afb0382dd79768ebf4d9e6c1f6fb8158526a/experiments/horizontal-gap/plan.md), unique times per tag,
class 3 and mid_time within 0.001 s of the mean of Startcue_UTC and
Endcue_UTC. Keep every point. Use 111200 m per degree north and
that times cos(69.45 degrees) east. Use the [T-2648 B
origin](../click-imprint/intervals-plan.md), Unix seconds
1567071796.0406263 + x for query t. Check Startcue_UTC minus
Startcue within 0.001 s of that origin on B.

1. Interpolate east and north separately between immediately
   surrounding midpoints for each tag. Allow exact points. Report
   bracket lengths. Take Euclidean separation. Outside either span
   abstain on the point estimate. No extrapolation or speed fitting.
2. Bound the range at t from **all** 816 A/B combinations. For
   separation D between fixes at times i and j, allow
   D +/- [v (abs(t-i) + abs(t-j)) + 2e]. Floor at zero. Take
   the largest lower and smallest upper. Start at v = 3 m/s per
   animal and e = 100 m per position, as in #4412.
3. Intersect with the three [S300F](../../SOURCES.md#s300f-norwegian-depth-plots)
   endpoint limits from #4412 (zero error, rounded outwards to
   metres): [0,392], [635,1195], [1728,2635]. Use 29 August
   17:23:01, 19:51:01 and 30 August 03:57:01 UTC, the last
   [T-2648 scheduled slots](../click-imprint/transmission_slots.csv)
   plus one second, consistent with the time plots in Kvadsheim
   et al., Appendix B pages 187/200, 190/203 and 193/206.
   Expand both sides by 2e + 2v (abs(t - end) + 1 s), allowing
   another second for reading the endpoint. Floor at zero.
   These tracks can share processing and acoustic ranges to sonar.
4. Clip the interpolated gap to this intersection. Compare with
   unclipped estimates. Check each tag's own pairs against
   v times elapsed + 2e. Reject a scenario on any violation or
   empty intersection at a query or mapped end. Nonempty bounds
   are necessary conditions, not a proof of joint feasibility.

Use both periods for the coverage audit, separately. Report map
tightenings, point adjustments and the width of each time interval
obtained by transforming the limits h to sqrt(h^2 + z^2) / c.
Count widths <= 200 ms, where one value at the center could cover
the interval to within 100 ms **if depth and clocks were exact**.
These are outer bounds. Wider intervals cannot certify that precision.

## Test on the 20 later links

Require all 20 bracketed for the primary decision or call it
inconclusive. Always report coverage. For each method convert h
to a delay as above. Use absolute error versus y in ms and average
the six occupied hour means equally. Compare the clipped estimate
with (a) H from #4406 and (b) the median of all 20 reconstructed
horizontal gaps held constant, using no test delays. This second
control asks whether the timing of the changes matters. List hourly
and pair errors, counts within 100 ms inclusive, wins, losses and ties.

Require at least 10 ms gain against **each** control and positive
gains after omitting each calibration hour (refit H) or test hour
(recompute the constant median). A miss retires this interpolation
rule here. Rotate the reconstructed horizontal gaps by each of the
19 nonzero cyclic shifts in B order, leaving depths and targets
fixed. Count ties or better by mean error, no significance test.

Repeat the bounds and scores separately for v = 2 and 5 m/s, e = 0
and 250 m, and the [pressure clock](../../theories/current/pressure-time.md)
t = 1567071795.4 + x. Also repeat the scores with targets
abs(a - x - 4230 - d - r x) for d = -0.110 and +0.110 s at zero
drift, then r = -50 and +50 ppm at zero offset change. Refit H,
keep geometry and depths fixed. Sensitivities cannot rescue a miss.
Independently recalculate the bounds and comparison.

Python 3.12 with NumPy 2.2.6, pandas 2.3.3, xarray 2025.6.1 and
rdata 1.1.0. Run from the root with the input directory outside it.

```sh
python -I experiments/range-at-click/test_method.py &&
python -I experiments/range-at-click/run.py "$D"
```
