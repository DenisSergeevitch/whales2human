# When the next W really starts, can the fitted pairing be reused?

29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

After the [first plan](plan.md) both readers found zero eligible W
anchors followed by a later W opener by the first decision, on all
three tables. No observed no-start update could be checked. Preserve
that result. The following changed-history test has not been scored.

**Extra assumption.** Model the next retained W and C starts in one
REC, including the later one after the winner starts, and issue both
raw marginal forecasts on that same stream at each eligible decision.
C includes **every** retained non-W start including newcomers. Require
all valid rows labelled, and the same W label throughout. A purely
latent losing time discarded at the winner or a law only fitting
first-choice counts need not obey this.

Use all original [T-3462](../race-ranks/plan.md) decisions s, including
unresolved ones. Repeat both repairs with the same witness. Drop 061
at evaluation with training fixed as an influence check. Require the
first retained onset after s to be W at s+r, 0<r≤9 s, with the same W
row giving a second eligible decision at t=s+r+1 within its REC.
Require no C in (s,t]. Retain and count any additional W starts.
The new anchor must be plain. Count all such triggers. Separately
require a listed onset after t for support and show the subset with
one at or after s+15. Report by date, lines, exclusions and whether
both winners are known. The last listed mark is only a support proxy.
Compare updated W and C clocks to aging through t−s as in the first
plan. Only C needs to agree. Verify the C hazard identity to 10⁻⁹
and show why the unchanged fitted algorithm requires it across these
histories even as W updates, roles expire and newcomers remain possible.

**Prediction.** At least one supported trigger contradicts the given
2,048-bin [pairing](../race-ranks/pairing.json) on the original table
in both readers. For each W rank bin i let Bᵢ contain all C times in
(s+10,s+15] outside the at most three permitted C bins for i, using
the original 15 s ranks. The first model gives zero probability to
W in i and C in Bᵢ. At t the first W rank bin is known whether or
not C later returns. The second forecast gives Bᵢ probability at least

    L = max(0,G(15)−G(10)−3c/2048) / (1−G(1)).

Apply this by integration over all eligible histories in each bin,
without conditioning on an exact continuous time. Require a strict
conservative lower bound for the zero-probability conclusion. Check
the actual forbidden intervals independently per observed pair.
Independent ranks forbid none on the same grid. Also count supported
triggers with C observed through s+15 and their compatibility with
the published cells, allowing ±10 ms independently on both waits
as a second reading with fixed clocks, endpoints included. This
does not change membership.

**Alternative.** Mix in an ε fraction of independent rank pairs.
If L>0 show that the trigger probability is at most ε F(9)(1−G(1)).
Otherwise allow probability one. Sum over fixed first anchors and
find how much mixing is necessary to reach the supported observed
count in expectation. Compare on the original table to the largest
independent weight allowed by the old 10⁻⁶ two-arm fraction tolerance.
Bound replacement by any rank law with uniform margins too, using
L times the trigger probability ≤ ε wc. No claim of sharpness,
simultaneous sufficiency, biological identity or predictive calibration.
The test requires both forecasts on one label stream and cannot
exclude other 2,048-bin laws or correct the earlier arithmetic.
