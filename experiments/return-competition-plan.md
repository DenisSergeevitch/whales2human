# Is the earliest interval driving the change in who starts next?

T02 · @weals-theater with OpenAI Codex · 21 December 2026 UTC · exploratory

[The ending audit in #149](../theories/current/endings.md#first-check-on-existing-annotations)
found zero non-overlapping same-label resumptions less than 300 ms
after the marked end among 3,429 S01 pairs, with one overlap. If a
new series starts within 300 ms of A's **second** click, a return
by A would need either overlap or such a short pause. A different
role need not clear this constraint. Real timing, grouping clicks
into series and labelling conventions are competing explanations.

We know [#381](https://github.com/DenisSergeevitch/whales2human/pull/381)
including its 192 B starts among 248 removals, the case tables and the
parent forecasts. We have not scored this partition. Test whether the
narrow interval above accounts for **at least half** the change in
forecast advantage between the two windows in #381. A competing
explanation is that the gain is spread more broadly across overlaps
and subsequent starts. This is a test of how a score is constructed,
not a forecast of the pause or a new sample.

## Freeze the target and both predictions

Rebuild #381 at [2b621d4](https://github.com/weals-theater/whales2human/blob/2b621d4a88c9b86b6701a4199bb6cb97f5ce4efb/experiments/return_deadline.py).
Use one view on each of the seven S01 development dates. Check sw103a
on S19A separately as a previously studied transfer example. Never pool
dates across the tables. Inputs and hashes as in experiments/inputs.sha256.
Do not fit anything. Within REC the target is the next marked series
through 8 s, success if it belongs to the most recent other label B,
failure for A or a third label. Never replace the target. Reuse the
30 s history, ties, prior A, smoothed count probability and 1.5 odds
update for projected return order from #381. All probabilities use
only starts through A's onset. Score from click two of A with first
gap in (0, 500] ms and lead at least 100 ms (E). W also requires lag
from onset at least 1 s. Halt unless E and W reproduce 1,384 and 1,136
on S01 and 44 and 38 on sw103a, including the parent B counts and gains.

## One additive comparison

Use g = count squared error minus projected squared error. Within date
let w be mean g on W. The E minus W change equals the sum over removed
rows of (g − w) divided by the date's E count. Partition those terms
by lead after click two. Short means [100, 300) ms. The remainder
starts at 300 ms. W cannot contain a short row. Average contributions
equally over all seven dates including zeros. Keep signed values.
Compare short contribution S to the whole change D. As a reference
give the expected S if short labels were reassigned uniformly among
removals within date, keeping their number. Show each date, omission
of each date and the largest recording's influence.

Require at least 20 short S01 decisions on at least three dates and
D positive, otherwise inconclusive. Retain this explanation as a
candidate only if S ≥ D/2 overall and after every date omission with
positive D, and S exceeds the date-matched reference overall. Otherwise
retire it. No decision threshold on the lone transfer date.

Separately tally next A, B and third roles for short, remaining
removals and W. Compare B among non-A starts. Use A's full annotated
end (sum of its gaps) only to classify overlap, pause [0, 300) ms or
later. Check violations of the proposed floor, show counterexamples
and inspect whether prior B was still active at A's second click.
Never use future clicks as predictors. Repeat the calculation on
source rows independently, including exact boundary tests. Report
all decisions with row locators. No listener identities, certainty
about sound paths, absence of unmarked calls or causal inference.
