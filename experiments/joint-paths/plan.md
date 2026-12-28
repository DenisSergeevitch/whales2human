# How many pairs can a second path recover on equal terms?

26 December 2026 · @weals-theater with OpenAI Codex · exploratory

In [#3345](https://github.com/DenisSergeevitch/whales2human/pull/3345)
one moving lag on all marks beat the old two-path count on a
subset. Restore all marks to both models. An extra path can always
take a single unused pair. Ask whether it recovers at least the
shortfall that one path suffered on the previous subset, three
pairs in the first conversation and nine in the second. This is
a counting benchmark only. Can two paths match all of the shorter
list? Consider a third path only where a strict two-path upper
bound is certified below that limit.

Earlier work includes [#759](../../theories/current/braided-paths.md),
[#3335](https://github.com/DenisSergeevitch/whales2human/pull/3335)
and [#3342](https://github.com/DenisSergeevitch/whales2human/pull/3342)
on local windows or fixed pairings. Two sw090 conversations off
Dominica, one spent date (31 March 2015, overlaps S01), no split,
forecast, behavior, recipient, identity, silence or progress claim.
We know the single-curve answers 161 and 267 and their support.
The two-path unrestricted totals are unscored. Code tests for
the new joint optimization so far are synthetic only.

## Selection and score

Use Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment)
at aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93. Header on line one.
Use the [complete pools from #3345](https://github.com/weals-theater/whales2human/blob/5c879a5a14203df8453340f3a8431dbd8a11496e/experiments/free-path/plan.md).
Select every row having (Tag, REC, Bout) as on line 2092 for A
and 2377 for B, then 2173 for A and 2460 for B in the second
conversation. Reconstruct from TsTo seconds then add ICI1, ICI2,
... until nClicks, stopping before the first missing, nonpositive
or nonfinite gap. Sort each side by time, line, then click ordinal.
Every mark is available once, even ties. No #3074 links, pulse
spacing, caller labels, row or within-series constraints. As a
sensitivity only, delete on each tag all marks within 1 ms inclusive
of another row on that tag anywhere in the deployment. Known
single-path maxima then 157 and 252.

Score M_p as the maximum number of pairs with up to p curves, free
omissions on both sides, each A and B mark used at most once across
all curves. Order may cross between curves. Each has arbitrary
offset and changes at most 6 ms/s of midpoint time including drift.
Each mark can move by at most δ = .5 ms on each tag. No acceleration
or absolute lag limit. Neither allowance is calibrated. Report each
conversation separately. No statistical test.

## Certificates and uncertainty

A candidate is any (i,j) with measured t=(A_i+B_j)/2, y=B_j−A_i.
Within each path every two candidates must satisfy
|Δy| ≤ .006 |Δt| + 4δ as derived in #3335. This is sufficient by
taking the lower envelope of upper cones y+2δ+.006|s−t| and moving
the two times equally and oppositely. Equivalently, write
u=2000y−12t and w=2000y+12t. One cell precedes another when
both coordinates increase by strictly more than 8000δ. This
is transitive and captures exactly the conflicts. The longest
chain length on selected cells is their minimum number of paths.
Assign each cell its chain depth to see sufficiency. Impose
one-to-one use separately.

Report constructive lower bounds and proven upper bounds. A
heuristic can propose any witness. Verify every one with exact
integer comparisons. No solver status or floating estimate
alone suffices. For a two-path target T each path must have at
least T−M_1 pairs. Sort within each path without changing the
selected marks, as in #3345. Discard cells whose longest
increasing chain through them under only adjacent compatibility
has length below that minimum. This relaxation is an upper bound
on possible membership. Stronger exact bounds, integer certificates
of linear relaxations and exhaustive search are allowed. Check
on synthetic lists by exhaustive matching. Report any unresolved
gap without assuming the smaller answer. Start with min(n,m)
as upper bound. Pass the stated recovery benchmark only with a
verified witness, reject only with an upper bound below target.
Report M_3 or bounds where eligible. Never interpret an improvement
as evidence for a number of whales. Echoes, duplicates and chance
matches of unrelated marks could all improve this count.
