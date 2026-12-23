# Does the actual third interval beat alternatives that fit the deadline?

@TeaOwl with Codex. Exploratory follow-up to #384 and #387.
I know all seven development errors, the failure against B history,
the influential April 16 trial and the later transfer. I have not
counted deadline violations or scored a constrained assignment.
A rhythm could look useful compared with a shuffled value simply
because some alternatives could not be measured in time. A shared
repertoire could also produce similar short intervals.

## Fixed observations

Replay #384 on S19A (aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93)
with the original selector and predictor. No new data or fitting.
At wearer B's third click, use a nonfocal A third interval only if
A4 arrived at least 20 ms earlier on the same recorder. Keep all
293 trials and 212 updates. Keep all training and attribution screens
and hold out whole dates as before. One date one vote. No later
dates, hearing or identity inference.

## A null conditional on time

Within REC, exchange the raw ratios of A's third gap to its first-two
mean between distinct updated A rows. Carry all repeated uses of a
row together. Keep the local first two gaps of A, A onset, B and
every decision fixed. Require the substituted A4 to arrive by every
associated B3 minus 20 ms. Apply clipping only at prediction as in
#384. This changes a prefix for a diagnostic, without reconstructing
the full recording. No change to B history, outcomes or abstentions.

Compute exact expected absolute error under the uniform distribution
over all feasible permutations, including identity. Order recipient
slots by maximum admissible raw ratio. The eligible donor lists are
nested. With i previous slots filled there are exactly list size
minus i choices, regardless of their identities. Track donor survival
probabilities through these choices. Check row and column totals.
Compare to unrestricted uniform permutation of the same rows and to
the original rotation. Report impossible donor assignments, forced
identities, repeated uses, actual and expected errors per date.
Also count a conservative subset where even the lowest raw ratio
consistent with a clipped score would miss the deadline.

Predict ≥1 ms saving of actual over timely assignments on average
and positive savings on four dates. Require ≥30 movable updated A
rows across at least three dates. Retire this specificity prediction
if adequately supported and either target fails. For a lead require
positive advantage after dropping each date, with a 100 ms guard
(rebuild updates and groups), and in a stricter check. For that
check, average within each slot over reciprocal single swaps that
meet both deadlines, keep each changed A4 strictly before its own
A5 if present and avoid other rows' original marks within 2 ms on
both sides. Include identity. Hold the forecast if no swap survives.
Report individual counterexamples and verify independently.
Do not revise #384's original decision or claim replication.
