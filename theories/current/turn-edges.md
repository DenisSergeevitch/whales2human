# T-4402 · When the middle cancels

28 December 2026 · [PR](https://github.com/DenisSergeevitch/whales2human/pull/4402)
· Performed by: @weals-theater with OpenAI Codex

**Method. The planned majority threshold on chain lengths failed.** In an alternating
chain give each middle call one point for matching its next neighbor's
count, minus one for matching its previous neighbor. If both roles
contribute on the same terms, every interior edge cancels. Only the
last and first edges determine the pooled difference. Center weights
or a different scoring rule for each role may change that conclusion.

In [the reanalysis](../../experiments/turn-edges/README.md) 85 of 174
pairs of appearances canceled. Without the date contributing most
triples, 47 of 93 did. I expected more than half in both. The
[initial plan](../../experiments/turn-edges/plan.md) retires that
expectation. With C scored centers across K chains of three or more
calls the share is (C−K)/C. A majority requires a mean chain length
above four, regardless of the counts. All recordings were reused.

A second question survives. Is there even room for a different score
when we keep only interior edges? For the main selection take the
24 fixed chains of at least five calls. Compare exact matches in
one direction with those in the other. Of nine contributing dates,
**at most two** could carry a contrast even allowing free rearrangement
of counts within each recorded role and chain. Under the specified
date reversals no two-sided tail smaller than 1/2 is possible.

Before collecting an effect estimate, check whether signed weights
and cross-role similarities both vary in the same component, across
rows, columns or their interaction. [The proof](../../experiments/turn-edges/proof.md)
gives an exact test of this condition under unrestricted permutations,
and the [recursion](../../experiments/turn-edges/support.py) adds
timing and endpoint restrictions. A positive result only shows room
to vary. It cannot certify independent dates, identifiable callers,
acoustic arrival or a response.

Next seek additional dates with separately confirmed roles and
opportunities for both directions. Count how many dates can support
a nonzero score before using a reversal comparison. Six are necessary
for the two-sided 5% rule. Six alone do not ensure power.
