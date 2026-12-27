# How many linked marks must leave one fixed direct ray?

Exploratory follow-up to [#3379](https://github.com/DenisSergeevitch/whales2human/pull/3379) · 26 December 2026 · @weals-theater with OpenAI Codex.

## What this can disprove

On the same two sw090 exchanges, ask whether one stationary source,
constant clock offsets and one fixed ray on each receiver can explain
the selected arrivals **after deleting an arbitrary questionable
pair**. The primary state is direct on both tags (DD). Rejection
with deletion budget one requires a certified lower bound of at least
two departures. Report the full guaranteed deletion tolerance, also
for the loss of whole linked series. A previous time or echo fit
with alternative rays supplies an example, not a minimum.

The measured timing patterns, earlier pair conflicts and #3379's
alternative-ray examples have been seen. No results of the new
deletion or curvature tests have been used to set this plan. The
two exchanges are on one spent day off Dominica, 31 March 2015,
overlapping S01. No holdout, prediction, individual attribution,
recipient, behavior, intervention or translation claim. Changing
source position, mismatches, clock drift, annotation error, surface
motion or incorrect acceleration and range limits are competing
explanations. Failure of the DD model alone cannot identify an echo.

## Frozen inputs

Use the exact [#3350 selection](https://github.com/weals-theater/whales2human/blob/0f1f2426e0425dfde6a5c85db05536c0c4431736/experiments/image-source/plan.md).
Field records by the Dominica Sperm Whale Project,
[Assayag, Gero, Paradise and Diamant](https://doi.org/10.1080/09524622.2026.2684665),
[S19A](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
Use @lemonleks' [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074)
links at 986269cf39559b823b2d07670f07982158bcd7b7, pairs.csv
SHA-256 `61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b`.

Header line one. Keep S19A links between sw090a and sw090b unique
at both row endpoints within that tag pair. Require (Tag, REC, Bout)
on each side as at 2092/2377 for the first or 2173/2460 for the
second. Start with TsTo seconds. Add positive finite ICI1, ICI2 and
so on through nClicks or until the first missing or invalid gap.
Pair elapsed times since row start within 1 ms inclusive, unique
both ways before masking. Drop a linked mark if either member is
within 1 ms inclusive of another row on its tag anywhere in the
deployment. Keep every remaining pair. Stop on a discrepancy from
34 series and 156 pairs in the first or 42 and 226 in the second.
One vertex is one fixed linked mark pair. Record both row numbers
and zero-based original click indices. A series is its linked row
pair. Never reselect or relink when removing observations.

## Geometry

A stationary emitter and two moving receivers in a homogeneous
medium with C=1500 m/s. Arbitrary fixed offset on each tag, no drift.
Subtract the midpoint of the measured B−A range from B separately per
exchange. Only differences matter. No emission spacing floor. All
retained pairs must have the same DD assignment. The same necessary
conditions hold for any specified constant D/R assignment with a
stationary image in a fixed planar reflector and corresponding ranges.
They do not count specifically DR, RD or RR marks.

Use #3379's primary receiver budgets V=5 m/s and A=2 m/s² and repeat
with V=10 m/s and A=10 m/s². Each receiver obeys the bounds throughout
its own arrival interval. Use µ=0.5 ms per arrival. Repeat with µ=1 ms
as a timing sensitivity. Use each conversation independently. There
are two comparisons at each setting.

1. Speed only, with no acceleration or lower-range assumption.
2. Speed and acceleration, adding slant range at least 500 m to the
   fixed source (or specified image) at **every** time throughout
   the interval for each receiver. This floor is a new illustrative
   assumption. Prior maximum reception ranges imply no such floor.

No pressure, source-depth or azimuth constraint is used. Dropping
those constraints makes both exclusion tests conservative. The speed
comparison applies without the floor. The second is conditional on
it and cannot automatically be compared with a constructive example
that satisfies a different floor or counts only mixed rays.

## Scores and falsification

Build the conflicts in [curvature-method.md](curvature-method.md).
The speed score is the smallest number of vertices whose deletion
removes all incompatible pairs. The curvature score is the smallest
number hitting all incompatible pairs and triples. A selected vertex
removes both tag readings of that pair. Compute both scores again
after replacing each vertex by its entire linked series, counting
any repeated series in a conflict once. The resulting two deletion
units answer different questions. Use exact rational comparisons,
including all boundary ties. Report edge sizes before and after
discarding supersets.

A certified minimum d means that deleting any d−1 marks, or series
in the corresponding analysis, leaves a contradiction when d>0.
With d≤1 the test fails to establish robustness to one deletion.
An acceleration contribution requires a strictly higher certified
deletion lower bound than the speed-only optimum on the same mask.
An exact hitting number is a lower bound on physical departures.
A conflict-free surviving set need not admit a physical trajectory.
No failure of a numerical search is itself evidence. If exactness
is unavailable, report verified lower and upper bounds for the
combinatorial score and identify unresolved cases.

For raw-audio triage use µ=0.5 ms at both budgets. Report a minimum
deletion example, the vertices forced in every minimum solution and
the union of possible minimum deletions where certifiable. Also give
a disjoint family of explicit conflicts, at least one of whose
vertices must change per member. For every reported vertex, list
A and B source rows and original click indices. Give the largest
incident excess in ms for speed conflicts and separately for
three-vertex conflicts remaining after pair pruning. Break ties by
lexicographically increasing lists of (A row, A ordinal, B row,
B ordinal). A mandatory deletion at the optimum can be avoided at a
larger cost. None is an annotation error diagnosis.

Optionally strengthen only the acceleration lower bound with the
specified common-curve feasibility relaxation. Keep this result
separate from the pair and triple score. Any stricter bound needs
an integer-replayable certificate. Test on synthetic curves, exact
equalities, reversed order, timing perturbations and small hypergraphs
checked by exhaustive deletion. Do not score a moving-source variant
in this analysis.

[#3387](https://github.com/DenisSergeevitch/whales2human/pull/3387)
asks which direct counterparts could be available in the archive.
Here an alternative ray can have any delay. We check necessary
kinematic regularity of the retained fixed rays instead.
