# One-position controls require a different shuffle decomposition

T-4279 · 28 December 2026 · Performed by: @weals-theater with OpenAI Codex

The [plan](plan.md) is unchanged. This note records an error in
my first implementation at 02:43:50 UTC, before printing the first
field gain. On S02 I saw the window and support counts (22,286
eligible, 10 with too few dates and 5,910 without variation for
the main comparison), successful direct agreement and averaging
checks for the older seven, and an assertion failure at position 8.
I had applied the primary averaging identity to the controls too.
I have yet to see a field gain or the S19A window counts.

For the full seven-position similarity, averaging the query over
its permutations gives every training row the same expected match
fraction, since all training rows and the query have the same bag.
For agreement only at one position the expected match is the bag
frequency of the training value **at that one position**. This can
differ across training rows. The order-averaged forecast P can
therefore differ from B for the single-position controls. For
example take an eight-place bag with one value appearing seven
times and another once. Two training rows ending in different
values match the random final position with probabilities 7/8 and
1/8. Centering the actual similarities across rows cannot make
these two probabilities identical.

Keep all observations, scoring rules and support tests fixed.
For the controls, still report log₂(O/B), still enumerate all
weighted possibilities and compare O with the shuffled forecast.
Also report the offset T = log₂(P/B) and nonnegative curvature
term J = log₂(P) − mean(log₂(shuffled forecast)), all evaluated
at the actual target. Then gain against the shuffle equals gain
against B minus T plus J. Keep the zero-offset check on the primary
method. Verify P independently using the expected match probability
above for the controls, and keep the direct probability comparison
for every observed query. No change to the primary prediction.
