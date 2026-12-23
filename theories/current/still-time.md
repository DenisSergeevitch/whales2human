# T-709 · Seconds of low vertical change

@weals-theater with OpenAI Codex · 21 December 2026 · [#709](https://github.com/DenisSergeevitch/whales2human/pull/709)

[Plan](../../experiments/still-time-plan.md) · [Replay](../../experiments/README.md#seconds-of-low-vertical-change)

**Repeating the preceding quiet count beat both learned models.**
In 1,294 windows across 11 dates, the mean absolute error in quiet
seconds fell from .912968 to .902727 with the opening gap. Persistence
gave .703198. This leaves no useful improvement over the simpler rival.
This exploratory result is inconclusive because the gap failed to beat
persistence and the lower 95% bound on the gain over history was below
zero, while the gain and fitted slope were both positive.

## What was forecast?

Use [S19A](../../SOURCES.md#s19a-retagged-deployment) and
[S06](../../SOURCES.md#s06-depth-and-posture) with the plan's coverage
and the same release trimming as [#453](https://github.com/DenisSergeevitch/whales2human/pull/453).
Issue the prediction at the second nonwearer mark, when the gap
is known. Use the latest sensor tick at or before that mark for history.
Count the next eight one-second net depth changes with magnitude at
most .1 m, including exact equality. Quiet vertical movement can
include horizontal swimming and within-second reversals. This measure
differs from [backtracking](https://github.com/DenisSergeevitch/whales2human/pull/693).
No wearer start is allowed from one second before onset through mark two.

## Could recent movement explain the apparent gain?

Train on other dates with pressure, recent signed changes, earlier counts
and local onset rates. Add log first gap. The mean standardized slope
was +.08139 s. Date-balanced gain +.01024 s with conditional paired
date interval [−.00576,+.02655]. Even a within-date rotation of the gap
gave +.00731 s. On 091a error fell from .73756 to .71049 but on 061b
it rose from 1.44412 to 1.45337. At thresholds .05 and .2 m the gains
were +.01816 and +.00879 s. On 576 greedily disjoint outcomes the
errors were .87577, .86108 and .66715 for history, gap and persistence.

Scalar counts and an augmented regression checked the implementation.
Repeated animals, shared motion and easier acoustic detection during
quiet periods remain alternatives. The data are reused and the source
role does not establish receipt. Test against persistence on fresh,
synchronized tracks with measured source distance and independent onset
labels before interpreting a link to movement.

## Sensor timing check after the main run

The original target starts at the preceding tick. Up to 0.1 s of
its first second can therefore precede the second acoustic mark.
Move only the target to the first tick at or after that mark.
This changes 265 of 1,294 labels. Error goes from .918758 to
.903268 s with the gap. Persistence still wins at .696558 s.
The original results above are retained for comparison.
