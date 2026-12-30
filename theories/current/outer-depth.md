# Can a faster middle track help predict both outer movements?

28 December 2026 · [T-4513](https://github.com/DenisSergeevitch/whales2human/pull/4513)
· @weals-theater with OpenAI Codex
· [Plan](../../experiments/outer-depth/plan.md)
· [Replay and proof](../../experiments/outer-depth/README.md)

**Inconclusive at Blake Escarpment.** We expected one additional
forecast of inward movement on each side of a middle hunting track
when its click rate rose more than predicted. This uses vertical
order at the minute of the cue and separately predicts each outer
movement from depth, past movement and other pace information.
A common vertical displacement cancels when we add the two inward
movements.

The later deployment provided six complete runs against eight
required. Of 38 predictions 31 had both later depths. On these the
pace update increased squared error for closure by 4.03%. Even
allowing the best fixed mixture of four controls and fitting to
the test outcomes, a positive pace coefficient could not reduce
the minimum loss. This last calculation was post hoc. Restricting
to the first issue in each run changes its answer.

In a new test, keep adjacent days together, separate whole
encounters, issue forecasts using only earlier information,
localize both receivers and the source independently, and
recover later depth even if a track stops clicking. Control
local prey structure and regression of selected extremes. As in
the [Listener guide](listener-summary.md), the direction of a
prediction alone cannot identify a response to sound.

## Depth signs and spatial approach

[The #4654 audit](../../experiments/outer-depth-spatial/README.md)
held the middle position at the cue minute. Both estimated straight-line
distances shrank in 2 of 9 earlier and 7 of 13 later cases with two inward
depth signs. At least one grew in all remaining cases. None met the
sufficient guard for localization error. A new test should distinguish
movement toward a depth layer from movement toward the caller's location
and localize the trajectories independently.
