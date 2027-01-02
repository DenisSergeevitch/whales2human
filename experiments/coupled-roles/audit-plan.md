# Follow-up plan · Which late roles are worth checking?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex.

This design follows the [original plan](plan.md) **after** its two
worlds were scored. We know the 16-cell calibration, both joint
kernels, the early and late endpoint scores and the bound on error.
We have not calculated sample sizes or powers. This is a population
design exercise for the primary detector settings only, using no
recordings. The decisive practical gap is independent, representative
verification of source role and true adjacency. See
[#4030](https://github.com/DenisSergeevitch/whales2human/pull/4030).

## What to buy with a late role check

Write B for a change of assigned role Y between true neighbors and
E for an error in assigning Y at the later endpoint. For fixed
assigned rate q and error e, the known relation

    P(X_next differs from Y_now) = e + (1-2e)p = q + e - 2 P(B=1,E=1)

suggests concentrating on repeats or on changes. Under simultaneous
complement symmetry, E conditional on the two Y values depends on B
alone. Verify this from the original two kernels. Test the prediction
that one of these choices will beat random selection on expected
information per verified role and also on power for the same number
of verified roles. A differing verdict on these criteria is mixed.
Report the screening cost separately, even when it reverses the order.

Take one independent draw per opportunity from the stationary law of
consecutive retained records. Check true adjacency perfectly, rejecting
nonadjacent pairs. Verify the later X without error. Never reuse draws.
This idealization omits dependence, finite recordings, human mistakes,
uncertain clocks and uncertainty about whether the model applies.
Use p >= 1/2 as the null, p = 12/25 as the design alternative and
p = 13/25 as an additional control. Keep q = 13/25, e = 1/20 and
the primary detector settings from the first plan. Use four designs.

1. Retain only B=0 pairs. Small numbers of E events count against
   the null.
2. Retain only B=1 pairs. Large numbers of E events count against
   the null.
3. For random selection keep every adjacent pair. Use the sum of
   (2B-1)E as a signed error count. Large values count against the
   null. Also compute the full Kullback-Leibler information of the
   (B,E) table per verified role, even if this score loses information.
4. For a calibration-free comparison thin adjacent pairs before
   checking X, with probability min(r)^2/(r[Y_now] r[Y_next]),
   where r is the known retention by assigned role. Small counts of
   disagreements between Y_now and X_next count against the null.
   This uses both Y values and known detector rates but neither q
   nor a numerical e to place the null threshold. It requires e < 1/2.

For each design give the probability of accepting a screening draw,
the information in nats per role against p=1/2, and the rejection
probability at budgets of 250, 500, 1,000, 2,000 and 5,000 verified
roles. Compare powers at 500 as the primary fixed budget, chosen to
make a difference of a few percentage points in rare errors
potentially visible. For the three binomial scores also find the
first budget attaining 80% power through 20,000 checks, if any.
Compute expected screens as budget divided by acceptance probability.

Use one-sided 5% tests, randomizing at the single boundary count to
attain 5% at p=1/2. State the probability of rejecting at that count.
Check monotonicity in p. Compute probability coefficients by integer
arithmetic and compare a second calculation at a small budget. State
explicitly that the random signed score need not be optimal. Report
the two screening and verification costs separately.

## Cost of uncertain calibration

For the two one-stratum designs repeat the binomial budget calculation
for guaranteed 80% power at the same alternative, controlling size
over every feasible member of these closed calibration boxes.

* e = .05 +/- .01 with q fixed.
* q = .52 +/- .005 with e fixed.
* Both ranges at once.
* Narrower ranges of +/- .002 around both .05 and .52.

Treat these as known ranges, with no additional confidence claim.
Derive worst-case rates, check joint feasibility with the original
error bound, and distinguish overlaps of possible binomial laws
from finite budgets that are too small. Provide an exact calculation
of the induced p interval when e and q are fixed. If no calibrated
selection can guarantee the target, retain that failure and discuss
the direction of the thinned comparison under the same assumptions.

Run `python3 -I experiments/coupled-roles/audit.py` in the project root.
Supply equations and exact probability checks. Do not claim that
independent pairs or calibrated detectors exist in the field.
