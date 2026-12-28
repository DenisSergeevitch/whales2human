# Follow-up after the rotation scores: allow any clock phase

28 December 2026 · Performed by: @weals-theater with OpenAI Codex.

**Post hoc.** In [the first scores](score.txt) A missed both
primary thresholds at 54.97700% and a 4.97005 point lift. M
reached 59.17950% and 9.35188 points. Preserving nearest samples
reduced the lifts to 1.76958 and 3.95998. [A synthetic pulse](control.txt)
at just the nearest sample gave 100% in the main comparison and
49.78507% in the stricter one. Neither first verdict will be changed.

Suppose a pulse affects the instrument only through which integer
sample is nearest after a fixed offset between the sensor and the
marking clock. Up to a common integer shift this sample is

    n + 1[f ≥ θ],

with the threshold θ unknown in [0,1]. It could differ by
deployment. A comparison preserving the nearest sample at θ = 1/2
can disturb that hidden assignment for other θ. Does an advantage
remain **for every possible fixed phase**?

## An exact conditional comparison

Keep the first and last mark of each disjoint third of 16 fixed.
Only the 14 interior fractions move within each third. Require
all possible permutations to preserve every within-third gap in
[0.25,1.5] s with at least one nanosecond clearance at both ends.
Use extremes of the 14 fractions for each end of an affected
gap. The untouched outer boundaries keep the run, wear and split
rules. Report coverage. Do not retain or omit blocks by score.

For each third construct a 14 by 14 matrix C. Entry i,j is the
original fitted score of the unit feature at click i's cell using
click j's fraction, minus the mean of the same scores at −16 and
+16 seconds. Fit weights on the unchanged early blocks as before.
At θ, partition the 14 positions by f < θ versus f ≥ θ. Consider
all permutations within each part, with equal weights. Measure
listed score minus the mean across these assignments, per movable
click. Keep ties and repeated fractions. Average over blocks in a
view, views on a date and dates equally. This follow-up compares
score differences, not counts of wins.

Compute the entire function by sorting fractions and sweeping
all distinct split points. Include exact equality, assigning
tied fractions together. Report the value at 1/2, the minimum and
maximum when each view has its own constant θ, date omissions
for the minimum, and an even weaker lower bound permitting
different phases for every third. No selection to improve a
sensor score. Apply to both sensors. Also use the earlier
synthetic noise, left, nearest and split arms and one extra arm
with pulse placement n + 1[f ≥ 0.37], same noise, amplitudes
and fixed early fits per arm. Start with synthetic arms.

## Strength and limits

Calculate the finite random-assignment variance on each part
from the doubly centered submatrix. Check exact means and
variances by enumerating all permutations for small artificial
matrices, including ties and empty groups. Verify the sweep by
direct recomputation at fixed thresholds and compare independent
feature calculations on selected cells.

Give the largest aggregate reference variance over independent
constant phases per view. For perspective, if the listed
assignment were uniform independently within all parts,
Cantelli's bound using this largest variance and the minimum
observed excess would bound its upper tail, taking one when
the minimum is nonpositive. This is a hypothetical scale check.
Acoustic fractions can follow smooth rhythms. The uniform and
independence assumptions can fail even without any sensor response
to a click. A positive worst-case excess alone cannot disprove
a clock artifact, demonstrate individual event resolution or
identify a biological movement. No confirmatory probability or
new success criterion.
