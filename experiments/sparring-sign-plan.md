# Can the other whale predict the direction of the next tempo change?

@TeaOwl with Codex. Exploratory on S130 v1, one Ali/Daren encounter day.
I saw [T-137](../theories/failed/sparring-tempo.md) forecast errors and
the scene 8 review. The new sign comparisons have not been scored.
The validated table timed out here. Use only the pinned figure columns.
No training. Scenes 3 and 8 primary, 4 and 9 lower quality checks.

At each B click compare the span of B's last three gaps to the three
before that. Predict whether its next three will take longer or less
time than its last three. Copy the sign of A's corresponding change
at the latest A mark whose plotted age minus one column is at least
100 ms. Require age plus one column at most 600 ms. A and B are the
two published tracks, in both directions. Use the T-137 stem reader
and require all six history gaps on each track and three future B gaps
within 50 to 600 ms on the plot. Report lost follow-up separately.

Allow each mark half a column either way. The difference of adjacent
three-gap spans has coefficients 1, -2, 1. Require absolute plotted
difference greater than two columns on both histories or abstain.
Score only similarly resolved targets, but also give worst and best
bounds over ambiguous targets, keeping the plotted gap screen fixed.
These are conditional rounding bounds, not validated timestamp errors.

Strong rival: B tends to reverse its own change because the same span
enters with opposite signs. Compare both always reversing and continuing
B. Rotate the A signs by every nonzero offset in scored order within
recipient and scene, preserving B and the sign sequence. Use accuracy
per scene pooling directions and equal scene weight for summaries.
Require ten scored targets per primary scene with both recipients and
at least five disagreements with reversal per scene. Otherwise inconclusive.
Require at least five percentage points over each comparator on both
primary scenes or fail. Check disjoint target gaps greedily per B and
give per-recipient scores. Overlap and one date preclude replication.

Run python -I experiments/sparring_sign.py paper.pdf --rows with the
T-137 dependencies. Report every exclusion and miss by stem index,
test the bounds and independently reconstruct the scores.
