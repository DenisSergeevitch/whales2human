# Follow-up on assignment and timing margins

28 December 2026 · T-4411 · Performed by: @weals-theater with OpenAI Codex

**Exploratory extension after the [primary panel](plan.md).** I know
the main counts and all six variants. There are 6,360 eligible
triples, 36 requiring three sources on two dates and six where the
separate possible replies did not join. None satisfy both tests.
Removing the possible image delay gives one on a single date.
Allowing two arbitrary marks per row leaves no exclusions. These
outcomes stand. This extension has no new biological prediction.
No further panel counts have been computed.

## Which constraint matters?

On the 36, test a simpler, clock-free reason two sources cannot
suffice. Any two rows must have at least two correct receivers
in common. Let g be the nominal travel time between such a receiver's
positions for the two marks, and use the original intervals L,U.
In a given order, elapsed emission time t≥0 requires

    L_later−U_earlier−g ≤ (1+v/c)t,
    U_later−L_earlier+g ≥ (1−v/c)t.

For each pair of rows, order and choice of two common stations,
derive the least extra per-mark tolerance ε≥0 added to each side
of every interval that makes both stations possible. Keep everything
else unchanged. This gives a lower bound for fitting two sources.
Check the full assignment at this boundary. If the bound is not
attained, say so and bracket the exact boundary using bisection
to 1 µs or tighter. Report extremes across the 36 and count
how many still require three sources at +1 and +2 ms per side.

On the six incompatible relays without the three-source requirement,
count how many fail because (a) no common omission set permits the
two links even separately, (b) some set works but the permissible
offsets never intersect or (c) common offsets exist but the full
chain does not fit. For (b) and (c) use the union of individual
clock graphs without the two-edge implication. Find the least
extra tolerance above to fit each full relay, analytically from
the worst ratio of negative weight to twice cycle length, then
minimized over all permitted omission sets. Check the boundary
and just below it. Count how many of the six allow a joint relay
in any of the other five orders.

## If one can change the matching itself

The [#4242 reassignment test](https://github.com/weals-theater/whales2human/blob/9157a924f53098d6cd32c35224104c5c957e404e/experiments/buoy-order/assignment-plan.md)
uses two rows and physical bearings with possible duplicate paths.
Here keep one arrival per proposed pulse per receiver. Allow
**any bijection** between the three local marks and three pulses
independently at each receiver. Carry each mark's nominal position
and error interval with it. An arbitrary wrong mark may still be
omitted in the original omission scenario. No claim about two paths
of the very same pulse at one receiver under the same row label.

A proposed argument for exact arrival times is already known.
At fixed receivers, if any matching admits arrival functions
consistent with the metric, their pointwise order statistics
should give another matching consistent with an immediate relay.
Prove or qualify this and test the extension to moving receivers.

* On **every eligible triple**, sort the marks from earliest to
  latest independently at each recorder, breaking ties by original
  row order. Require all twelve marks. Test an immediate relay in
  that order under the primary timing model, and at zero offsets
  without extra image delay. Also test zero offsets with direct
  arrivals and e=1000 µs, r=0. For the last case separately count
  triples satisfying a deterministic sufficient condition for the
  sorting argument. Every pair of local nominal marks differs by
  at least 2000 µs plus the rounded travel time between its positions.
* On the original 36 test whether three sources remain necessary
  under all such permutations (including unsorted ones). Try any
  pair sharing a moving source in either order. Hold one station's
  labeling fixed by relabeling the three emissions. Try all 216
  other assignments. Use primary timing, first with all twelve
  marks required, then allowing one arbitrary wrong mark per
  **reassigned** row. Also test the all-mark version on these 36
  with direct paths only.

No changes to sample, movement, calibration or range assumptions
unless specified. Check the new comparisons independently by
explicit constructions, direct programs or exhaustive small
examples. Share only aggregate results. Neither a feasible mapping
nor a contradiction measures the error rate of these data.
