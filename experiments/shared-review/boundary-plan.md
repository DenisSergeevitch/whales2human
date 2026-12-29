# How sharp is the failure, and can one more bit change it?

28 December 2026 · Follow-up to [the initial plan](plan.md)
· Performed by: @weals-theater with OpenAI Codex

The primary result is already known. In the 90/10 mixture the
two individual miss probabilities are 0.106393 and 0.068993.
After an energy miss the template misses with probability 0.643509.
From the pair of counts the best probability of two negatives
under sham, constraining their probability on plants to at most
0.04, is 0.634208. This falls just short of the required 0.64.
No single level with both good individual decisions gave this same
joint obstruction. The score definitions and insertion sizes above
will not change. No signed bit has yet been evaluated.

## Boundary

With unsaturated sums, energy on channel 0 and template on 1, vary
the weak-plant fraction over the **entire** closed interval [0,1].
Keep the two original strengths. For the conditional target 1/5,
find all fractions giving joint feasibility, using exact arithmetic.
Report the fraction range for which the two fixed decisions pass
marginally but the joint criterion fails. For the original mixture,
bracket the smallest feasible error to within one millionth, with
access to both counts. Repeat the boundary analysis with channels
exchanged. This is post hoc sensitivity on the same finite law.

## What was discarded

The original template count uses absolute correlations. Keep one
more bit on its channel. Set it if **at least three of the five
signed dot products are strictly positive**, including those below
the original magnitude threshold. The sign of the synthetic template
is known. I predict that this one bit restores the joint feasibility
criterion at 20% for the original unsaturated mixture. Failure to
reach both required probabilities defeats the prediction. Keep
the original counts unaltered and report them too.

As a challenge, also assign a common sign to the five planted pulses
on both channels by an independent fair coin. Recompute the same
two representations on the resulting exact finite mixture.
A common sign reversal is a stress case for a known template,
without a claim about natural propagation. Repeat with the channels
exchanged. Check the unaltered count margins against the first run.

The joint calculation may let the first reviewer inspect the second
score. For a more restrictive comparison keep the actual fixed first
decision. After *each* answer allow arbitrary randomized use of the
other channel's score, including the sign bit if retained on that
channel. Test whether each conditional error can be at most 20%.
Check both fixed orders, keeping the fixed template decision based
on the count alone when it comes first. The second reviewer sees
the first answer only, plus its own score. A feasible oracle on a
known finite table need not predict another recording.
