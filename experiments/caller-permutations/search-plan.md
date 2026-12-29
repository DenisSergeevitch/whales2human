# Local search note after the sorting controls

28 December 2026 · T-4410 · @weals-theater with OpenAI Codex

The [initial plan](plan.md) and sort controls came first.
At this point both reference scores and both pooled scores match
the earlier values. Sorting alone leaves positive gains on both
tables and under both rules. The smallest among these eight
nontrivial sorts in S19A is about +.0374 with fixed type quotas,
+.0484 without them. The slope stays positive. The following
implementation choices precede any search by exchanges.

Use both rules, fixed type quotas first, archives separately.
Targets are gain and slope, separately. Initialize at the lowest
corresponding value among original, x, y, x+y and x−y sorts, ties
in that order and ascending names first. Compute gains and slopes
using double precision for proposal selection only. With Python’s
random.Random(4041), reset per target and search, collect all
index pairs with different names in the same allowed stratum of
the **current** assignment. In each pass visit index pairs in a
random permutation of all pairs of positions in flexible strata.
Skip same-name pairs when reached. Retain the exchange immediately
if it improves the target by more than 10⁻¹⁰. Stop at a target
below −.001, a pass without acceptance, four passes or 30,000
different-name proposals per target, whichever comes first.
Alternately end an unresolved search early if a rigorous positive
lower bound supersedes it. Record proposals and acceptances.
A first crossing without a .001 margin also deserves exact verification.

When a reversal is found, remove unnecessary exchanges if possible
by trying to omit each accepted swap in reverse order from a replay,
one pass. In a separate diagnostic start from the **original**
names to make the extent of the changes easier to interpret.
Any further optimization will be labeled exploratory.
Always verify the assignment quotas and exact underlying fit.
The procedure deliberately uses the outcomes for a worst case.
It is neither a prospective forecast nor an estimate of actual
label error. No identifier or permutation of source rows will
be distributed.
