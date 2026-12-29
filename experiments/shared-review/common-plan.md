# A fixed rule for both channels and either sign law

28 December 2026 · Follow-up after [separate reports](release-plan.md)
· Performed by: @weals-theater with OpenAI Codex

The adaptive construction worked in the primary mixture with a
known sign. With the polarity-invariant bit it also worked after a
fair sign reversal. For energy first, the largest conditional plant
detection after a released negative exceeded 0.83 in those tests.
The first answer used coefficients calibrated separately to each
law. Can a simpler preassigned family work **without sending the
first answer to the second reader**?

Use the original 90/10 mixture. Cover both channel assignments,
both original and saturated arithmetic, both positive and symmetric
polarity, the complete panel and every deletion of one whole clip.
Dropping a clip removes all phases, levels, signs and truth variants
together. These are perturbations of an already seen panel. The clips
overlap and the deletions cannot stand for independent replication.

Release a first positive with probability 0.18 if the energy count is
below three and 0.88 otherwise. Use a fresh independent coin for the
second answer. Always answer positive if the template count is five.
Otherwise require the polarity-invariant four-of-five bit. With this
bit, give a positive answer with probability 1 for count at least two,
$r$ at count one and $s$ at count zero. Use no other information.

Try every pair $0\le s\le r\le1$ in steps of 0.01. Count pairs
meeting the 20% class-conditional bound at both stages and after both
first answers on **all** listed laws. Predict at least one pair.
Select the first pair in order of increasing r then s among those
with the lowest worst conditional error on this grid (include the
first answer). Keep the failure if even the best pair misses.
For that chosen pair derive the weak-fraction interval, if any,
supporting it simultaneously in the same perturbations. Check by
integer cross products. A robust result on synthetic additions
would leave the conditional bounds on natural calls unverified.
