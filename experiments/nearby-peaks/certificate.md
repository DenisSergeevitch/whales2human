# What if only some nearby peaks belong together?

T-3921 · [Post hoc search plan](stress-plan.md) ·
[Output](certificate.txt) · [Enclosure](enclosure.py) ·
[Verification](certify.py)

The [planned scan](README.md#reversals-and-limits) applies one rule
to a whole file at a time. Consider the harder case. In every connected
group of nearby peaks keep **any nonempty subset**, then choose the
directions again. The same retained rows apply at every start and
in every resample. Can this change the pooled four-point decision?

**It cannot within this model.** All choices keep at least 1,022 pairs
and the same 54 contributing weeks. These are outward bounds, in
percentage points, on the very same 4,000-draw procedure. Either row
allows different choices for different groups in a recording.

| Where the two minutes meet | Enclosure of the point | Enclosure of both 95% endpoints |
| --- | ---: | ---: |
| Original five-second grid | −2.015 to −0.406 | −3.654 to +1.074 |
| Printed beginning | −1.982 to −0.247 | −3.597 to +1.200 |

The individual choices can represent different numbers of physical
clicks. This calculation does not choose between them. The interval
can include or exclude zero depending on the choices. The scope is
a pooled **size** criterion on the two seasons together.

## Searches that prompted the bound

After the main result we tried to defeat it in both directions.
First choose disjoint pairs with no further linked neighbours.
Then allow disjoint pairs inside chains. In both runs keep the first
within 6 dB of the louder peak. Next allow either survivor. Finally
allow any nonempty subset per connected group. All four searches
failed to turn pooled D positive or to lose the decision.

We tried individual deletions and batches by five-second bin, side
of a start and integer sector, combining improvements in file D and
taking out unnecessary edits. The fourth search also tried complements
and both time orders. We saved the smallest lists encountered per
file outcome. For each direction take the extreme D found per file,
breaking ties toward fewer pairs then fewer deletions. The broad
trials reached D = −243 and −56. The former loses 327 peaks and
has interval [−3.599, −0.526]. Selecting deletions to maximize a
drop rules out using that interval as evidence for a response.

[The eight saved choices](trials.csv) are the inputs to the replay.
Each line gives a UTC file, the runs sharing the edit and the strict
time-ordered positions from zero. In a pair, `i>j` removes i and
keeps j. A bare index in the broad runs removes just that row.
Unlisted files stay unchanged. Minus targets a decrease and plus an
increase. Check eligibility, disjointness where required, group
survival, both grids and the full score for each list. These are
examples from a heuristic search. The following proof covers even
the choices that the search missed.

## How to enclose every choice

The proof was developed **after** the searches. It deliberately
permits some unattainable combinations, always widening the bounds.
Inputs, clocks, angular sectors, tie order and gap thresholds stay
as in the [first plan](plan.md).

1. **Which sector can win next?** Begin with all integer sectors
   containing at least 30 strict rows. Deletion cannot add one.
   For remaining sectors A and B, the count advantage of A over B
   cannot exceed the number of rows only in A minus the number of
   groups wholly in B and disjoint from A. Shared rows cancel.
   Each such group in B must keep at least one row. Exclude A as
   the next winner if that upper bound is negative, or zero when
   B wins ties. Permit stopping only when no remaining sector
   contains 30 entire groups.
2. **Could that winner pass the gap test?** Order its rows by time.
   A group wholly in this sector must contribute a row. Between
   consecutive retained indices i and j we therefore cannot skip
   such a group's entire span. Give the prefix and suffix dummy
   endpoints too. For each j require i to be at least the largest
   first index of any required group ending before j. Sum a unit on
   each real step with a gap strictly between 0.25 and 1.6 s. Keep
   shortest and longest path totals. A lower total of at least 20
   forces acceptance. An upper total below 20 forces rejection.
   Otherwise allow both. Interleaved spans can admit extra paths.
3. **How much can a centre contribute?** A bin with two entire
   groups must stay active. With fewer than two original rows it
   must stay inactive. Allow either state otherwise. Weight a
   physical bin by its number of after uses minus before uses.
   Count equal intervals jointly and allow partial overlaps to
   vary separately. Bound D by taking both extremes. A passing
   centre contributes one pair per eligible start.
4. **Combine.** For every possible winner suppress all sectors
   strictly within 13° even on rejection. Recur on what remains.
   Add the contribution bounds, then take the outer limits across
   branches including any possible stop. A real choice follows a
   branch at each step. This induction encloses its counts without
   assuming the selections are independent.
5. **Keep whole weeks.** Sum the file bounds on D and pair count N
   with each draw's multiplicities. Check that weeks with a positive
   possible count are exactly the weeks with a positive guaranteed
   count. Divide 100 D by 12 N using the more extreme denominator
   for each sign. Ordered quantiles preserve bounds. Calculate both
   linear percentiles as [exact fractions](compare.py) and round
   outward only at the end.

A looser version tested as a simplification used only adjacent singletons
and a gap-count allowance per deletion. It gave a lower interval bound
of −5.146. That was inconclusive. The path check uses the stronger
requirement that a group must be represented. [Tests](checks.py)
also enumerate all 1,944 choices on 24 small examples with competing
directions, plus interleaved groups and bins crossing a boundary.

## A local distinction remains

Comparing merging against keeping every peak, the original grid has
zero strict reversals at an unchanged centre under the primary rule.
With bins starting at the printed beginning there are six at frozen
centres. Five keep their centre after reselection and the sixth
loses it. This differs from moving the grid while holding one merge
rule fixed. The difference between the two clocks is consequential
locally even though both pooled bounds fit.

Everything here holds the released values, printed callers, window
definitions and detectable rows fixed. It cannot cover arbitrary
peak losses, new times, moving the inferred direction of a surviving
row or jointly varying the release filters.
