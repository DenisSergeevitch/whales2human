# Certificate and simulation details for the extension protocol

This document is part of [plan.md](plan.md).

## Deterministic bounds over all optima

Write F=M₂ and D=M₃−F. For any particular optimum P compute R exactly
on its unused marks. Such a witness proves H≥R and L≤R. The reverse
inequalities require a proof ranging over all optimum assignments.

Use x for two-path cell indicators. Keep at most one incident cell at
each mark. To impose a path count cap p use the transitive order
with coordinates u=2000(B−A)−6(A+B), w=2000(B−A)+6(A+B). A cell
precedes another if both coordinates increase by strictly more than
4000 ms in those scaled coordinates. A conflict chain of p+1
selected cells is forbidden. Give each cell a height equal to the
longest selected chain strictly below it. Constrain height plus its
indicator to be at most p and at most the height of each cover above
it. These conditions also suffice by coloring selected cells by depth.
Use separate heights for separate pools.

For endpoint-only questions, sort each old path without changing
its occupied mark sets. The corrected endpoints increase in midpoint,
and each sorted endpoint remains within 0.5 ms of its corrected value.
If the two endpoint errors are e,f then
|f−e|+0.003|f+e|≤2 max(|f|,|e|)≤1 ms. This preserves the same lag
curve. Each old path must have at least F−M₁ cells. The earlier
prefix and suffix relaxation using only neighboring compatibility
can therefore prune x when total depth is below **F−M₁**.
The threshold for a strictly better two-path solution in #3349
was one higher and cannot be reused. Do not apply this sort to
a new path restricted by a measured-lag window. Allow all of its
window-eligible cells.

### Which marks can be left over?

Start with an envelope of all possibly unused marks on each tag.
A proposed smaller envelope E is valid if no optimum omits any
mark outside E. Add the requirement that at least one mark in its
complement be omitted. With at most one use per mark this is one
linear inequality on endpoint incidences. Prove the new two-path
upper bound at most F−1. A failing witness of size F reveals further
omittable marks to add to E. Split candidate groups if needed.
Retain unproved marks in E. Branch-specific envelopes are valid
within the certified branch only. This step accelerates subsequent
tests and does not assume that the individual omissions can occur
simultaneously.

### Is H at least k?

For k between 1 and D, require up to F old pairs x and up to k new
pairs z. Use the certified omission envelope to restrict only the new
cells. Share both endpoint capacities. Put height cap two on x and
one on z. The test objective is the total number selected in the two
pools. F+k is feasible exactly when some optimum has an extension
of at least k. An upper certificate below F+k rules this out.
A witness needs only the explicit two old groups and one new group.

### Is L below k?

Seek an optimum P which leaves no eligible k-cell path. For each
known legal k-path add one constraint requiring at least one of
its endpoints to be occupied by x. Sum the x indicators incident
to the union of its endpoint sets, counting each indicator at most
once, and require this sum to be at least one. Solve again. Each
candidate P of size F either proves L<k by exhaustive checking of
its residual graph, or supplies additional k-paths and hence cuts.
A certified upper bound smaller than F proves L≥k without ever
listing every possible k-path. The verifier must validate all cuts
by their k original pairs. It need not trust the order of discovery.

### If the old two paths must change

To distinguish a change of path membership from pair deletion,
take k=D. Choose disjoint x,z of sizes F,D. Require x to have height
at most two and their union to have height at most three. Remove the
one-path cap on z. This tests preservation of all old pairs under
recoloring. A direct witness supplies both colorings and the inclusion.

For this test, sorting may change the pair set. Use all x candidates,
or a safe enlarged pool. If a cell occurs on a path of length h,
sorting maps its corrected position to another raw pair within 1 ms
on **each** tag. This follows by adding the 0.5 ms bounds on the
old and reassigned raw endpoints. At least one cell in that rectangle
must have sorted depth at least h. Keep every old cell with such a
neighbor for h=F−M₁. The omission envelope remains valid because
sorting preserves both occupied endpoint sets. This test concerns
the unrestricted case only.

### Evidence standard

Use integer replays of the #3349 type. Any nonnegative integer linear
combination of the valid rows Az≤b with multipliers w, scale s>0,
bounds 0≤z≤u, and unit-count objective c gives the upper bound

$$
\left\lfloor
\big(w^T b+\sum_j u_j\max(0, s c_j-(w^T A)_j)\big)/s
\right\rfloor.
$$

Split on any unresolved binary and check both values. Unfinished
branches preserve an interval. Prioritize the unrestricted case,
then 500, 25, 100 and 10 ms. Reuse witnesses and monotonicity
in width. Test the extrema, the omission envelopes and pair
recoloring on exhaustive small synthetic examples. Solver output
alone never certifies impossibility.

## Exact residual score

Make one vertex per eligible residual pair. Join two if they share
neither index and pass the stated pairwise lag inequality. Every
clique is a legal path, including any crossings or equal times.
Enumerate cliques with bit sets. For each width retain the maximum
size and the minimum and maximum planted overlap among all maxima.
Also test the existence of any legal triple using at least two
original rows on each side. A higher maximum from a different triple
does not erase that evidence. Rows impose no condition on R itself.
Use exact integer times, keeping unrounded centers and inclusive
window boundaries.

## Randomness and controls

Use Python 3.12 random.Random with a separate nonnegative integer
seed for each replicate. Form UTF-8 text by joining the following
five fields with a single vertical bar. Convert the SHA-256 digest
to an unsigned big-endian integer.

* The fixed text `extension-v1`.
* Case name in `2092_full`, `2092_isolated`, `2173_full`, `2173_isolated`.
* Witness source `joint`, `25`, `100` or `500`.
* Model `permute`, `translate`, `background` or `plant`.
* Replicate number in ordinary decimal starting at zero.

For random gap permutations, call shuffle on the labeled gaps.
For translation call randrange(g+1) once per run. Process A then B,
each in chronological order. In exhaustive mode take permutations
in input order with repeat values retaining multiplicity. Tally
unique arrangements by the two ordered tuples of residual timestamps.
For model `background` use the translation rule with this distinct seed.
Use its scores as paired no-injection baselines.

For each control replicate draw one placement of three injected
pairs. Use the first two of the same draw for the two-pair control,
leaving the third destination at its background time. The sequence
of the draw is determined by `plant`. On the anchor tag enumerate
all triples of residual indices in increasing original index order.
Let U denote ticks per ms. For each proposed triple intersect
[−20U,20U] with the set of integer offsets d that keep each
nominal destination inside its selected tag's original first-to-last
time range with a 0.4 ms margin at both ends. For an A anchor the
nominal destination is B=A+c+d. For a B anchor it is A=B−c−d.
Choose uniformly by choice from the triples with nonempty
intersection. Shuffle the three anchor indices. Draw three distinct
destination indices with sample from range of the destination
residual length. Draw d by randint from the inclusive intersection.
For each injected pair add a separate uniform integer lag error e
from [−0.4U,0.4U] by randint, so the measured lag is c+d+e.
The destination time changes, the anchor and the matched backbone
do not. The synthetic pair truth follows its residual indices.
Do not treat old row IDs as new source labels on these injections.

Check the designated pairs explicitly before scoring. Each planted
path must satisfy the 25, 100, 500 and infinite windows. If fewer
than three marks are available on either side or no placement fits,
report a skipped replicate and reason. Do not redraw the background.
Report counts by injection direction and denominators. At each width
report the minimum and maximum overlap with the known allocation
among maximizing paths, including the fraction with minimum at least
two. A two-pair control and a three-pair control use the same background
and two common injected pairs.

For sampled proportions with n trials and s successes use the 95%
Wilson interval with z=1.959963984540054 and p=s/n.

$$
\frac{p+z^2/(2n)\;\pm\;z\sqrt{p(1-p)/n+z^2/(4n^2)}}{1+z^2/n}
$$

Use separate simulation intervals by injection direction. No Monte
Carlo interval for exhaustive enumeration, no interval when n=0.
These intervals quantify only random simulation error conditional on
the fixed inputs. Do not treat different masks or assignments as
independent experimental units.

