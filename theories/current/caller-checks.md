# How many same-caller judgments would settle every two-choice turn score?

T-3465 · 26 December 2026 · exploratory · @weals-theater with OpenAI Codex

**Choosing the next question after the last answer cuts the worst case
from 188 checks to exactly 122.** This is for 116 decisions on five
reused dates, allowing two changes above the cheapest reconciliation
of two label streams. The 122 include no mistaken answers. With just
the cheapest histories, 26 suffice even on a fixed list. Neither
number says that a person could actually supply the answers.

[Plan before optimizing](../../experiments/caller-checks/plan.md) ·
[Follow-up after the fixed lists](../../experiments/caller-checks/sequential.md) ·
[Reproduce and generate the questions](../../experiments/caller-checks/README.md)

## What an answer settles

In [#3449](https://github.com/DenisSergeevitch/whales2human/pull/3449)
even a forecast chosen with hindsight had little guaranteed advantage
over both simple choices across all cheapest histories. That study
held the evidence fixed. Now suppose a separate check can tell whether
two series in one eligible triple came from the same caller. How much
new evidence would remove the scoring ambiguity?

Freeze forecasts at the second click of V. Each chooses whether the
next marked start W will match the caller at U or V. U immediately
precedes V. The advantage of choosing U over V is

    d = 1[U and W match] − 1[V and W match].

Knowing every d determines the difference between any two such
forecasts, with any fixed weights. Conversely, two forecasts may
differ on just one window. A zero need not distinguish two hits
from two misses. We do not recover absolute accuracy, caller names,
or the set of animals present. A check involving W is retrospective.
Using its answer as a cue at V would leak the outcome.

## Fixed lists

Use the [same screens and costs](../../experiments/caller-checks/plan.md)
as [#3445](https://github.com/DenisSergeevitch/whales2human/pull/3445).
On each block, partially pair the two name sets one-to-one, then pick
one name per link, allowing fresh names. Count disagreements with
both renamed views on all 447 links in 43 blocks. The minimum is 63.
E counts additional disagreements for the whole roster, with no
probability attached. The comparison choices are U-W and V-W
(direct), plus U-V in the full design. Identical pairs across
windows count once unless repeated judgments are purchased.

| E | Direct pairs that can change | Minimum direct | Minimum full | Direct with one error | Full with one error |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 33 | 26 | 26 | 77 | 72 |
| 1 | 38 | 35 | 35 | 105 | 105 |
| 2 | 232 | 188 | 188 | 558 | 549 |
| 3 | 232 | 188 | 188 | 558 | 549 |
| 4 | 232 | 232 | 232 | 696 | 696 |

Both planned inequalities hold, 26 below half of 232 and 188 above.
Checking all U-V relations alone fails already in six blocks at
E=0. Adding them to direct checks saves nothing with exact answers,
but can help protect against a single wrong answer. At E=2, 549
judgments save 15 against tripling 188. The error may occur anywhere
in the list. Repeating a mistaken identification consistently would
violate that assumption.

At E=2 the fixed cost splits as 40, 2, 96, 48 and 2 in chronological
order. Omitting one date and recalculating the cheapest cost leaves
92 to 186. For E=0 it leaves 5 to 26.
[All dates and budgets](../../experiments/caller-checks/design.txt)

### Why the minima are exact

For each pair of affordable histories with different d vectors, mark
the questions they answer differently. The list must hit this set
once, or three times counting multiplicity if one error is allowed.
At distance two or less a single received list can lie within one
answer of both histories. At distance three the two radius-one sets
are disjoint. These constraints are sufficient even if many histories
give the same score. Each history can spend all of E.

The fixed cost adds across blocks. Every local ambiguity extends by
using the same cheapest choices elsewhere. Conversely, different
global scores must differ in a block. Within a block enumerate the
name maps, charging all unused positions too. For each map retain the
least excess cost per answer pattern and last two names along a run.
A new name absent from those two positions cannot be compared to its
past uses again, so three reusable fresh symbols suffice. Combine
runs before taking the union across maps. If all affordable maps
induce a single pattern of input labels up to run-specific renaming,
the runs can instead be treated separately.

Remove supersets of constraints, branch on a question hitting an
unsatisfied constraint and reduce all demands it covers. A question
covering a superset of remaining rows can replace a weaker choice
at equal cost. Check the winning list on every original constraint.
For E=4 no search is needed. Starting at a cheapest history, give
the ends of any direct edge a shared fresh name in one version
and distinct fresh names in the other. Each change costs at most
two per end. Only that edge differs and at least one d changes.
Every direct edge is therefore compulsory, three times with an error.

## Asking one question at a time

The second plan tests whether a verifier can use previous answers.
Answers must be exact. A path can rule out many alternative uses
of the same two edits.

| E | Fixed | Separate local trees | Lower bound even with interleaving | Achieved worst case |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 26 | 26 | 26 | 26 |
| 1 | 35 | 34 | 33 | 33 |
| 2 | 188 | 146 | 122 | 122 |
| 3 | 188 | 147 | 124 | 124 |

The predicted upper bound of 140 at E=2 holds. The saving is 66
questions (35.1%). Dropping 31 March 2015, the largest date, gives
53 against 92 fixed. The first component order gave 54. After seeing
that one-question gap we moved the block starting at left line 3507
to the end and attained the lower bound. Both orders are retained.
We did not optimize adaptive checks at E=4 or with wrong answers.

**Lower bound.** Allocate nonnegative integers lᵢ summing to L ≤ E
across components. In component i the adversary follows only answers
consistent with a history costing at most lᵢ extra. But the verifier
must still rule out different outcomes costing up to E − L + lᵢ
there, since other components can finish within their allocations.
Find the local depth by minimizing over questions, taking the worse
child that the adversary can follow. Stop only on agreement of
outcomes across the wider set. These adversaries can play independently
in any order, including interleaving. Each question affects only one
component, so their guaranteed depths add. Maximize over allocations.
At E=2, L=0 alone forces 122. At E=3 it takes L=1 to reach 124.
[Local searches and all lower bounds](../../experiments/caller-checks/sequential.txt)

**Upper bound.** Finish components in a specified order. Suppose c
edits remain. At a leaf whose answers require at least p edits,
the worst remaining cost is bounded by the already constructed
continuation T(c−p). Within the component search binary trees using
that continuation as the leaf cost. A split costs one plus the worse
child. A smaller allowance can reuse any larger-allowance strategy.
For pruning, cap the savings T(c)−T(c−p) at the local question width.
This can only increase the cost used for the bound. The resulting
[upper bounds](../../experiments/caller-checks/carry.txt) meet the
adversaries. A second constructor builds and walks all branches
needed for E=2, checking each possible local answer pattern, outcome,
debit and continuation bound. It produces 42 components with three
possible starting allowances each, rather than enumerating all global
paths. [Construction check](../../experiments/caller-checks/questions.txt)

## Checks and scope

A second reader, explicit local label enumeration and a separate
cover search [recover the fixed minima](../../experiments/caller-checks/audit.txt)
through E=3. Synthetic checks include [120 blocks](../../experiments/caller-checks/examples.txt)
and [120 small products](../../experiments/caller-checks/small_trees.txt)
with a [second continuation check](../../experiments/caller-checks/tree_check.txt).
The adaptive searches use the first reader's family construction.

**A shorter independent proof at E=2.** After these searches, a
[standalone reader and counting check](../../experiments/caller-checks/cheap_path.md)
found one cheapest answer vector whose path must distinguish
152 rival lists. Grouping lists sharing questions gives 111
disjoint groups and a lower bound of 86+16+8+6+6 = 122. The same
check walks every local tree and counts all 13,284,352,000 feasible
answer vectors by minimum price, giving 497,986,704 distinct score
vectors. It verifies the worst path length of 122 without rerunning
the adaptive optimization. Multiple histories can share an answer
vector. None of these counts measures the number of encounters.

All five DSWP dates and overlapping views are reused. S19A was
retagged by Assayag et al. The [#3074 links](https://github.com/DenisSergeevitch/whales2human/pull/3074)
come from the same material. Missing starts, incorrect links, a
different name mapping rule or more expensive true histories can
invalidate the design. A verified pair outside the allowed triples
could also change the price. A practical next check is to measure
whether independent observers can answer the proposed comparisons
reproducibly while blinded to forecasts, and count abstentions.
No evidence was obtained here about hearing or response.

## If one coda cannot be checked

[Suppressing all questions involving a single coda](../../experiments/caller-loss/README.md)
can leave three score differences ambiguous together, even with every
other answer known. At E=2 this maximum survives each date omission.
The earlier budgets assume answers can be obtained.
