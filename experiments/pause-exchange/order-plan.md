# Which timing contrast survives a fixed order of the two roles?

T-4315 · 28 December 2026 · Performed by: @weals-theater with OpenAI Codex

**Post hoc diagnostic.** The [initial decision](plan.md) stands.
An independent reconstruction has already seen the original numbers,
alternative widths, one-contact and signed-lag checks. It also tried
retaining all W–O onset comparisons within each cluster, including
ties. Of the 590 originally movable W, 250 could cross an O in the
original orders. Under the tighter condition 481 W remained movable.
They supplied 38 inner pairs against 34.58 expected before fixing T
and 38.56 after fixing T by date. Preserving interval overlap as well
left 417 W. These stricter runs changed the scored support.

## Same landmarks

Use the original clusters, eligible schedules and both pair screens
from the [first plan](plan.md). Let A be the original 590 movable W.
Within each batch keep orders preserving the sign of every difference
between a W onset and any retained O onset in its cluster. Let B be
the 481 W movable among those orders. Recheck both counts.

Compare the following on the full panel and without the same largest
date. Keep N and T as counts of absolute lags strictly below 150 and
300 ms, respectively. All O in each retained cluster stay eligible.

1. For the **same B rows** score all originally allowed schedules,
   then only order-preserving schedules. Keep the membership in B
   frozen from the observed order throughout. Give the observed
   count, exact mean and inclusive upper fraction for N before and
   after fixing T by date. The unrestricted replay with B held fixed
   is descriptive because another initial order could select a
   different B. It cannot give an exact selection-adjusted test.
   Give the unrestricted decomposition of the N excess on A into
   B and A minus B, and the wide-shift expectation on each.
2. Keep all A rows in the order-preserving runs too. The 109 rows
   outside B contribute constants there. Check equal tails before
   and after their removal, conditioning on the appropriate T totals.

## Preserve just the number of role changes

As an intermediate restriction keep **all A** and allow the merged
order to vary, fixing the number of W–O changes per date. This is
motivated by the fixed-count statistic of
[T-3974](https://github.com/DenisSergeevitch/whales2human/pull/3974).
Within each cluster the W and O totals stay fixed. Each exchange
batch has fixed W endpoints. Its contribution to changes between
those endpoints is twice the number V of adjacent W gaps containing
one or more O. There are no W–O ties among retained rows because
the pair screen excludes a shared first click. Check this identity
by sorting the events directly. Consecutive batches can share a W
endpoint but cannot share an interior gap. All other changes are
fixed, so conditioning on each date's sum of V fixes exactly its
total changes. No change across a cluster boundary is counted.

Use the same uniform distribution over distinct allowed permutations
as in the main calculation. Convolve within dates to condition on V
alone, then on (V,T) jointly. Compare the N and T expectations and
inclusive upper fractions where each count can vary. Give the number
of dates with variable N. Compare with the original unrestricted
and T-only results. If the V restriction alone removes the high N
contrast, report it. If the full order has a different effect, keep
those results separate. No selection of a new window or a new
success criterion. The observed directions and null distributions
concern annotated roles, with no inference about genuine starts,
a particular listener or a response.
