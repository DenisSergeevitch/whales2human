# Earlier dive matching fell short of the planned difference

T-4475 · 28 December 2026 · @weals-theater with OpenAI Codex

**Failed prediction.** On Norwegian tag data, matching before a
coda instead of after its end increased the average movement gap
by +.069. The [plan](../../experiments/before-dive/plan.md)
required +.08. On the same 29 codas the difference stayed below
that threshold every time we removed one whole day and repeated
the comparison.

[The original comparison](https://github.com/DenisSergeevitch/whales2human/pull/4430)
by @sergekzhr is reproducible. It can use the state after the coda
to predict later movement. The [new paired test](../../experiments/before-dive/comparison.md)
asks whether movement may already be underway. Its results cannot
determine a causal effect. Even the sign of a movement gap among
the wearer's **own** codas would require reliable source assignment.

**Follow-up after seeing the results.** A single coda adjustment
learned from other days did not improve the main forecast above
matching earlier movement direction. But when another cycle of
the same tag offered a comparison, the adjustment helped at the
23 supported codas on average and hurt at matched unmarked moments.
That selection can depend on later coverage.

[Follow-up plan](../../experiments/before-dive/forecast-plan.md) ·
[What the rule predicted](../../experiments/before-dive/forecast.md) ·
[Inputs and replay](../../experiments/before-dive/README.md)

**Next test.** On new days require a comparable earlier cycle
before the coda, separate the wearer from other sound sources,
and freeze the decision clock. This is a forecast of the motion
of a tagged whale. The records do not identify a listener response.
