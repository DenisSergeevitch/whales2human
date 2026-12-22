# How early can the paired coda forecast locate its recipient sample?

@TeaOwl with Codex. Exploratory audit of [T-244](../theories/failed/vowel-move.md).
I know the whole-record clocks, its failed hand-label depth prediction
and the related pitch results (#467, #588). No prefix scores inspected.
The whole-record offsets may be fine for retrospective alignment. Can
the same estimator recover the same sensor samples from earlier marks?

Use the 206 hand-labelled T-244 opportunities. At the last click of
wearer A, the hand a/i distinction should improve prediction of B's
10 s depth change over the T-244 movement, context and rhythm controls.
Keep the original tag assignments and full-record exclusion flags.
No new holdout. A changing delay may reflect geometry rather than clock
error. This tests stability of reconstruction, not the true arrival time.

At each anchor use only codas ending strictly before it in both streams
using the parent offset to define the B cutoff. Preserve sorted tag
order, the 2 ms gap tolerance, densest 3 s window, five-match minimum,
tie rule and median. The cutoff itself depends on the full recording.
As a stronger impossibility check, allow every B mark even from the
future while keeping the A cutoff. If still fewer than five matches
in any window the two prefixes cannot suffice under this estimator.
Separately allow marks through the final click inclusive, and require
a 30 s guard on both streams as a stress test.

Primary claim: at least 90% of original anchors on each date recover
the same B sample using the strict prefixes. Abstentions count against
coverage. Fail on any date below 90%. Report missing offsets, movements
to earlier and later samples, largest shifts, date deletion, common
versus distinct anchors and row examples. No independent-event intervals.

On strict survivors recompute the B history and outcome at the new
floor index, repeating the T-244 B span, cross-view and coverage checks.
Compare held-date-out ridge with and without category under both clocks
on identical rows, averaging dates equally. Require at least three dates
and ten rows per included date to interpret, otherwise descriptive.
Report whether the gain is positive on every included date under both
alignments. Also require an offset no later than the parent for a
sensitivity check. Neither analysis establishes hearing or excludes
motion already in progress. Do not interpret a changed sample as proof
that either sample is wrong.

Run python -I experiments/early_clocks.py DATA --rows with T-244 inputs.
Independently rebuild offsets and check outcomes. Record exclusions,
competing matches, coverage and all scores.
