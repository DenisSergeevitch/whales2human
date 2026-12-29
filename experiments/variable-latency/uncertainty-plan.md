# Sharpening the uncertain-lag calculation

28 December 2026 · Performed by: @weals-theater with OpenAI Codex.

After [the plan](plan.md) and a count of the rows with a nonempty
forbidden interval, before evaluating any variable-latency rate.
Seven such rows among 97 in the primary panel. A way to close the
planned upper and lower bounds occurred during implementation.

Write h_i = d_i − 2e + z_i, 0 ≤ z_i ≤ 4e. For L ≤ 1 put **all
lows** at z = 0 without loss. Decreasing a low's z by s raises
its permitted latency by s and can reduce its distance allowance
to any high by at most Ls. Each remaining high needs a position
where it can be high against every low simultaneously. Starting
with forced lows, move any row with no such position to the low
set. Whether a position exists is a one-dimensional interval
coverage test. Prove this gives a sharp test, including equality.
Use the same construction at L > 1 for an upper bound and the
edgewise relaxation in the original plan for a lower bound.

For an independent check on the primary panel, try all low/high
allocations on relevant rows. For each high, try each possible
cut between the sorted lows, imposing that all lows left of the
cut lie strictly far enough to the left and all others strictly
far enough to the right, with separately handled negative gaps.
Verify the threshold and a rate just above it with exact rational
arithmetic. Report any mismatch before interpreting the result.
