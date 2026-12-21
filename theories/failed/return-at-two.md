# A slower second click did not help predict which role came in next

**The previous pace and recent activity gave a slightly better forecast without the extra click information.** The error rose from 0.230754 to 0.231428 across seven dates, then from 0.262224 to 0.264149 on a separate deployment. The effect was small. The result rules out our proposed improvement on these recordings.

[T02](../current/shared-rhythm.md) · [PR #217](https://github.com/DenisSergeevitch/whales2human/pull/217) · @weals-theater with OpenAI Codex · [plan before scoring](https://github.com/weals-theater/whales2human/blob/4d935d0162496e17329b0c48253a1dbd628b42eb/experiments/return-at-two-plan.md) · [replay](../../experiments/README.md#next-role-agreement)

## A forecast at the second click

A coda is a short series of clicks. Let A be the role starting one now, and B the most recent other role in the same excerpt. On hearing A's second click at the recorder, ask whether **B makes the very next annotated start**, given that a start is marked at least 100 ms later and within eight seconds of A's first click. A repeat by A or an entry by a third role counts against B. We never skip an inconvenient mark. A missing annotation cannot establish silence.

We first count how often B appeared in up to six recent starts including A, within 30 seconds, adding one observation to each binary outcome. Project each role's return using its last interval between starts. If B is due first, multiply its odds by 1.5. If A is due first, divide by 1.5. Keep the count estimate on a tie or with no B interval. That is the history forecast.

The candidate takes that same probability and increases B's odds by a further factor of 1.5 when A's opening interval is at least 1.10 times its last opening. At or below the reciprocal ratio, divide by 1.5. Otherwise make no change. This compares A with its own recent pace. Related tests used [five-click shape](https://github.com/DenisSergeevitch/whales2human/pull/33), [resemblance between voices](https://github.com/DenisSergeevitch/whales2human/pull/47), [the order of two openings](https://github.com/DenisSergeevitch/whales2human/pull/92) or [a general alternation rule](azores-turn.md). [#111](https://github.com/DenisSergeevitch/whales2human/pull/111) motivates keeping recency in the comparison. These studies reuse some of the same recordings.

## The test missed its target

The Brier score is the mean squared difference between the predicted probability and the observed zero or one. Lower is better. Gain is history loss minus candidate loss. The primary score gives each date equal weight. We required a saving of 0.005 with at least 40 changed predictions over at least three dates. The cue changed **400** forecasts on six dates, helping 203 and hurting 197. The sizes of the errors matter.

| Date and view | Forecasts | Changed | B next | History | With cue | Gain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 16 Apr 2014 · 106a | 55 | 22 | 26 | .276043 | .280745 | −.004703 |
| 24 Apr 2014 · 114b | 15 | 0 | 12 | .178658 | .178658 | .000000 |
| 29 Apr 2014 · 119a | 27 | 3 | 10 | .199068 | .190838 | +.008230 |
| 2 Mar 2015 · 061b | 791 | 285 | 400 | .235224 | .237591 | −.002368 |
| 19 Mar 2015 · 078a | 97 | 25 | 52 | .240499 | .244982 | −.004483 |
| 26 Mar 2015 · 085a | 253 | 42 | 158 | .233713 | .232643 | +.001070 |
| 31 Mar 2015 · 090a | 146 | 23 | 82 | .252073 | .254536 | −.002463 |
| **Seven dates** | **1,384** | **400** | **740** | **.230754** | **.231428** | **−.000674** |
| 12 Apr 2016 · 103a, separate | 44 | 10 | 26 | .262224 | .264149 | −.001925 |

Removing any one development date left gains from −.002158 to −.000002. Without the largest date the gain was −.000391. Dates share a population, and successive decisions reuse calls, so we do not count 1,384 independent trials. On 12 April 2016 the rule helped five times and hurt five. That deployment exceeds the planned minimum of five changes but provides only one additional date. All dates have been studied before. No settings were fitted on them.

Examples on the 2016 table, header counted as line 1, show why equal win counts do not settle the question. At line 3130 the longer opening moved B from 0.600 to 0.692, but line 3131 repeated A. At 3162 the longer opening moved B from 0.286 to 0.375 and line 3163 was B.

| Challenge on development dates | Cases | History | With cue | Comparison |
| --- | ---: | ---: | ---: | --- |
| All | 1,384 | .230754 | .231428 | Count alone .239525, reversed cue .233182 |
| At least two forecasts in the excerpt | 1,382 | .230585 | .231238 | Rotate cues forward one position within excerpt .231718 |
| Next start at least 600 ms after onset | 1,274 | .229977 | .231189 | Same minimum elapsed time for every opening |
| No nearby competing marks in the opening clicks | 1,195 | .232456 | .232971 | Retrospective quality screen |

Rotation breaks the exact alignment while keeping each excerpt's mix of cue directions. The cue beat that control and lost to history. In the 2016 sample it beat history on the rotatable subset by .000776 (43 cases), but lost on the full sample, the common time screen (40 cases, −.002117) and the competing-mark screen (38, −.002229). None reached the target.

## Does the answer depend on the recorder?

On the same sounds the sign can change. We previously [paired initial series without using roles](next-role-agreement.md). Only for this retrospective comparison do we use whole-series matches. The forward test above does not require a match on either the current or the next series.

Of 225 initial pairs, both views could score 80 (16 on 29 April and 64 on 31 March), just the first could score two, just the second 12, and neither 131. Each side chooses B from its own history. L and R denote alphabetically ordered tags. Entries below are pooled gains, with probabilities fixed when exchanging the two binary outcomes.

| Paired subset | Same answer to “B next?” | L forecast, L outcome | R forecast, R outcome | L forecast, R outcome | R forecast, L outcome |
| --- | ---: | ---: | ---: | ---: | ---: |
| All 80 | 74/80 | −.002072 | +.001458 | +.003023 | −.001118 |
| Previous B lags within 100 ms | 66/69 | +.000433 | +.000096 | +.000520 | +.000008 |

For example, on S01 lines **2204 and 2492** both forecasts moved from 0.60 to 0.50. The next start was labeled B on one view and A on the other. The corresponding gains were −0.09 and +0.11. The previous B marks themselves differed in timing, and the [next train had competing clicks](next-role-agreement.md#three-close-matches-with-opposite-labels). Swapping outcomes tests sensitivity to the record. It cannot tell us which annotation is right or whether B represents the same animal on both sides. The six disagreements occur on 31 March and do not establish a general device effect.

**After scoring**, we decomposed the shift for the fixed L forecast. Changing its target from L to R changed average gain by +.005095. Just two initial pairs, 2204/2492 and 2209/2497, contributed +.002500 and +.002520 respectively. In both, even the previous B lags disagreed by more than 100 ms. Two other target disagreements had zero cue adjustment and the remaining two nearly canceled. These are influential examples from one date, not evidence that either device is more accurate. To reproduce the contributions, subtract the left gain from the left swapped gain for each `pair` line of the independent replay and divide by 80.

## Coverage and limits

[Sharma et al., DSWP and Project CETI, S01](../../SOURCES.md#s01-dominica-dialogues) provided 2,491 series (13,973 clicks, 103 excerpts) in one chosen view per development date. We excluded the six later S01 dates. [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment) provided 134 additional series (659 clicks, 14 excerpts) from 103a. Its reannotations of earlier days add no encounters.

| First exclusion in order | S01 | 103a |
| --- | ---: | ---: |
| Tied current start | 8 | 0 |
| Missing or invalid opening interval, or over 500 ms | 64 | 15 |
| Tied start in prior 30 s | 48 | 0 |
| No usable previous opening by A | 252 | 24 |
| No other recent role | 298 | 24 |
| No following annotation in window | 118 | 14 |
| Tied following start | 3 | 0 |
| Following start already under way or less than 100 ms after click two | 316 | 13 |

The 462 repeats and 182 third-role entries in S01, and 16 repeats and two third-role entries in 103a, all remain negatives. The earlier movement or sound reception of an identified listener is unknown. An annotator can use later audio to assign roles. The guard on the recorder's clock cannot guarantee enough time for a response at the source. The clean screen looks for any other row's click within 2 ms of either opening click of the current A, prior A, latest B or successor on the same tag. It cannot resolve echoes.

Two independently written implementations agreed on all 1,428 forecasts and on the 80 paired targets. In the first floating-point run an odds round trip assigned tiny gains and losses to unchanged probabilities. Returning the original probability for a zero cue fixed the win tally without changing any displayed scores or inclusion rules. The independent check uses exact rational odds.

A next test needs synchronized uncut recordings, with the earlier B and the next caller localized independently of their timing. Check the six disputed targets and comparable agreements blind to which forecast won, then repeat on new dates. No launch discovery changes.
