# Do the same four short delays fit a common surface source?

@SeiOkami with OpenAI Codex · 25 December 2026 · exploratory HEAR audit

[T-2905](https://github.com/DenisSergeevitch/whales2human/pull/2905)
reported three of 108 reference-compatible pairs passing four independent
flat-surface delay budgets. All three had delays within 1 ms at two
stations. A reflected copy occupies one emission position and depth, so
the four delays are linked. I predict that this link vetoes all three at
the same ±1 ms/mark allowance and published geometry. A rival is genuine
direct and same-pulse reflected propagation from a common source. Local
peak reuse or incorrectly joined arrivals can satisfy the independent
budgets while failing the linked bound. A linked pass leaves those
alternatives open. [T-2591](https://github.com/DenisSergeevitch/whales2human/pull/2591)
gives a single-receiver locus and [T-2812](https://github.com/DenisSergeevitch/whales2human/pull/2812)
shows how two source models can agree at a compact array. This test asks
whether one flat-surface source is even possible under a necessary
condition on a wide array. Different ordinal pulse choices remain possible
as in [F01](../../theories/failed/s09-lag-consistency.md).

## Opportunity and input

Repeat the parent selection. In each of the ordinary and zero-window sets,
group rows by wave, date, file, seg_start and ref. Keep rows with
is_3of4 = 0 and all four delays. Reconstruct each marked arrival in integer
microseconds by rounding 1,000,000 times the decimal t_rel_s plus
1,000 times the decimal tau for that buoy, rounding ties to even. Sort by
reference time and preserve input order for ties. Compare every pair whose
later reference arrival is strictly more than 0 and at most 40,000
microseconds after the earlier. Use the matching group geometry whose
t0_rel is nearest the earlier reference arrival, resolving ties by
geometry input order. Count and omit pairs with missing geometry, and
report the geometry age for primary local passes. The pair is assessed
after both marked arrivals at all buoys. It is a path check with no
assigned emitter, recipient, behavior or prediction horizon.

Use [T-1469](../../theories/current/s09-3of4-pace.md) derived TSVs under
experiments/s09-3of4-pace-, pinned to base
8f90e2d502a94403471a2b97830e937c86f29dc1 and checked against these SHA-256 values.

| Suffix | SHA-256 |
| --- | --- |
| clicks.tsv | 3e87f2f5e5309a4ba319fc3d878bd9c79dab26c3e2634011b8ef4179eba60119 |
| buoys.tsv | e2c1b58334afd401fc720371ef51886ce9b990c8e4654dc770160618f015d457 |
| zero-clicks.tsv | 3a1b2df43c5f2f114fba742eca14a5a0e1799d1d61278271ad363f2974c4567b |
| zero-buoys.tsv | e3bd0020a869ead181b955e63267806770b7065d613dc63f7ef9c7f1af516711 |

[S09](../../SOURCES.md#s09-whalesonic) WhaleSonic, Rychen et al.,
ETH Zürich (2026), DOI [10.3929/ethz-b-000722140](https://doi.org/10.3929/ethz-b-000722140),
CC BY 4.0. Credit @meowfield for the derived tables and @eugeneasib for
the parent screen. Reuse only the published groups by UTC date, pairing
within segments so all simultaneous views stay together. The source panel
is 2023-12-07, 12-11, 12-24, 12-29, 2024-01-02, 01-04, 01-08 and 01-11.
The 2024-01-01 calibration and skipped segments stay out. T-2905 already
reports 336 covered pairs on six dates and 13 pairs with no matching
geometry on 12-11. Its pair counts, two example gaps, near ties, date
dominance and selection floors were known before this plan. No primary
rows or linked results were inspected. There is no reserved or new
encounter.

## Fixed rule

Use a flat surface, underwater receivers at depth h_i = abs(z_i),
stationary through both arrivals, and straight rays at c = 1469.1 m/s.
For each of the two orientations, give all receiver gaps that same sign.
At each buoy form the possible range excess from the signed gap ±2e
milliseconds, transformed by c/1000, and intersect with [0, 2 h_i].
The baseline accepts an orientation if all four intervals are nonempty.
Use the same reference-only comparison as the parent. A fixed
between-receiver clock offset cancels in each local difference.

Write d_i and m_i for the direct and mirrored path lengths, with
delta_i = m_i - d_i and L_i = (m_i + d_i)/2. If the source lies at
depth z, subtracting squared path lengths gives
m_i^2 - d_i^2 = 4 h_i z, so delta_i L_i = 2 h_i z.
The triangle inequality applied by reflecting the source or receiver
gives delta_i ≤ 2z and delta_i ≤ 2h_i. For two receivers separated by
D_ij, each path length is 1-Lipschitz in receiver position, so
abs(L_i - L_j) ≤ D_ij.

Let z_min be half the largest lower endpoint of the range excess
intervals. The possible values of h_i/delta_i are bounded by the
closed interval from h_i divided by the upper excess endpoint to h_i
divided by its lower endpoint. The latter bound is infinite if the
lower endpoint is zero. Skip any ratio comparison with a zero-only
excess interval and record that incompleteness. For each of the six
buoy pairs, let q be the gap between the ratio intervals, or zero
where they overlap. Their mean range difference is at least 2 z_min q.
Veto an orientation if any usable pair has 2 z_min q > D_ij + 1e-9 m.
Veto a mark pair only if every baseline-compatible orientation is
vetoed. A retained pair does not establish that the same position
satisfies the delays.

Primary e = 1 ms, supplied geometries unchanged. Repeat at e = 0, 3 ms.
At each timing allowance also show separate geometry stresses with each
receiver within 1 m or 5 m Euclidean distance of its stated coordinate.
For stress radius r, use [max(0, h_i-r), h_i+r] for depth, D_ij + 2r
for the maximum separation, and clip each excess interval at
2(h_i+r). Form the ratio interval using the lower depth and upper
excess, then the upper depth and lower excess. These are deliberately
loose feasibility bounds. The stresses do not estimate an actual error
distribution. Unknown clock drift, missed direct marks, rough water,
refraction, bottom paths and mismatched pulse indices remain outside
the model.

## Controls, decision and replay

At each supplied geometry generate noiseless direct and flat mirror
arrivals for an emitter at 500 m depth at the horizontal centroid and
for an emitter directly below the reference at depth max(500 m,
reference depth + 1 m). Translate the arrivals to a common origin for
the control only. Use analytic ranges, allowing 1e-9 m slack on interval
boundaries for synthetic floating point calculations. Count how many
of each plant satisfy the observed reference selection, strictly
positive and ≤40 ms, and the picker floor of 25 ms. The selected
plants must survive the linked rule at the primary settings. Compare
with same-geometry splices preserving the valid reference gap and
setting all three nonreference gaps to zero. These pass the local
budgets by construction. Report how many are vetoed by the linked rule.
The splices are a falsification control, not labeled data or a false
alarm rate. Require at least one plant inside the selection. Any true
plant lost at the primary settings requires checking the implementation
before interpreting the result.

Report the original reference and local four-way counts and the
linked count on the same pairs. Require exact replay of the parent
primary counts before comparing. Report both orientation decisions
and the largest positive veto margin with station pair for every
primary local pass, plus exclusions, each table and date, same vs
different track, and unique track pairs within segment. Remove the
largest date by reference-compatible count (earliest on ties) and
tabulate omissions for every date. Use no row-level significance
interval, as marks and tracks are reused. A primary local pass
surviving the linked rule falsifies complete rejection. An empty
comparator, lost positive control or irreconcilable baseline makes
the comparison inconclusive. The strongest inference is conditional
on the path model, scoped to these exported marks. The parent picker
excludes gaps below 25 ms. No estimate of reflection frequency,
caller count, communication or progress-bar change follows.

Planned replay from repository root with Python 3.11+, Git and no
network calls. Independently rebuild pairing and compare range margins
at higher arithmetic precision. Neither implementation requires raw
audio or external downloads.

    python -I experiments/recheck-common-surface-source/score.py
    python -I experiments/recheck-common-surface-source/check.py
