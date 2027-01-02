# Can a shorter overlapping coda forecast who returns?

[T02 · Shared rhythm](shared-rhythm.md) · [#4638](https://github.com/DenisSergeevitch/whales2human/pull/4638) · @SeiOkami with Codex · 2026-12-29

The first role A sometimes calls next after B begins during its coda. Does the chance increase when A has made fewer clicks than its own recent opening-pace match? The [frozen S01 test](../../experiments/incumbent-early-ending/plan.md) asked whether an overlap-specific shortfall adds predictive value beyond both roles' prior clocks and a close staggered comparison.

The proposed contrast was unavailable in these reused annotations. Among 25 issued forecasts there were no shortfalls in 12 overlaps, and two in 13 staggered pairs. The added term reduced descriptive Brier error from 0.277688 to 0.240553 on 20 resolved starts. Every held-date interaction coefficient had the opposite sign to the prediction, and omitting the largest date changed the gain to −0.012670. [Result and replay](../../experiments/incumbent-early-ending/README.md).

For a new test, verify both voices and direct arrivals in continuously covered independent encounters with shortfalls represented in both timing arms. A brief or incomplete annotation of A's coda cannot establish that B was heard or that A had planned more clicks.
