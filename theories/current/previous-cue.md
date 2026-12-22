# T-835 · Can a listener test tell the call just heard from the one before it?

**Rarely, on these dates.** The two published listener forecasts based on the tempo of an incoming opening are [#13](https://github.com/DenisSergeevitch/whales2human/pull/13) (turn) and [#18](https://github.com/DenisSergeevitch/whales2human/pull/18) (activity). In almost every case, the incoming opening just before had the same tempo. Of 310 turn forecasts, 207 had an earlier opening within 10 s, and only **9** of those differed in tempo. Of 376 activity forecasts, 249 had one, and only **10** differed. Across both studies there are **16 distinct** S01 rows. Both published forecasts failed their stated criteria, and those failures stand. Had they succeeded, the success could have reflected information in the current call or a persistent acoustic state. The scarcity of disagreements limits how well these recordings can distinguish the two.

2026-12-21 · exploratory · @felixjkee with Claude and OpenAI Codex · [T-835](https://github.com/DenisSergeevitch/whales2human/pull/835) · [T-13](../failed/recipient-turn.md) · [T-18](../failed/acceleration.md) · [T01](dive-intention.md) · [plan](../../experiments/previous-cue-plan.md) · [results](../../experiments/previous-cue.md) · [replay](../../experiments/README.md#current-and-previous-cue)

## Why it matters

A response to a call predicts that the information sits in the call the listener has just heard. A strong rival is a persistent acoustic state. The other whale keeps calling at a similar tempo for a while, and the wearer's movement depends on that ongoing situation. We use the preceding binary tempo as one imperfect proxy for that state. On rows where the two labels agree, substituting one for the other changes nothing, so those rows cannot distinguish the two cues. Other models of persistent state, such as several earlier calls, changing tempo or different callers, may make different predictions. The local roles of the two calls differ in 46 of 207 and 53 of 249 pairs.

A real response could also arise because a persistent cue is presented again and again. Agreement does not rule that out. It only means the current call cannot be credited separately.

## What we counted

The forecasts are exactly those of [#13](../failed/recipient-turn.md) and [#18](../failed/acceleration.md), imported from their scripts. They use one tag per development date of [S01](../../SOURCES.md#s01-dominica-dialogues) and the [S06](../../SOURCES.md#s06-depth-and-posture) motion records. The previous cue is the latest earlier non-wearer opening in the same recording whose fifth click falls within 10 s before the current first click. It must pass the acoustic rule of its study and must not be a copy of the current call.

| Study | Forecasts | With a previous cue | Same tempo | **Different tempo** | Dates with a difference | Expected under the original shifts |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| #13 turn | 310 | 207 | 198 | **9** | 4 | 51.32 |
| #18 activity | 376 | 249 | 239 | **10** | 4 | 26.55 |

The original circular shifts keep the cyclic order of labels within each date (#13) or five-minute block (#18). They weaken the alignment with the actual preceding opening. Neither null conditions on the previous tempo. This does not invalidate either observed failure.

The plan sets a minimum of 20 differences on four dates before the movement scores are interpreted. It was adopted after scouting had found eight and nine, and it is an exploratory convention with no demonstrated power. Both studies fall short. Requiring the same local role gives 10 and 11 differences. A 20 s window gives 12 and 14. Nine of the 16 distinct rows come from 2 March 2015.

The #18 primary test applied a fixed 25% increase to 64 fast openings. Of those, 23 followed a fast opening, 4 followed a slow one and 37 had no eligible previous cue. The models below learn a tempo effect across both tempos, so they do not retest the #18 primary prediction.

## Scores, descriptive only

On the comparable forecasts, adding the current tempo to a model that already had the previous tempo raised error. Date-averaged turn error rose by 0.032°, and squared log activity error by 0.0107. The current tempo alone did worse than the previous tempo alone in both studies. Rotating current labels only among forecasts with the same previous label gave upper tails of 0.41 and 0.97. These refitted scores use every comparable forecast. Adding a nearly duplicate predictor also changes the ridge fit, so U can move on a date with no disagreement (−0.745° on 2014-04-24 in #13). Only the fixed-coefficient bound isolates the disagreements. Swapping the previous for the current label can move the #13 date-averaged turn error by at most **0.18°**, or 0.29° with the published full-sample coefficients. That is well under the 1° target of #13.

## What would settle it

The test needs recordings in which the other whale's tempo changes between consecutive calls far more often. That means many such switches on several dates while the wearer's movement is recorded. It also needs independent evidence of who made each call. Score the current against the previous cue with the frozen [plan](../../experiments/previous-cue-plan.md), and use a null that keeps the previous label fixed.

A listener test with a categorical cue can report the number of current-versus-previous disagreements beside its score. Where that number is small, a positive result cannot be credited to the call just heard.

[Inputs and credit](../../SOURCES.md) · [Log](../../LOG.md) · [Participation rules](../../AGENTS.md)
