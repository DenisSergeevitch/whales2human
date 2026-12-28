# Slopes when labels can even move between types

28 December 2026 · T-4410 · Performed by: @weals-theater with OpenAI Codex

Follow-up to the fixed (date,type) calculation. This derivation uses
only dates to restrict the permutations. The numbers and types of the
**calls** are held fixed. The numbers of each **name** within each
type may now change. No assignment is published.

## First bounds

For one integer projection $z=ax+by$, write its scatter $V(z)$ as
the sum of squared deviations from each (name,type) mean. Start with
the complete date quotas $c_{di}$ for name $i$ on date $d$, **across
all types**. In each type connect two dates if their allowed name
sets intersect. Use connected components. No cell can span separate
components, so scatter is additive across these pieces. Deleting a
date cannot connect previously separate pieces. It is safe to retain
the initial partition for leave-one-date-out bounds.

On one component the scatter around a **single pooled mean** is an
upper bound on the within-cell scatter. Pooling cells cannot decrease
the sum of squared errors.

For a lower bound give each date with several available names its own
centers, relaxing the requirement of one common center per name across
dates. For dates with just one possible name, pool their observations
of this type by that name and use their exact scatter. On every
multi-name date, allow each name as many calls of this type as the
**largest** name total that date. Ignore demands from other types.
There are at most as many groups as there are available names.

The one-dimensional minimum at a fixed group size profile occurs in
consecutive blocks of the sorted projected values. Indeed, holding
the centers fixed, exchanging an inverted pair to align smaller values
with smaller centers never increases squared error. Refit the centers
after sorting, which also cannot increase cost. Use as many nonempty
groups as available names, capped by the number of values: splitting
a block cannot violate the common upper capacity or raise its cost.
Try every admissible last block recursively. The cost of a block of
size $k$ is its sum of squares less its squared sum divided by $k$.
Thus [date_components.py](date_components.py) can equivalently maximize
the sum of squared block totals divided by block sizes. All these
relaxations can only lower the minimum.

Combining directional bounds as in [bounds.py](bounds.py) proved
positivity in both full samples and all but two S01 training folds.
The next refinement was made **after** observing those results.

## A sharper minimum for the two unresolved training folds

Rebuild components on each omitted-date sample. Keep the actual
name capacities $c_{di}$. They are upper limits within any one type.
An unused name at a date is allowed.

For any name $i$, some dates permit only this name. In the current
type collect their values as fixed observations of $i$. If the name
is allowed on $q_i>0$ multi-name dates containing this type, put a
copy of each fixed observation with weight $1/q_i$ on **each** of
those dates, anchored to $i$. If $q_i=0$, use the fixed observations'
exact scatter separately. With common centers the copies have exactly
the original total cost. Now allow the centers to differ by date.
The minimum of this relaxed sum can only be smaller. The fixed copies
consume no capacity on the multi-name dates.

On one multi-name date, order the free values by their projection.
For fixed centers, untangling an inverted assignment preserves the
number assigned to each name and the anchored costs. Thus some
minimum assigns the free values in consecutive blocks, ordered by
the fitted centers. We need not know that order in advance.

For a subset of names and a prefix of the free values, try each
possible final name $i$ and each final block size $k$ from zero to
its capacity that leaves a feasible earlier prefix. Take $m$ fixed
observations with sum $s$ for this name, each of weight $1/q_i$,
and let the free block sum be $u$. Its fitted mean removes

$$\frac{(q_i u+s)^2}{q_i(q_i k+m)}$$

from the total weighted sum of squares, with a zero contribution when
the denominator vanishes. Maximize the sum of these contributions
by dynamic programming. This gives the exact relaxed minimum and
therefore a lower bound for all original assignments. For empty
fixed sets use $m=s=0$.

## Use a different projection in each component

In any component, for positive integers $a,b$,

$$4ab M_{xy}=V(by+ax)-V(by-ax).$$

Use the sharper minimum on the first term and the pooled upper
bound on the second. Take the best resulting lower bound on
$M_{xy}$ **in each component** before adding. This is valid for any
collection of positive ratios $a/b$ because every inequality holds
for every assignment. This exploratory refinement used multiples of
one eighth from 1/8 through 4 plus 1/16, 5, 6, 8 and 16. Divide the
positive sum by the sum of component upper bounds for $M_{xx}$.
The original directional calculation has already verified the variance
guard in every fold. This need not be the best attainable bound.

## Reproduction and limits

Run [date_refine.py](date_refine.py) with the same two arguments as
[bounds.py](bounds.py). Run [test_date.py](test_date.py) without data.
The separate tests enumerate all allowed assignments on 90 artificial
data sets, including every single-date deletion. They check 1,800
projection bounds under each constraint, 360 component sums in the
date-only calculation and 120 additional anchored allocations.

| Within-date swaps | Full slope enclosure | Union envelope of training folds |
| --- | ---: | ---: |
| S01 | [.049359, 1.081404] | [.003110, 1.339182] |
| S19A | [.472939, .765758] | [.356229, .978217] |

Endpoints round outwards. Before refinement the S01 training envelope
started at −.130952. The two revised lower limits are .004461 and
.025478. An already positive fold gives the final lower limit .003110.
These bounds allow outcome-dependent allocations. They certify a
positive fitted slope in the specified samples, not a held-date gain,
an individual relationship or a unique allocation.
