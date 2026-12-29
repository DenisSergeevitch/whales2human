# Can separate readers use the spare error budget?

28 December 2026 · Follow-up after [the boundary check](boundary-plan.md)
· Performed by: @weals-theater with OpenAI Codex

The primary count pair failed even with pooled access. The positive
sign bit allowed a pooled solution with fixed polarity. However,
after the fixed negative energy decision the largest conditional
plant detection at 20% conditional false alarm was only 0.618297.
The pooled sign result also failed after randomizing polarity.
I have not yet tried the following changes.

## Releasing one binary answer

Fix the two original counts and template sign variant. Test a new
first-stage **randomized reporting rule** on the finite replay only.
It keeps raw scores intact. Let the original first binary decision
have positive probabilities $f,g$ on shams and plants. If its two
errors are at most $e=1/5$, set $b=(1-2e)/(g-f)$ and $a=e-bf$.
Given raw decision $x$, report a first positive with probability
$a+bx$ using private randomness. This spends the available error
budget symmetrically in both classes. The purpose is to make the
first negative answer less selective for unusually hard trials.
Do not infer that this improves individual decisions.

The second reader sees the **released answer only** plus the second
score. Test arbitrary randomized rules conditional on each released
answer, with the same 20% bound separately for each truth and reached
answer. The second reader gets no knowledge of the first raw
decision, randomizer or truth. I predict feasibility for energy
first, the sign bit on the template score, fixed positive polarity,
the primary channel order and 90/10 mixture. A single conditional
failure defeats that prediction. Compare both fixed orders, swapped
channels, both polarities and the two counts alone. A failure of
this particular rule leaves other sequential designs open.

## A sign-invariant bit

Under a common unknown sign, replace the majority-positive bit by
a bit for **at least four of the five signed products strictly on
the same side of zero**. This rule treats reversed waveforms
symmetrically. Try it for both polarities and channel assignments.
Report pooled feasibility and the same two sequential comparisons
with either unchanged or randomized first answer. Keep the template
first decision based solely on its count if first. I predict that
this bit is enough for the **pooled** primary-channel check with
randomized polarity. No claim is made for independent truth or
generalization to new sound. Answer histories containing access to
the raw score would define a different and stronger requirement.
