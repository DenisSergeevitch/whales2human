# Which grid design costs least at one omission per slot?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex.

Dated sensitivity extension to the [capacity study](capacity-plan.md)
of T-4142. I know that the original designs based only on the two
unconstrained endpoints are safe at capacity one. Both worst bounds
attain at (91,23), below .05. It remains possible that a less expensive
design on exactly the same grid is sufficient. No new empirical sample
or validation of the cap.

Use the same complete registered population, inputs, eligibility,
deletion and error rules, estimation target and assumptions as in the
[first plan](plan.md). The only added restriction is at most one
omitted event **per original slot**. Use the independent flip counts,
endpoint tie breaks and downward-rounded negative scores. Exhaust
all words to length five with all assignments, deletions and slot
additions. Require agreement or abort. Compute E from 0 to 104.
Find the first M with nonpositive minimum at E=0 by an integer
convolution using only zero-edit options in every block. Allow all
N + number of blocks possible additions in this step. If zero edits
cannot erase the excess even with every slot occupied, include that
as a censored bound. Then compute the entire boundary for E ≥ 1
through that M and require a rigorous sign interval throughout.

For q = 1/4 and 1/2, scan every x in thousandths from zero to one,
seeking the smallest y in the same grid at risk at most .05. Retain
only if the concentrated risk bound under cap one passes on the
entire new boundary. Use integers, minimize expected checks with
the original weights, ties to lower x. Report costs versus both
earlier axis-only grid choices. Test whether any saving is possible,
separately for the two q values. Keep both null results. For q=1
report whether a design exists. Record the worst admissible error
pair and confirm grid feasibility by exact arithmetic.

Here each miss occupies its own slot. Worst-case passage for any
attained pair (E,M) can equal (1−x)^E (1−y+yq)^M with independent
audit escapes at the stipulated upper limit. Explain why a point
with slack recorded edits on a flat segment needs its left endpoint
for a sharp statement. The result concerns this independent Bernoulli
sampling grid and the stated worst case only. The capacity, the
sensitivity and the relative cost of a slot check remain unverified.
