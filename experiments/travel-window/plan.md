# Can two agreeing location fits leave a four-second travel test undecided?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex.

**Exploratory audit on published summaries, before the new geometric
calculations.** In [T-1030](../../theories/current/array-pace-coupling.md)
@meowfield highlighted substantial solver disagreements on compact
arrays. In [T-1469](../../theories/current/s09-3of4-pace.md)
the wide arrays and agreement of two nonlinear fits are important
precautions. Can the **same median arrival differences** still
admit answers on opposite sides of the physical time threshold
even where those solvers agree? And can a sufficient bound show
that some calls pass for *every* allowed fit?

I know the two earlier outcomes, including the 140 of 202 windows
on four dates, the two solvers' common initial position in the
[extraction script](https://github.com/weals-theater/whales2human/blob/fa661ff0ea73c72e434651af3ddd87fc4e9fa068/experiments/s09_3of4_pace.py)
and the unsuccessful pace test. We have already used click and
buoy tables for different individual-pulse questions in
[#4006](https://github.com/DenisSergeevitch/whales2human/pull/4006),
[#4103](https://github.com/DenisSergeevitch/whales2human/pull/4103)
and [#4242](https://github.com/DenisSergeevitch/whales2human/pull/4242).
[@SergeyRolich in #608](../../theories/current/arrival-rebound.md)
bounded timing over location cells for a different pair. Here
the object is the travel test on *track summaries* in an existing
prediction design. No claim of a new multilateration principle or
independent sample.

## Fixed question and prediction

Use the [original specification](../s09-3of4-pace-plan.md). The cue
is a change of pace on track A over two 10 s windows before time T.
The design asks whether track B's pace from T+4 to T+14 is better
predicted than from its own history. It measures time at the
reference receiver P. For representative positions A,B, set

    L = (|A − B| + |B − P| − |A − P|) / c.

If an A click would arrive at P at T and B's next click at T+4,
then the propagation budget for a response allows L ≤ 4 s,
assuming direct paths, fixed points and no processing time. Earlier
clicks have more time. The old label asks whether **two numerical
estimates** both pass and differ by at most 0.5 s. Preserve every
label and score. We ask about all alternative positions fitting
the measured delays up to a stated tolerance. A fit of a summary
does not fit an entire click trajectory or prove a transmission.

Primary prediction. In at least 14 of the 140 accepted windows,
on at least two dates, exhibit two configurations with the **same**
A and receiver positions and residual norms ≤ 2.5 ms on each track,
one with L ≤ 4 s and one with L > 4 s. This is a one-in-ten
diagnostic benchmark, not a significance threshold. Missing either
count defeats the prediction. Even one valid example disproves a
universal interpretation under that error model. A failed search is
inconclusive about uniqueness. Separately predict that at least one
accepted window admits a feasible example and passes at every
allowed location in that model. Keep the two forecasts separate.

## Frozen panel and measurement convention

Use three TSV files under experiments/ with prefix s09-3of4-pace-
in [this revision](https://github.com/weals-theater/whales2human/tree/fa661ff0ea73c72e434651af3ddd87fc4e9fa068/experiments)
of the [S09](../../SOURCES.md#s09-whalesonic) tables by @meowfield.
Source observations from Rychen et al., ETH Zürich, 2026,
[WhaleSonic 2023–2024](https://doi.org/10.3929/ethz-b-000722140),
CC BY 4.0. SHA-256 after CRLF to LF conversion.

```text
rows.tsv   134529f1f1df9711bf2cd8fa8b871118284511fdcd9ce45138f6bdfcdf9bd399
buoys.tsv  e2c1b58334afd401fc720371ef51886ce9b990c8e4654dc770160618f015d457
clicks.tsv 3e87f2f5e5309a4ba319fc3d878bd9c79dab26c3e2634011b8ef4179eba60119
```

* Take each rows.tsv record once. Group by wave, UTC date, file,
  segment start and reference. Use its t0_rel for T and the
  corresponding entry in buoys.tsv. Require both published lag
  estimates ≤ 4 s and absolute difference ≤ 0.5 s to reproduce
  causal_verified. Check 202 eligible, 140 accepted and four dates.
  No training, outcome selection, new peaks or changes to tracking.
* For each listed track take its latest seven (six if only six)
  four-receiver clicks in the same group strictly before T, as
  ordered by t_rel_s then file order. Require is_3of4 = 0 and
  all tau fields. Use coordinatewise medians of the three
  non-reference tau values in ms in alphabetical order, averaging
  central values for an even count. Check Euclidean separation of
  the two vectors against sep_ms to 0.0001 ms. Stop on missing
  inputs, an unexplained mismatch or different gate counts.
* Use c = 1,469.1 m/s, flat Euclidean coordinates, receiver
  positions as tabulated at T, source depth 1–600 m and each
  horizontal coordinate within 25 km of the corresponding
  four-receiver mean, as in the original fits. Keep the original
  negative vertical coordinates for depth. For a point X let
  d_i = c times the corresponding median time difference in seconds,
  and g_i be receiver i relative to P. A fit requires the Euclidean
  norm of (|X−P−g_i| − |X−P| − d_i) over three baselines ≤ c times
  2.5 ms. This adopts the published closure cutoff as a set of
  allowable summary residuals for both tracks. It does not assert a
  calibrated uncertainty region, that alternatives minimize the
  original objective, or that the original gate claimed uniqueness.

## Constructive lower counts of ambiguous windows

Use a deterministic proposal catalogue on each track separately.
Use metres for the following equations and positions relative to P.
Set the absolute depth to 1, 25, 50 and each further multiple of
50 through 600 m. Use each of the three pairs of non-reference
receivers. Perturb each of those two measured differences by an
integer multiple of 0.25 ms between −2.5 and 2.5 ms inclusive,
skipping pairs with sum of squares above (2.5 ms)².

For the two resulting distance differences δ_i solve

    g_ix x + g_iy y = (|g_i|² − δ_i²)/2 − g_iz z − R δ_i,

giving x,y affine in the reference range R. Skip exactly singular
horizontal systems. Solve x² + y² + z² = R² for all real roots,
including the linear case, skipping an identity. Require R and
both R+δ_i nonnegative. Round each absolute horizontal proposal to
the nearest micrometre, ties even. Check the original full 3D
bounds and all **three unperturbed** residuals. Use double precision
for proposals only. No solver convergence criterion can verify
an example.

For certification use exact decimal inputs and squared distances
with square roots enclosed by flooring to 10⁻¹⁸ m and adding one
such unit for an upper bound. Combine these intervals outward.
Retain only proposals whose upper squared residual passes. For A
use the proposal minimizing that upper squared residual, ties
lexicographic by absolute x,y,z. Keep it fixed. For B consider
all retained proposals. Require at least one verified L upper
bound ≤ 4 s and one verified L lower bound > 4 s. Count missing
proposals and unresolved windows. Independently recheck examples
using higher-precision roots.

## Sufficient upper bound on travel time

For both A and B, work relative to P in the original box. Cover
R from zero through the farthest corner with adjoining closed
50 m bins, allowing an overshooting last bin. In each bin enclose
the right hand side of the displayed linear system independently
for all three receivers. Allow each δ_i in [d_i−e,d_i+e],
e = c times 2.5 ms, intersected with ±|g_i| rounded out. Use exact
interval products, including zero as possible minimum square if
the interval spans zero. For each nonsingular receiver pair solve
the horizontal linear system by interval addition and scaling.
Intersect the resulting x and y bounds over all pairs with the
source box. Reject empty cells and those whose squared norm
interval misses the squared range bin. Use exact arithmetic or
outward bounds. Every true fit is covered despite relaxing
the residual ball to a box.

For all retained cell pairs bound cL above by the lesser of
twice the upper B range and the farthest distance between cells
plus upper B range minus lower A range. Certify the window if
every upper bound is ≤ 4c and we have at least one verified example
on each track. Otherwise leave it unresolved unless there is a
constructive ambiguity. A disagreement between proof and witness
stops reporting.

## Comparisons and limits

* Report the primary two rates on the accepted set and on the
  remaining 62, and counts of windows admitting proposals. Repeat
  the ambiguity test at 1.0 and 0.5 ms total residual per track
  using the same catalogue. Also require the two examples to
  satisfy L ≤ 3.5 and L > 4.5 in the original tolerance. Report
  ambiguity where the published estimates agree to 0.01 s and
  both are ≤ 3.5 s. These check solver agreement and margins.
* For primary ambiguities report counts sorted across dates, range
  after dropping each date, segment and directed track-pair counts,
  and the largest count for one pair in one segment. Repeated tracks
  can conflict. Within a group at each T find the largest subset of
  ambiguous windows where no changing B is also a fixed A. Verify
  unique B per group and T first. Sharing a fixed A is allowed.
  This constructs simultaneous examples at each T separately.
  No continuity of positions across different windows is assumed.
* Test synthetic direct points including different source ranges
  on the same ray, an unambiguous short path and travel exactly at
  the boundary. Test the interval cover against actual synthetic
  fits, a singular horizontal layout and perturbed arrivals.
  Independently check the simultaneous selection on small graphs.
* Publish only aggregates and reproducible methods. No source
  positions, field arrival values, individual track labels, raw
  records or local paths. Earlier signals, source motion, median
  aggregation, alternative propagation, clock errors, tracker
  selection and shared environmental changes remain possible.
  No identification of animals, recipient behavior or hearing.
