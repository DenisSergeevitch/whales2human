# What the lead flags already determine

[T02 question](../theories/current/lead-window-bounds.md) ·
[Initial plan](lead-denominator-plan.md) ·
[Geometry](lead-geometry-plan.md) ·
[May extension](lead-may-plan.md) ·
[Joint test](lead-sharp-plan.md)

## One comparison, two different overall signs

We ask how much the *placement* of nonwearer onsets can tell us once we
know all the binary windows in the comparison. The signs in the last
two columns cannot change under any common placement preserving those
windows. Each row uses the same clocks before and after the split.

| Recorded sample | Wearer starts | Late observed | Weighted reference | Difference | Near difference possible | Remaining difference possible |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| S19A | 959 | 78 | 100.208 | −22.208 | −57.586 to −51.188 | +28.980 to +35.378 |
| Without sw061b | 581 | 46 | 53.014 | −7.014 | −30.961 to −26.154 | +19.140 to +23.948 |
| S04 | 248 | 19 | 16.934 | +2.066 | −6.026 to −4.922 | +6.988 to +8.092 |
| Without sw140b | 138 | 9 | 8.793 | +.207 | −2.813 to −1.865 | +2.072 to +3.020 |
| May 20 | 143 | 16 | 11.771 | +4.229 | −4.049 to −3.331 | +7.560 to +8.278 |
| May 23 | 105 | 3 | 5.163 | −2.163 | −1.977 to −1.591 | −.571 to −.186 |

Ranges give attainable extremes, rounded to three decimals. The
intermediate values can be discrete. These are **logical constraints
on annotations**, with no new independent trials or confidence limits.
The May ratio in [#865](https://github.com/DenisSergeevitch/whales2human/blob/4ebc9df53667de8d695dde0498119f02507a8c5d/theories/current/lead-placebo.md)
is 1.12 with interval .65–1.54. A population reversal is uncertain.

## What we reused

[@weals-theater in #740](https://github.com/DenisSergeevitch/whales2human/blob/95fe4d650e62f297dd422cc50dd18c43f7352ad3/theories/current/onset-direction.md)
already gave the neighboring-start example, measured overlap on a wider
band and changed the comparison times. @YevgeniyMovsesov in
[#865](https://github.com/DenisSergeevitch/whales2human/pull/865)
reported the late shortage on S19A, a duration check and the May
nontransfer. We preserve those results. We add the extrema over *all*
onset sequences with those binary windows, including windows with no
recorded onset. @weals-theater in [#890](https://github.com/DenisSergeevitch/whales2human/blob/aa2c3c21ff969a0e006584c3809cb273b6cc9d53/theories/failed/obs403.md)
also partitions time at endpoints and checks shared placements.
There, an added mark can turn an unknown absence into a positive.
Here every late-window flag, including each zero, must stay fixed. We leave all comparison times in place.

We saw the S19A profile before the initial plan. We saw the split before
planning local bounds, and knew the May total before checking its split.
We saw both local bounds before planning the joint test. This focused
note concerns what is identifiable from the flags alone. The broader
geometry plan also proposed simulations. In exploratory checks, shifting a
cluster's onsets together while preserving its count near wearer starts
could reproduce the overall late shortage but missed the earlier excess
and overstated the shortage without sw061b. Those mechanism checks are
background outside this replay. No explanation of behavior passed on that basis.

## Inputs and exact replay

Use CPython 3.13 with assertions and the standard library. Put the
following unchanged files in a separate data directory `D`. The
readers check the file hashes. All are link only.

* [S19A](../SOURCES.md#s19a-retagged-deployment) uses Dominica Sperm Whale
  Project recordings retagged by Maor Assayag, Shane Gero, Orr Paradise
  and Roee Diamant. Save the table at revision `aab40e2` as
  `$D/S19A/retagged.csv`. The license file lists Apache 2.0 and the
  README says MIT. Separate data terms are unclear.
* [S01](../SOURCES.md#s01-dominica-dialogues) supplies dates via
  `$D/S01/DominicaCodas.csv` at revision `7228c8e`. Credit Pratyusha
  Sharma and colleagues, Project CETI and the Dominica Sperm Whale
  Project. No standalone data license identified.
* [S04](../SOURCES.md#s04-may-recordings) uses the May 2018 annotations
  of Guy Gubnitsky, Yaly Mevorach, Shane Gero, David F. Gruber and Roee
  Diamant. Put only the 27 launch worksheets from the
  [inventory](inputs.sha256) in `$D/S04`. No separate folder license
  identified. We reuse the numeric reader from
  [#879](https://github.com/DenisSergeevitch/whales2human/pull/879)
  and preserve the original stored seconds as exact fractions.

```sh
python3.13 -I -B experiments/mirror_split.py --test
python3.13 -I -B experiments/mirror_continuous.py --test
python3.13 -I -B experiments/mirror_sharp.py --test
python3.13 -I -B experiments/mirror_data.py "$D"
python3.13 -I -B experiments/mirror_may.py "$D"
python3.13 -I -B experiments/mirror_split.py "$D"
python3.13 -I -B experiments/mirror_continuous.py "$D"
python3.13 -I -B experiments/mirror_sharp.py "$D"
```

Expect three test messages, then 1, 1, 57, 86 and 86 JSON lines.
Use `key=all` and `guard=false` for the two primary results in the
last command. The first two data commands verify the roster. The
third shows the original components. The fourth gives local limits,
with both observed and weighted reference counts in `local`. The
last computes joint limits. No manual classification.

## Clocks and exclusions

B is a wearer start. A pools nonwearer onsets. Neither identifies a
recipient. Within each tag (worksheet in May), group starts through
30 s after the greatest last click reached. Use the #865 wearer-end
waits. Check same-date cross-tag duplicates at equal size and gap
prefix length, all retained gaps within 2 ms and either assigned to
a wearer. Keep all marked A, even disputed ones. Exclude incomplete
wearer origins, overlapping next starts and recent disputes. Respect
the 60 s cap, cluster reach and dispute or incomplete-tail limits.
An unflagged next wearer start at the limit counts. See
[the reader](mirror_data.py) for exact ties and prefix rules.

S19A has 3,933 rows across 23 views on 14 dates, 1,002 positive-length
waits, 959 events and 43 censored waits. The reader matches the six
reported band counts and references and both full seconds. In May we
use [@Takexito's #737](https://github.com/DenisSergeevitch/whales2human/pull/737)
roster. We screen 758 rows, using eight sheets with missing roles
only for the duplicate check. On 19 role sheets there are 241 A and
274 B. One dispute, one overlap and 14 zero-length waits leave 258
waits and 248 events. Keep the previously disputed role labels.
See [May reader](mirror_may.py). The 30-sheet analysis in
[#738](https://github.com/DenisSergeevitch/whales2human/pull/738)
has different eligibility.

For every start at elapsed time d after an eligible wearer ending,
take that start as one observed clock. Give equal weight summing to
one to all waits on that tag still at risk at d, including itself and
ties. Evaluate each at its own origin plus d on its own recording.
Clock t is positive if there is any A in **(t + .5, t + 1]**.
Combine weights at identical recording times. The signed weight is
observed multiplicity minus summed reference weight. Summing weights
of positive clocks gives the difference D. Keep each recording
separate throughout. There are 100,565 distinct clocks on S19A and
12,817 in May. Multiple views can contain the same animal or start.

## First check, one window at a time

A positive window counts as near when every A in it lies at most
.5 s from some B strictly after t. All other positives count as far.
A near mark is possible exactly when a B occurs in (t,t+1.5].
At the upper endpoint it can only be at t+1. A window is forced near
if those closed neighborhoods cover the entire half second. On a
positive clock with signed weight w, its near contribution lies
between min(w × forced, w × possible) and max of the same quantities.
The [interval sweep](mirror_continuous.py) keeps singleton endpoints.

S19A has just one positive observed window that could be near and
26.969 weighted positive references forced near. The summed local
bounds are −68.121 to −25.974. The original near count is 0 against
54.332. May has zero positive observed windows that could be near,
with 2.621 forced references. Its local interval is −7.905 to −2.621.
The recorded near difference is −5.024. Thus even the local upper
limit is negative by more than May's entire surplus.

## Requiring one common onset stream

[The joint calculation](mirror_sharp.py) allows any finite set of A
times per recording. Hold the roster, B times, weights and all late
yes/no flags fixed, including clocks with zero net weight. Other
bands can change. This is a question about information lost when
times become binary flags. Do not recluster, alter roles or generate
new censoring boundaries. New placements need not preserve counts,
individual identities, click gaps or even the original recording
bounds. Imposing additional restrictions can only narrow these ranges
if at least one placement remains feasible.

1. For a mark x in the late band, any B within .5 s of x is strictly
   after t. Near and far are therefore properties of x alone.
2. Remove all points in negative windows. At each remaining endpoint
   and in each open cell between consecutive window or neighborhood
   boundaries, one point suffices. Membership is constant within a
   cell. Integer units doubled once allow an exact representative
   between neighboring ticks.
3. Put a mark at every admissible near representative in positive
   windows. This cannot create a negative-window hit, and a window
   with a far mark remains far. Require every positive window still
   empty to receive a far mark.
4. Sort possible far points. Each positive window contains a consecutive
   range of indices. For two successive chosen points i and j, add
   the weights of windows covering j whose first index exceeds i.
   Each hit is thus charged exactly once. Disallow skipping a required
   window. When its final index is below j, the preceding point must
   be at least its first index. Earlier skipped windows were checked
   on earlier steps. Include empty sentinels at both ends.
5. The best accumulated value for each last point suffices because
   all future increments and restrictions depend only on that point.
   Maximize once for each sign. Subtract the far score from D. Rebuild
   both attaining sequences and recheck every positive and negative
   flag. The synthetic test also enumerates every possible tape on
   200 small grids including endpoints and open cells.

The joint interval narrows from width 42.15 to 6.40 on S19A and
from 5.28 to 1.10 in May. Both component signs are fixed on every
date. There are 13 negative near differences and one zero on S19A,
and two negative in May. The far difference on S19A is positive
on eight dates, negative on five and zero on one. On May 23 the
local far interval still allowed +.011. The joint upper limit is
−.186. The sign counts are descriptive, with no independence test.

## How much work do the negative windows do?

In an [additional check](lead-constraints.md) we removed the regions
forbidden by all negatives and then allowed each positive window to
choose independently among its remaining positions. That alone gave
near limits of −57.718 to −51.182 on S19A and −6.056 to −4.922 in
May. These already fix **every date's signs**. The common placement
requirement sharpens the extremes slightly and certifies attainability.
See `relaxed` in the joint output.

For a small illustration use two positive clocks at 0 and .25 s
with weights +.5 and −.5. Put B at 0 and 1.375. Both windows can
be near or far in isolation. But a far mark in the second must fall
in (.75,.875), which also makes the first far. The near upper bound
falls from +.5 to zero. A single mark at 1 attains zero. Marks at
.625 and 1 attain −.5. This is a geometric test fixture only.

## Additional cross-recorder check

After the 27-sheet analysis, [#865 added a sensitivity](https://github.com/DenisSergeevitch/whales2human/blob/d42c70bf89aceaa2a62b96b1e35d845727c9b6b7/theories/current/lead-placebo.md)
using [#516's](https://github.com/DenisSergeevitch/whales2human/pull/516)
duplicate screen. The aggregate ratio was known before our
[additional plan](lead-views.md). Use the three extra S04 worksheets
for sw140b clips 19, 21 and 26 in `$EXTRA/S04` solely for the
duplicate check. The [additional manifest](sensor-shape.sha256)
pins their versions. They contribute no new starts.

```sh
python3.13 -I -B experiments/mirror_sharp.py "$D" "$EXTRA"
```

Expect 14 lines. The 41 flagged rows leave 244 waits with
234 starts and 19 late positives against 17.238. The near range
is −5.930 to −4.849, the far range +6.611 to +7.692. Near remains
negative on both dates. Far remains positive on May 20 and negative
on May 23. With the reach guard the near range is −5.932 to −4.795
on 225 starts. Omitting sw140b **after** the expanded screen
changes the unguarded total difference from +.207 to −.097 because
the other view loses waits. We keep the 27-sheet test primary.

## What can break the interpretation?

* Across S19A dates, giving each date equal weight, the original
  near and far differences per event average −.0542 and +.0160.
  Single-date deletions give −.0584 to −.0457 and +.0115 to +.0215.
  Complete wearer durations over 1 s have 57 positives against
  53.728 on 509 starts. The parent grouping including two unknown
  lengths gives 57 against 54.014 on 511.
* The half-second radius matters. At .2 s the original S19A near
  and far components are −22.454 and +.246. At .35 s they are
  −40.287 and +18.079. Counting any near mark first gives −54.523
  and +32.315 at .5 s. Using only the nearest next B preserves the
  primary split. Removing flagged B gives −54.282 and +32.074.
  Windows also positive in the preceding half second contribute
  +.934. A shortage elsewhere does not rule out refractory timing.
* Requiring cluster reach through t+1.5 and rebuilding the risk
  comparisons leaves 915 and 238 starts. The joint near intervals
  become −56.670 to −50.183 and −5.896 to −4.864. This guard checks
  annotation span only. It changes the risk sets, with separate
  optimal sequences for that question. Requiring the stricter S19A censor limit
  through t+1 leaves 934 starts, with 78 positives against 98.951.
  Instead retaining all clocks and allowing unresolved negatives to
  take either value gives an outer range of −31.676 to +.333 for D.
* As [#890](https://github.com/DenisSergeevitch/whales2human/pull/890)
  cautions, later annotations cannot certify continuous coverage.
  We preserve the source labels, including possible release periods.
  Missed marks, role errors, echoes, recorder motion and propagation
  delays can change the flags themselves. No measured sound path or
  hearing time is available here.

This diagnostic cannot establish either avoidance or shared timing.
To discriminate mechanisms, test the [prospective question](../theories/current/lead-window-bounds.md)
on new recordings with coverage and source assignment checked first.
