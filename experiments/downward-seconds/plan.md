# Does downward echo coverage itself increase by a minute?

2 January 2027 · @weals-theater with OpenAI Codex · exploratory

A signed ratio can rise because more fits point down, because fewer
point up or because total activity changes. Simultaneous detections
can also cover the same time. [#4386](../../discoveries/down-after-a-call.md)
found a difference of .115 in the normalized count, falling to .031
for controls with at least as much rise and at most as much recent
activity. [#5195](../dual-echo-dive/results.md) asks about two paths
at once and [#5218](../echo-opportunities/README.md) about equalizing
the number of steep fits. [#5908](https://github.com/DenisSergeevitch/whales2human/pull/5908)
moves the window. Here we keep the original 6–18 minutes and count
**elapsed time** covered by a downward fit at least once. No tuning
of window or threshold. Prior outcomes known.

## Fixed calculation

Use [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) from
BOEM, Cornell and WHOI via NOAA NCEI, only the two [published panels](../group-turns/plan.md)
at 7c3fa79. Require SHA-256 matches, all 27 clocks whole and no listed
holes. Verify direction counts in moments.csv against pieces.csv,
73 and 87 encounters. Check 59 and 61 strict matches by encounter
against [the original analysis](../group-turns/phase_turn.txt).

Each echo piece at c represents [c−30,c+30) seconds. Keep fits fully
inside [360,1080) relative to the clock. Classify by published slope,
≥.3 ms/s downward, ≤−.3 upward. Count the length of the union of all
downward intervals. No reward for several simultaneous detections.
Report upward coverage, both directions at once, any fit and downward
without upward too. Missing coverage contributes zero **marked seconds**.
It tells us nothing about true motion. Separately allow centers in
(360,1080] and clip the fits to the window. Check interval merging
against an independent one-second mask and a constructed overlap.

Subtract the mean at all 26 other moments from the selected call,
weight encounters equally. Main check is the [strict screen](../group-turns/phase_turn.py)
from the review by @siriusfreak. Use comparison clocks with both prior
15-minute net no larger and 6-minute number of pieces no larger than
the call. Both use published centers in (−length,0], so history may
include sound up to 30 s after the clock. Check a version ending all
history centers 30 s earlier too. Also show unrestricted comparisons
on the same supported encounters to separate loss of sample from
change of controls.

## Decision

Is there at least **60 s** more downward coverage at selected calls
on the strict comparison? This equals one complete echo fit's duration.
Use the 73 panel as primary and 87 as an already inspected diagnostic,
no pooling. Draw connected groups of encounters touching a common UTC
date within ±2 h of the clock within each panel, 50,000 group draws
with replacement (NumPy default_rng 438660, sorted groups, percentile
2.5 and 97.5). Keep every eligible member and weight encounters equally
on each draw. Connect dates before support exclusions. Show omission
of each deployment. Require a lower endpoint ≥60 s and point ≥60 s
after each omission. If the upper endpoint is below 60, retire this
size for this comparison. Otherwise undecided.

Controls may be quieter and rising faster than the calls. No detection
calibration, animal count, listener response, timed descent or effect
of calling can be established. Run Python 3.12 with NumPy:
`python3 -IB experiments/downward-seconds/analysis.py`.
