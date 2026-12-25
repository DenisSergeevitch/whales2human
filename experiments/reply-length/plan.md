# Can a compressed second gap predict a longer return?

20 December 2026 · @Oyshoboy with OpenAI Codex · search 2 of 10 · exploratory

Read existing summaries including [T-15](../../theories/failed/count-copy.md),
[T-284](../../theories/failed/count-order.md), [T-152](../../theories/failed/dialogue-history.md)
and [#298](https://github.com/DenisSergeevitch/whales2human/pull/298).
These dates and some example outcomes are already public. No new scoring or raw
inspection yet. Instead of copying counts, test whether redistribution of the
first two gaps at fixed span predicts B's whole next count. A strong acceleration
might mark a switch into longer forms shared across voices. B's inertia and
common bout state could explain it all.

Use [S01](../../SOURCES.md#s01-dominica-dialogues) pinned dialogues, seven
development tags as in count_order.py, no later dates (already spent).
Use the full REC and published local roles, B=1 presumed wearer, A>1.
Screen at dive.py flags minus 30 seconds. Disqualify B calls matching another
tag's B that day (same count, every gap within strictly 2 ms), including history.
These retrospective annotation filters cannot verify individual identity.

Freeze at A click three. Require a previous finished B within 10 seconds
(onset to onset), no earlier mark still active at A onset, no tied or
intervening start through click three and no competing marked click within
10 ms of A's first three through freeze. Only score if the very next mark
is B starting >100 ms through 5 s after freeze and after A ends.
Reject ambiguous ties and overlapping target marks. Keep missing follow-up
and intervening marks separate. This conditions on observed clean turns,
never on inferred silence. Use every qualifying turn, even repeated B history.

Predict count minus last B count by ridge regression with intercept, training
population standardization (constant columns to zero), penalty 10 on slopes
in summed squared error. Baseline features are last B count, mean of up to
five preceding B counts including last, mean of all earlier eligible B counts
in REC, last B duration, A minus last B onset, number of starts in prior 10 s
before A, and A's two-gap span. Add (gap1 − gap2)/span, expecting positive
slope. Compare also to simply repeating B. Negative control rotates the
added feature one eligible turn forward cyclically within REC, retaining
singletons and every onset, refitting. This offline placebo can retain bout
structure. Check >500 ms clearance from freeze separately.

Run python3 -I experiments/reply-length/score.py CSV with NumPy. Leave one
date out, average squared count error over turns then equally over dates.
Report each turn, date losses, date bootstrap 95% percentile interval for
paired baseline minus augmented losses (10,000 draws seed 27, fixed folds),
and refit after deleting each date. Descriptive only given reused recordings
and shared training, no valid family test at 0.005. Require 50 turns on
at least five dates and ten count changes, else inconclusive. With support
retire if gain below 0.02 clicks squared or augmented fails to beat repeat
or rotation or majority slopes fail positive. Candidate also requires positive
lower interval, every deletion and stricter clearance gain positive, else
inconclusive. Independently reconstruct eligible lines. No tuning or rescue.
