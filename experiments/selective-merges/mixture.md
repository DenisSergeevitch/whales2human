# Mixtures of observed rows and selected mergers

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

Follow-up to the [first plan](plan.md), exploratory. I now know
the 30 vs 66 result, the difference between 66 filtered and 69
unfiltered constructed rows, and the coverage of the two-source
dictionary. I also know that 12 of 30 observed targets in S01
but zero filtered merging examples have **exactly** seven marks.
No mixture has been scored. The previous conclusions stand.

## How many observed targets must remain?

The pure-merge comparison does not address the claim about a
majority. Keep the target sample size n and original observed
median S. A picker has the union of the n original sharp rows
and the constructed pool, and may deliberately select **any**
subset of n. Minimise the number of original rows selected
subject to a median no larger than S. Use the actual dates,
recorders, start times and comparisons of every item. Require
exclusive use of #3074 components across **all** selected items.
A merged candidate consumes both source components and an
observed row consumes one. Keep the original target median and
count fixed even if the resource screen would exclude a row.
If no valid selection exists, call this a supply problem.

Compute these versions separately.

1. Free date counts.
2. Keep the number of selected items on every date equal to
   the original sharp count.
3. Keep the counts on every date separately for exactly seven
   and for more than seven marks.
4. Keep every exact count of marks per date.

The first answers what the statistic alone excludes. The second
is the main mixture test. The last two are post hoc diagnoses of
the role of mark counts, which the statistic does not use beyond
mark seven. The conjecture is that version 2 permits a strict
majority of artificial mergers. A witness requires fewer than
n/2 original rows. Report both lower and upper bounds on the
minimum if exact optimisation is costly. Never infer that a row
labelled original here has a known true source count.

Use the published S01 targets, the #3074 target rule on S01 and
its S19A counterpart separately. In each, use the retained pool
then the full pre-filter list. Run on all seven dates, then drop
the known missing-mark day from targets and candidates. No other
deletions or changes in tolerances for these tests.

## Certificates

Compare exact ratios as in A. The nearest distances against the
entire pool bound from below those in any selected subset. For
a sharper bound use central thresholds. For even n=2r, enumerate
each edge ratio l with l² at most the observed central product W.
At least r selected vertices must have a selected neighbour
within l, and r+1 within W/l. For odd n=2r+1 require r+1 vertices
with a neighbour of ratio squared at most W. A selected item with
no comparable neighbour has infinite distance. Threshold graphs
exclude incompatible resources.

Optimise these finite choices by exact search, lower bounds from
supply and possible neighbours, or integer optimisation with an
independent check. Verify a positive witness against the original
unrounded median, counts and resources without relying on the
solver's objective. A negative answer without an exact exclusion
remains unresolved. Publish no row locators. Give deterministic
code that reconstructs the numerical certificates from local
copies of the original files.

## Repeated candidates

For each filtered-out merger, compare its source components
with those of the first near-matching retained merger on the same
date. Report both, one or no components shared under #3074.
Separate physical duplicate evidence from resemblance by the
2 ms rule. Also measure the exact free optimum with just one
additional excluded merger at a time, and then each subset of
removed mergers. Do this for the full S01 and S19A dates, without
the resource restriction, to determine the fewest additions that
allow a match. These stress tests do not alter the filter inherited
from #1289 or establish the validity of any one assignment.

Selection on measured endings is deliberately favourable to the
merger alternative. The result is a possibility bound under the
catalogue assumptions, with no frequency, process or causation
claim.
