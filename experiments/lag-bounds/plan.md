# Can one clock adjustment make the arrival differences physically consistent?

T-1514, @ivanbaluta, 29 December 2026. Exploratory, before the new
comparison. One spent 3S encounter off Norway across midnight on
29-30 August 2019, sw19_241a (A) and sw19_241b (B).

## What would distinguish the explanations?

On these same tags the [review of #4406](https://github.com/DenisSergeevitch/whales2human/pull/4406#pullrequestreview-6534156687)
found that a -240 ms shift on a grid removed four large conflicts
with **earlier** depths on 20 later links. [#4609](https://github.com/DenisSergeevitch/whales2human/pull/4609)
also found six shortfalls before allowing 30 m. A minute of movement
could make an earlier depth gap misleading. If that explains the
conflicts, the depths at the two arrivals should clear them without
retiming. Otherwise, can a single small clock change cover all 42
starts **and** let separation change slowly enough between them?

[#4401](../../theories/failed/two-whale-clock.md) tested a constant
range and reported arrival depth counts. [T-1349](../../theories/failed/range-and-step.md)
screened clock settings on train summaries. [Path checks](../click-imprint/paths.md)
examined particular trains. Here we seek the minimum clock change
for a moving pair across every linked start, without fixing which
wearer emitted. A third whale, indirect arrival, bad link or wrong
physical allowance could also break the model. This is a hindsight
consistency test once both trains are complete. It predicts no
behavior or hearing and assigns no recipient.

## Fixed observations

Reuse the [#4406 split](../depth-delay/plan.md) to reproduce the
comparison, then pool the two periods. No independent holdout.

- [Pinned files](../pressure-time.sha256) outside git. Tiago A. Marques
  and the original field and annotation teams, S429C clall.txt at
  f35af43. Sort each tag stably on exact decimal sss. Require 168025
  and 91942 marks. Use the depth in metres on each **first mark**.
  No interpolation of click depths. No 243a duplicate. Both tags
  have sonar exposure and 241b has uneven buzz coverage. No inference
  from missing clicks. Removing exposed tags leaves no comparison.
- Add 4230 s to B for boundaries. From the later first mark add
  10860 s to get q. Set u = q + 18000 s. Use [q + 60 s, u) and
  [u + 60 s, earlier last mark minus 60 s). Number hours from 1 at
  q using adjusted B starts. Group A in disjoint 13s starting at
  full record zero, B in every sliding 13. All marks must be inside
  one period with all 12 gaps in [0.3, 2] s. Within period compare
  all groups without a lag screen. Require every corresponding gap
  within 5 ms inclusive, a unique partner in both directions, then
  discard both links of each overlap in B indices. Recount reversing
  the A gaps. Require the known 22 and 20 links, zero reversed and
  complete depths, else flag a replay discrepancy and stop.
- For the historical comparison use Wensveen et al. and 3S, S160W
  Supplementary_data.Rdata at 0a36e4c7, mtab ind, datetime and
  depth_first. Expect 1406 and 1254 finite minute readings out of
  phase by 25 s. Use Kvadsheim, Lam and the cruise team, S164F
  Table 3.8 via [T-505](../../theories/current/pressure-time.md).
  Round UTC seconds since 29 August midnight to tenths and subtract
  30765.4 s (08:32:44 + 1.4 s on A, same addition to 09:43:14 on B).
  For raw B start x take the last reading on each tag strictly
  before x + 4230 - 10 s, at most 60 s old. Require cutoff before
  both arrivals. At the earlier reading interpolate the other depth
  linearly between its two adjacent past readings 60 s apart.
  Compare these absolute gaps with arrival gaps. They may share
  processing. The earlier values are not physical constraints.

## Necessary conditions and decision

Write a for raw A start, y = a - x - 4230 seconds, z for absolute
arrival depth difference. Let R_i = c abs(y_i - e_i) at c = 1500 m/s.
Assume a direct path from one wearer per link, either sign, and
a combined allowance h = 30 m per link as in #4401 for local path,
picking and depth errors. Assume each tag can move at up to v = 3 m/s
in **three dimensions**. This extends [#4417's](../range-at-click/plan.md)
horizontal scenario. Take A seconds as reference and allow B seconds
to stretch by up to 50 ppm throughout, even in the constant test.

1. Report the signed shortfall z - c abs(y) with zero correction,
   counts above 0 and h by period for both depth sources, changed
   cases and the worst shortfall (first in B order on ties).
2. For any two starts let V_ij = v (abs(a_i - a_j) +
   1.00005 abs(x_i - x_j)). By the triangle inequality their true
   tag separations differ by at most V_ij. Require R_i >= F_i - h,
   where F_i = max_j(z_j - V_ij), including i. Also require
   abs(R_i - R_j) <= V_ij + 2h for **every** pair. Compare with
   depth alone (F_i = z_i, no pair test). Passing these scalar
   checks cannot establish a 3D track or clock.
3. Bound the peak absolute correction M at the observed starts for
   **any** clock obeying the stretch assumption. With R0 at e = 0,
   take the largest of zero, (F_i - h - R0_i)/c and
   (abs(R0_i - R0_j) - V_ij - 2h)/(2c). A correction bounded by M
   changes each range by at most c M. Report a binding example.
4. Find the closest feasible **constant** e in [-1, 1] s and
   separately the closest **rate only** e_i = r x_i for r in
   [-50, 50] ppm relative to B start. No refitting links. Solve
   both continuously. For e_i = k t_i (t = 1 or x), exclude open
   intervals where abs(y_i - k t_i) < (F_i - h)/c. For a pair,
   at least one of the sum and difference of its two signed
   residuals must have magnitude <= (V_ij + 2h)/c. Intersect these
   unions of closed bands across pairs. Keep equality. Compare
   absolute k, preferring negative on ties. Use exact rational
   arithmetic for the physical tests. If a feasible peak meets
   the lower bound it proves sharpness. Otherwise report a bracket,
   not an optimum over mixed clocks.
5. Test whether a peak of **110 ms** suffices across all starts.
   This is the discrepancy scale in T-505, not a measured limit.
   A larger lower bound defeats that budget even for varying
   corrections. A feasible witness inside it passes. Otherwise
   unresolved. Distinguish failure at this scale from impossibility
   at all offsets. Do not infer the actual error from a fitted value.

Repeat the joint bounds dropping each occupied hour in turn and
separately with c = 1450 or 1550 m/s, h = 0 or 60 m, v = 2 or 5 m/s
and a fresh 2 ms match (expect 21 and 20, zero reversed). Keep
everything else fixed. These are sensitivity checks on one encounter.
Independently reconstruct the matches and verify the primary bounds
and witnesses. The next discriminant is an external clock or source
measurement on these arrivals.

Python 3.12 with NumPy 2.2.6, pandas 2.3.3, xarray 2025.6.1 and rdata
1.1.0. Use the [two inputs](../README.md#t-505-norwegian-pressure-time).
From the repository root run

```sh
python -I experiments/lag-bounds/test_method.py &&
python -I experiments/lag-bounds/bounds.py "$D"
```
