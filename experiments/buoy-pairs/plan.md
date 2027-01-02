# How many emissions would one moving source need?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

Exploratory test on [S09](../../SOURCES.md#s09-whalesonic), WhaleSonic,
Rychen et al., ETH Zürich (2026), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/),
[doi:10.3929/ethz-b-000722140](https://doi.org/10.3929/ethz-b-000722140).
Use @meowfield’s [T-1469](../../theories/current/s09-3of4-pace.md)
tables. @eugeneasib’s [T-2905](../../theories/current/surface-delay-budget.md)
found three pairs compatible with local surface delays on all four
buoys. @SeiOkami’s [T-3114](../../theories/failed/common-surface-source.md)
left all three open. We know those examples, counts and gaps, the
table layout and plans. No new scores. All dates spent.

Suppose the two marks on each buoy are genuine. **Allow each buoy to
have picked a different pair of emissions, in either order, with any
number missed.** Can a single moving source emitting just twice explain
the entire set by direct or surface paths? This relaxes the common
direct arrival comparison of [#2590](https://github.com/DenisSergeevitch/whales2human/pull/2590)
and asks a different question from [#3788](https://github.com/DenisSergeevitch/whales2human/pull/3788),
which matches longer lists after changing the selected receivers.
Also test the last three single-emission examples by triangulating
depth limits from pairs of horizontal ranges, following the
[two-station geometry](https://github.com/DenisSergeevitch/whales2human/pull/3971).
No calibration of absolute clock offsets. This is a test of supplied
marks after all arrivals. No recipient, behaviour, prediction horizon,
fresh encounters or progress claim.

## Selection

Take the following [T-3114 inputs](../recheck-common-surface-source/plan.md)
in experiments with prefix s09-3of4-pace-, SHA-256 over LF bytes.

| Suffix | SHA-256 |
| --- | --- |
| clicks.tsv | 3e87f2f5e5309a4ba319fc3d878bd9c79dab26c3e2634011b8ef4179eba60119 |
| buoys.tsv | e2c1b58334afd401fc720371ef51886ce9b990c8e4654dc770160618f015d457 |
| zero-clicks.tsv | 3a1b2df43c5f2f114fba742eca14a5a0e1799d1d61278271ad363f2974c4567b |
| zero-buoys.tsv | e3bd0020a869ead181b955e63267806770b7065d613dc63f7ef9c7f1af516711 |

Separate ordinary and zero-window tables. Group by wave, UTC date,
file, seg_start and ref. Keep is_3of4 = 0 with all four tau values.
At buoy i take local arrival in microseconds as decimal t_rel_s
times 1,000,000 plus tau_i_ms times 1,000 rounded to nearest integer,
ties to even. Sort by reference time then line. Keep every pair of
rows in the same group with reference gap in (0, 40,000] µs. Use its
geometry row nearest the first reference mark by t0_rel (first in
table if tied). Omit pairs with missing geometry. Track IDs are
descriptive. Expect 15,301 rows, 1,786 incomplete, 13 pairs without
geometry and 336 covered.

Dates in 2023 are 7, 11, 24 and 29 December and in 2024 are 2, 4,
8 and 11 January. Exclude 1 January calibration and skipped segments
as upstream. Dates, marks and track pairs can share encounters. No
model training. No re-picking. T-1469 used 2 kHz envelopes, a 25 ms
reference picker floor and tracking across receivers. Wrong peaks,
repeated paths and erroneous associations can supply a pair.

## Necessary durations for one source

Take c = 1469.1 m/s as in T-1469, source speed ≤v = 10 m/s, fixed
receivers, flat surface, straight paths and at most e = 1 ms error
per mark. No rate drift. Nominal depth h is the absolute z coordinate.
Allow individual buoy position error within radius r = 0 m initially.
For each emission at a given station allow one direct and one reflected
arrival, either or both missing. Distinct marks mean distinct arrivals.
No seabed or other paths. Use absolute observed local gap g in seconds.

If two represented emissions were t seconds apart, their direct paths
differ by at most vt metres. Each reflection adds between 0 and
2(h+r) metres. Their **difference** in extra distance is therefore
bounded in magnitude by 2(h+r). Allow either ordering at the receiver.
A necessary interval for t, also valid at t = 0 for two paths of the
same pulse, is

```text
L = max(0, [c(g−2e) − 2(h+r)] / (c+v))
U =        [c(g+2e) + 2(h+r)] / (c−v)
```

Here e is converted to seconds. Drop constraints with L = 0 since a
single time can serve them in this relaxation. For the others find
the **fewest points on a line** with at least one pairwise distance
in each interval. Try K = 1 through 5, stopping at the first pass.
Assign each interval independently to a pair among K ordered times.
Enforce nondecreasing times and all lower and upper differences by
negative-cycle detection, using exact arithmetic. Equal times can be
merged. Five suffice in the relaxation by laying out four distances
from one origin. Check independently via common intersection for two
times, sums of two gaps for three and signed cycles for four. Compare
also to the minimum number of distinct positive durations by greedy
selection of the earliest closing interval endpoint still needed.

## Extra check if one emission remains

First verify both original signed orders against local budgets. Our
new test permits a separate order per receiver. At each buoy let
l = max(0,c(g−2e)), u = c(g+2e), H = h+r, J = max(0,h−r).
One emission at depth z gives a direct-to-surface excess δ and
horizontal range R with

```text
R² = ((2h_true/δ)² − 1)(z² − δ²/4).
```

Hence R ≤ az where a = sqrt((2H/l)²−1) or infinity at l = 0,
and R ≥ b(z−u/2) where b = sqrt(max(0,(2J/u)²−1)).
At u = 0 with J > 0, a positive z is impossible. With J = 0
take b = 0. Start with z ≥ max(l)/2. For each horizontal baseline
D impose both

```text
max(0,D−2r) ≤ (a_i+a_j) z
(b_j−a_i) z ≤ D+2r + b_j u_j/2
```

and exchange i and j. Use the upper bound only when its coefficient
is positive. Reject one emission if lower depth exceeds upper.
Round a up, b down and baseline outwards to 1e−9 or finer metres
or slope units. Equality survives. A gap passing this condition
need not fit any physical source. This check can raise 1 to 2
only. Compare with T-3114’s weaker difference of mean paths.

## Decision and challenges

Use the 108 pairs from T-2905 with g_ref ≤ 2(h_ref+r)/c + 2e in
the primary setting. Require reproduction of the 108 reference and
three joint local passes before interpreting. Primary prediction:
**more than half** require at least three emissions from one source,
pooled and after dropping each date in turn. A miss in any comparison
fails this prediction. Separately expect the depth test to reject all
three local passes. Preserve every exception. Report dates, support,
track reuse and individual examples, including the highest resulting
lower bound, earlier table then lower line numbers on ties. Count
also on all 336. Repeat on the fixed 108 at e = 3 ms, r = 1 and 5 m
and v = 20 m/s separately and all three larger allowances together.
Show the effect of omitting one freely chosen buoy in each case,
including the reference, and of retaining only disjoint rows. For
the latter, scan ordinary then zero-window, earlier line then later
line lexicographically, accepting if neither row was used. No
individual-pair significance claim.

At each of 277 supplied geometries use the point under the reference
at depth 500 m and compute true local delays by analytic distances.
Use the subset at the 25–40 ms reference floor as in T-3114. Each
must allow one emission. Replace the other three gaps by zero and
report the remaining ambiguity. Also simulate two emissions 25 ms
apart at the same depth with 0.25 m horizontal displacement due
east. Check each of the six possible pairs of the four arrivals
locally on every buoy. Also test all four buoys together taking
direct followed by reflected on A and C, reflected followed by
direct on B and D, one arrival per emission. For a two-source
control place the second
emission under the farthest horizontal buoy at 500 m, choosing its
time to follow the first **in reception** at the reference by 25 ms.
Use only direct arrivals there and elsewhere. Round simulated gaps
to nearest microsecond, ties to even. Any impossible count for a
true one-source control invalidates the implementation.

A high bound leaves missed emissions, other paths and multiple
sources in play. A low one gives no attribution. The next test needs
independently resolved arrivals and continuous calibrated detection.
Replay offline with Python 3.11+ from the root using
`python3 -I experiments/buoy-pairs/score.py`.
