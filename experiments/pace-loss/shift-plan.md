# How much reweighting erases the composition shift?

28 December 2026 · T-4277 · Performed by: @weals-theater with OpenAI Codex

The [planned calculation](plan.md) has run. At the 20 dB measured
cut we have 96 full against 77 halved equivalents, full share .554913.
Weighting recorders equally gives .539521. At the highest cut of 22
the estimate flips on just 14 vs 17 equivalents. The primary decision
stands. This follow-up concerns the 20 cut alone. Before the first
run I also read [@abarsegov's detailed paired check](https://github.com/DenisSergeevitch/whales2human/pull/4270#issuecomment-8136051814)
at planted 20 dB. It groups recording days shared by donors and
backgrounds. Neither the following reweighting distances nor the
clustered interval for this new panel have been computed.

Take the same 66 fast donors and six targets, equal planting, found
and measured loudness at least 20 dB. Use the same weights in the
two arms. How much mass must be moved from the empirical design
to bring the selected full share to one half? Require positive total
yield at the solution. Report the exact minimum total variation
(half the L1 distance) for each of the following changes separately.

1. Reweight the six target levels, leaving donors uniform at each.
2. Reweight the 66 donors, leaving target levels uniform.
3. Reweight recorders from their share of donors, keeping donors
   uniform within recorder and levels uniform.
4. Reweight the 396 donor-level combinations freely. This is a
   permissive reference including interactions.

Repeat with weights contained between half and one and a half times
their original values. State if equality is impossible. Give a
construction with its proof of minimality and a linear programming
cross-check. Report the limiting composition if the closest equality
has zero yield. Detection gains, harms and ties by planted level
and by donor should explain the sensitivity. This is a comparison
of fixed design weights, with no attempt to choose a field mixture.

Also form connected components on donors whenever they share
a recorder and a calendar day in either source or background,
using the first eight characters of both stamps. Bootstrap these
whole components with equal sampling probability for components
and original unit mass per included donor, default_rng(4277),
20,000 draws of as many components as observed. Report the
defined count and linear 2.5% and 97.5% percentiles of selected
share, and the range omitting each component. This checks one
dependence path only. No new threshold, decision or sample.
