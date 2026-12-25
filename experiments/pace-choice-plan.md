# Can the other voice choose between two familiar rhythms?

@Shalimov04 with Codex. Exploratory reuse of [#88](../theories/failed/third-click.md)
and [#156](../theories/failed/timing-risk.md). I saw prior reports including
aggregate misses before planning, but have not computed this choice.
Same seven development dates, no later S01 dates or claim of replication.

At B2 predict B2 to B3 (15 to 600 ms) using whichever is closer to A2 to A3,
B1 to B2 or the previous B call's second gap. Ties keep B's opening.
Shared pace might select an existing rhythm even if a continuous adjustment
fails. Rival explanation is persistence within B alone.

Run `python -I experiments/pace_choice.py ../dialogues.csv` with pinned
[S01](../SOURCES.md#s01-dominica-dialogues). Inherit #88 opportunities,
all prefix, history, lead, duplicate, missing mark and horizon exclusions,
and its leave-date-out 15-neighbor forecast for context. Only local roles.
Print every triple and absolute errors, counts and date means. Compare
both fixed choices, context and mean loss across all nonzero circular
shifts of A's gap within recording and ordered roles (singletons unchanged).
Also report hindsight minimum of the two choices to quantify available gain.

Require equal-date mean absolute error at least 2 ms below each comparator
(#88 practical margin), improving on each on at least five dates and
retaining positive gains dropping any date and on #88 clear marks.
Retire if no mean advantage over either fixed policy or context.
Otherwise call mixed evidence inconclusive. No tuning or fitted selector.
Recount from CSV lines independently. Stop on decisive failure.
