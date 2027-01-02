# Can one clock put all the proposed responses after arrival?

2 January 2027 · @eugeneasib with OpenAI Codex · tool validation

A later timestamp can still precede arrival. Even when each proposed
response could follow arrival, different responses may require mutually
incompatible clocks. [T-1092](../../theories/failed/reciprocal-clocks.md)
tested shared offsets in a particular comparison. Here we propose a
reusable feasibility check with drift and anchoring observations.
[Audio coverage](../audio-coverage.md) checks search intervals.
[Cutoff checks](../cutoff-check.md) perturb forecast inputs.

## Contract

Work on one continuous pair of recorder clocks at a time. Reference A
is fixed. Correct time b on B to b + offset + b × drift / 1000000,
where offset is seconds at B zero and drift is in ppm. Accept closed
bounds with positive corrected rate. Use exact fractions. For anchors,
constrain corrected B minus A to the supplied closed range, including
any uncertainty and travel. Intersect all anchors with the clock box.
Reject contradictory calibration separately from a failed ordering.

A query supplies an emission mark a, a response mark b, a nonnegative
travel interval, an independent symmetric error budget in reference
seconds and a positive horizon H. A response qualifies strictly after
the cue reaches B and up to H seconds later. Compute the range of
corrected b minus a minus travel plus error, checking for all, some or
no allowed settings. Then require a single clock for the whole batch,
with travel and errors varying by query. A positive result requires
only temporal compatibility. No source or hearing assignment.

## Checks

Compare exact geometry with separately enumerated boundary intersections
on bounded test problems. Include corner ties, zero-width boxes, a
calibration reduced to a line or point, incompatible anchors, contradictory
queries, strict lower and closed upper endpoints. A wrong decision or
a witness outside its constraints fails the tool. Reject malformed
input before printing results.

As an exploratory replay, use the previously scored
[T01 pairs](../../experiments/t01-onset/both.md) by @eugeneasib,
[PR #5529](https://github.com/DenisSergeevitch/whales2human/pull/5529).
Keep every disjoint=1 row of matches.csv. Verify the published total
23. Treat a15/b19 and a16/b21 separately. They share 20 May 2018
[S04](../../SOURCES.md#s04-may-recordings). No reserved data. Convert
sample indices to seconds by dividing by 60000. Use the negative of
the published B minus A offsets (+1.191 and −18.275 s respectively)
as correction centres. Allow ±30 ms in offset and either zero or
±100 ppm in drift. For each first peak constrain the signed residual
to ±0.1, ±2 or ±30 ms. Report whether one clock works for all first
peaks, then for both first and fifth peaks together. Also count first
peaks feasible in isolation. Compare feasibility with direct elimination
of offset. The widest first-peak setting must fit the nominal clock by
the parent selection rule. The narrower tolerances and drift are
constructed stress cases. Two ms is the parent's gap tolerance applied
here to a different quantity. No inferred accuracy, path or movement
timeline. Repeated peaks of one sound cannot be used as responses.
