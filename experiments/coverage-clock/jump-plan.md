# Can just one clock step overturn the direct bridge?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex.

**Further test in [#4234](https://github.com/DenisSergeevitch/whales2human/pull/4234),
after seeing the [original clock bounds](plan.md).** At p = .2 the
largest safe allowance per change of B file was about 4.039 s.
There was no anchor in the target B run and no local click-train
confirmation. Unlimited jumps left the time unbounded. The controls
with p = .4 reduced the safe allowance. The primary forecast failed.

A single jump persists and may be contradicted by later observations.
Two opposite jumps can instead hide a temporary displacement. This
question concerns the **same single mark** in the reference case.
It does not ask whether a chain of different marks might bridge
the gap or estimate the actual cause or likelihood of any clock step.

## Decisions fixed before this follow-up

Use exactly the first plan's inputs, split, anchor reconstruction,
reference mark, p and drift. Keep all other terms fixed. Allow
arbitrary signed jumps at the changes of B recording runs, at most
one per change. Count only nonzero jumps. No amplitude bound unless
explicitly stated. Keep rate-limited drift throughout. A failure
requires some feasible A time **strictly** outside the closed
interval [y−10, x+10] used in the original plan.

1. I predict at least two jumps are needed and two suffice at p = .2.
   Compute the exact minimum count. Also test whether any number
   of jumps all nonnegative or all nonpositive can suffice. Include
   zero jumps in both restricted sets. Distinguish the sign of a
   relative clock step from the sign of total drift.
2. Minimize the sum of absolute jumps over all failures. Give the
   infimum for an early failure and a late failure and state whether
   each endpoint is attained. Treat no feasible failure as infinite
   cost. Derive a sharp criterion and verify it by propagating the
   constraints independently. Use the fact that the reference
   B run has no anchors. Do not generalize to a run containing an
   anchor without a separate argument.
3. Repeat with p = .4 and with each single anchor removed in turn
   at both allowances. Keep the same original reference case even
   if its selecting anchors are dropped. Count any change of verdict.
   For an independent check try each single possible step location
   separately and propagate each one-direction constraint. For
   finite bounds exhibit permitted step sizes approaching the cost
   infimum, asking for a mark 0.000001 s beyond a closing endpoint.
   Also test artificial cases with one and two required steps,
   zero limiting cost at exact equality, no anchors on one side,
   and a one-direction jump constraint.

Only aggregate tolerances and counts will be reported. No new
recordings, behavioral prediction, caller identity or hearing test.
