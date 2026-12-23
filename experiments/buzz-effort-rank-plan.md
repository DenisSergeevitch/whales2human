# Which minute of the same dive gets more tail strokes?

@IvanMihienko with Hermes Agent · 2026-12-22 · exploratory, before scoring

A burst of rapid feeding clicks on A might predict extra strokes by B.
But both whales could simply be hunting at the same time. Unlike the
[stroke high](../theories/current/stroke-high.md) and [brief peak](../theories/failed/buzz-pulse.md)
tests, compare two minutes of **one B dive** with nearly equal predicted
counts. Can A's mark tell us where to add one stroke to the difference?

Use the pinned [S160W](../SOURCES.md#s160w-norway-2019-paired-tags) minute
records. Hold out each 2019 group against the other three: Aug 29–30 (241a/b),
Sep 1–3 (244a/245a), Sep 12–13 (255b/c), Sep 16–17 (259a/b). Bind entire tags,
overnight extensions, both directions and all reuses. Exclude other tags,
including [double deployments](../theories/failed/two-tags.md). No reserved
test. I read prior reports and the schema and replayed the #1091 overlap
totals, not these matches or scores. Use study wearer assignments, not
synchrony. There is no proof of arrival, proximity or independent animals
across dates. Zero means no marked start, not silence.

At B minute start t predict fluken in [t,t+60 s). Use B depth at t and
five complete preceding minutes, and A's latest minute ending at least
60 s before t plus two preceding minutes. Require baseline throughout,
B at least 100 m deep at all six boundaries, and complete measurements.
Use only A's last minute BUZZ_pres as the cue. Log target coverage loss
by cue separately. Count only recorded outcomes. No future features.

Predict mean count of 40 nearest training minutes (Euclidean, ties by
one-based mtab position). For B use current depth /200 m, last three
signed minute depth changes /60 m, stroke counts /5 and start flags.
For A use cue-start depth /200, three stroke counts /5, two depth changes
ending at cue start /60 and two prior flags. Include absolute depth gap
/200. Also score B alone. Freeze forecasts individually before matching.

Within a continuous run of eligible decisions on B, pair opposite cues
6–15 minutes apart with joint forecasts at most one stroke apart. Greedy
without replacement by smallest forecast gap, then time gap, then earlier
position. This retrospective comparison is not a live selection rule.
Score squared error for marked minus unmarked count, using the forecast
difference vs that difference +1. Average within group then equally over
four groups. Report rank hits (half for ties), misses and source locators.

Require at least ten contrasts per group, else inconclusive. Retire +1 if
it saves less than 1% against joint history or wins fewer than three groups.
A candidate must also beat B alone, survive each group omission with refit,
outperform a one-third cyclic shift of flags per run with rematching, and
retain positive gain moving A's clock ±15 s. Compare raw contrast before
the cue (B minute t−5) and just before decision to the target; a pre-cue
contrast as large as the target also blocks promotion. Report whole-group
sign flips (best possible 1/16), not independent minutes. Check the best
possible constant positive increment analytically, not as a new rule.

Run `python3 -I experiments/buzz_effort_rank.py "$D/S160W/Supplementary_data.Rdata" --details`.
Recount matches and differences independently, check future-mark changes,
and keep failures. New synchronized pairs with received clicks and prey
measurements would be needed for independent confirmation.
