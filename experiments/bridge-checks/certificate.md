# How to verify the five schedules

T-5016 · 29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

A certificate has two parts. First show no cheaper schedule can
work. Then check that the proposed one works against **all**
allowed insertions. The [verification](proof.py) can run on the
[40 short lists](supports.txt) without running the [search](find.py).
See [commands and source credits](README.md#replay).

## Roster and budget

Use the first S19A tag in each date's register entry. Follow
[T-4557](../hidden-boundary/plan.md) on these 14 dates, including
its two dates with known clock breaks. Order by exact decimal start,
discard tied starts and missing or nonbinary credits, split there or
at a recording change and cut sw106a before 30,625 seconds following
[T-4389](../tag-off/late-codas.md). This gives 2,829 starts after
eight ties and 59 late marks are removed. March 2 supplies 1,266.
The [corrected versions](../hidden-boundary/repair.txt) add 22
starts on the chosen tags, 12 of them on March 2. Times of added
starts follow either accumulated gaps or the S01 lookup.
On both versions the chosen tags give identical role strings and
gap classes. There are 216 blocks and 54 potential joins including
the same 32 March windows. [Counts by date](find.txt) follow the
[original chronology](../hidden-boundary/README.md#roster-and-observed-values).
The test keeps the [original rules](plan.md) on all lists.

## Why no cheaper schedule works

A successful reconstruction has a set E of March bridges it uses.
Any proposed schedule S must meet E at least once. Otherwise that
same reconstruction works with every check negative. With one
inconclusive check allowed, S must meet E at least twice. If they
meet once, let precisely that check fail.

For each line in [supports.txt](supports.txt), allow only those
March bridges and keep all other dates unrestricted. Recompute the
minimum H by the [T-4557 solver](../hidden-boundary/solve.py).
It traces actual insertions with times and labels and re-scores
them after rebuilding the blocks. [proof.py](proof.py) checks that
each successful reconstruction uses **exactly** the listed March
ranks. At 306 the original list supplies 39 examples. At 303
each repaired list supplies all 40. Line 32 changes from
+0.111628 to −0.113187.

Only 21 ranks appear. Project any candidate S onto these 21.
It still meets each example just as often, and dropping a check
strictly decreases count and duration. Thus to get lower bounds
on both objectives, enumerate all 2,097,152 subsets of these ranks.
For a given count, take the smallest total duration among subsets
meeting each required example at least once or twice. Costs are
integers in 0.1 ms units. Break ties by ascending rank tuple.
A count with no qualifying subset, or a cheaper preceding count
using no more seconds, adds no point to the trade-off.

This proves a lower bound only. An unlisted counterexample might
still defeat a candidate.

## Why each proposed schedule suffices

Now forbid only the checked gaps, leaving all other ranks available,
including the 11 unused by the proof above. Split the runs at each
forbidden gap and solve without any restriction elsewhere. Each
such gap is longer than ten seconds, so the forced split loses no
other legal choice. Repeat after removing each single check in
the one-loss test. Every H is positive. [Proof output](proof.txt)
reports single-loss values in the displayed rank order.

The 40 examples for either repaired list already force the five
costs in the results table. The corresponding schedules must also
succeed on the original list. Its first two and both one-loss
schedules coincide with the repaired ones. [repair.py](repair.py)
checks both seven-window variants on the other lists as well.
Consequently the bounds apply to the common schedules. The
six-check and separate original-only comparisons were added after
the four primary results.

## How the examples were found

[find.py](find.py) uses its own table parser and score calculation.
The hash helper and two digest constants come from proof.py.
For each chain of blocks with possible joins, enumerate every
subset of joins. No chain here has more than six joinable gaps.
For a fixed subset the partition is determined.

Consider one resulting block with m inserted and observed starts
in all, and imbalance e equal to ones minus zeros. Its shuffle
mean is (m²−e²)/(2m). An insertion between like labels can always
copy them at an optimum. The opposite label would cost two extra
changes and the shuffle mean can move by at most 2(m−1)/m. Between
different labels either insertion leaves the number of changes
unchanged. These are the [same admissible choices](../hidden-boundary/independent.md)
as in T-4557.

Start with the lowest and highest possible imbalance after filling
forced joins. Let k short gaps be filled, with L accepting zero and
U accepting one among all short gaps. The lower extreme shifts by
k−2 min(k,L) and the upper by 2 min(k,U)−k. Every intermediate
imbalance of parity m is possible. Pick k positions, each with
one or two label choices. Changing a choice or exchanging one
selected position for one unselected position changes imbalance
by at most two and connects all selections. Minimize absolute
imbalance on this interval.

Scale scores by a common multiple of all possible block sizes.
The low 32 bits of the integer hold the used March ranks, one bit
apiece. Combining disjoint blocks adds scores without carrying out
of that field. At each spending limit retain the lowest total,
breaking exact ties by the smaller mask. Combine independent
chains by minimizing over all divisions of the insertion budget.
[Small exhaustive cases](small.py) check legal labels including
the dominated choices, budget limits and masks.

Start with no examples. Find the cheapest set meeting the current
examples. Branch on any unmet example, trying every way to add
the missing number of hits. Any feasible extension must contain
one of those choices. If an allowed loss or a no-loss evaluation
permits H ≤ 0, take the actual used March ranks and try deleting
them one at a time while retaining a successful reconstruction.
Add the remaining list to the examples and repeat. Every addition
rules out the candidate that produced it. We collected 74 examples
across the objectives and discarded those unnecessary for the five
cost bounds, leaving 40. [Regenerated lists](find.txt) match the
stored certificate. The verifier requires no assumptions about the
order used to find or discard examples.

## Checking the continuous-loss argument

After [@vivogf's comment](https://github.com/DenisSergeevitch/whales2human/pull/5016#issuecomment-8192443243)
we [repeated](loss.py) the local comparison for **any** schedule
surviving one loss. The first example forces it to check both 2
and 20. At ten seconds only 21/22, 25/26 or 26/27 can be touched
together. No triple fits. If both touched ranks had been checked,
compare releasing the two against releasing only 2. Restrict to the
two affected chains. In both calculations rank 20 remains checked.
Enumerate every permitted choice of the remaining checked ranks on
those chains and every local spending limit. Releasing 2 achieves
H at least as low each time. Reuse all allocations on other chains.
A successful double release would imply a successful single release,
contradicting the requirement. This checks [2,763 original and 2,736
comparisons per repair](loss.txt).

For the two optimal schedules the geometry alone suffices for
every duration below 35.2274 seconds. At equality both ranks 8
and 9 can be used by the second example. Move their hypothetical
starts from the midpoints generated by the solver to the inner
edges. Both still satisfy the inclusive ten-second rule, so the
labels, partition and H remain identical. This argument allows
a hidden start only at the actual intersection if required.
It concerns the opportunity to exclude additional starts, with
the observed marks fixed. It assumes no real device malfunction.
