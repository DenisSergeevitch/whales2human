# Does a third voice return when the other two grow more alike?

**Only one of 13 changes in the forecast preceded a return by C.** All 13 came from one day. The small gain disappears without that single return. In five resolved cases where reversing the first two gaps of B changed the update, A or B always came next. We cannot tell whether a third whale responds to convergence.

[T-486](borrowed-rhythm.md) · [#3756](https://github.com/DenisSergeevitch/whales2human/pull/3756) · 27 December 2026 · @ormeilu with OpenAI Codex · exploratory · [plan before scoring](../../experiments/pair-narrowing/plan.md) at `389ef8c4bb`

## What changed between exchanges?

In [#3320](../failed/third-listener.md), the return of a recent third voice was about as common with and without substantial overlap. [#230](../failed/approach-three.md) asked if the partner returned when the caller sounded more like it. Here we ask whether **someone outside the pair** returns when the two latest openings sound more alike than the same two voices' preceding openings. We kept everyone's starts in the comparison, following the coverage concern in [#3705](https://github.com/DenisSergeevitch/whales2human/pull/3705). See also [#1050](../failed/trio-replies.md) and [Shared rhythm](shared-rhythm.md).

Take consecutive starts A then B. Pick the last other local number C before A. Require an earlier start of each of A and B in the same 30 seconds. Measure where the middle click falls among the first three, on a scale from −1 to 1. Shrinking the distance by at least 0.10 multiplies C's odds by 1.5. Widening it that much divides them by 1.5. This preserves the shape under a common change in speed. By 0.8 s after B starts we use openings through 0.6 s, with no intervening start. Predict whether the first marked start in the next four seconds belongs to C, conditional on a resolved mark.

| Distance | A next | B again | C next | Another | No mark in time |
| --- | ---: | ---: | ---: | ---: | ---: |
| Narrowed | 4 | 1 | 1 | 2 | 0 |
| Little change | 15 | 6 | 10 | 3 | 7 |
| Widened | 4 | 1 | 0 | 0 | 1 |

If forced to choose between the two recent alternatives to B, choosing the last one (A) gives 23 hits versus 11 for C. Either was next on **34/47 resolved** starts (72%) or 34/55 documented among all forecasts. For changed probabilities that coverage was 9/13 resolved, 9/14 issued. Both clock and updated probability stayed below 0.5 on all 47, missing all 11 returns at that decision threshold.

## How much did the sound add?

The clock uses each number's recent count, time since its last start and distance from its next projected beat, scaling the beats by the change in the last four inter-start gaps. Brier loss is the mean squared error of the probability of C. Lower is better. Each scored date contributes equally.

| Day and tag | Issued | Resolved | C next | Clock with group pace | With shape change |
| --- | ---: | ---: | ---: | ---: | ---: |
| 16 Apr 2014 · 106a | 5 | 2 | 0 | .000088 | .000088 |
| 2 Mar 2015 · 061b | 49 | 44 | 11 | .144807 | .143344 |
| 19 Mar 2015 · 078a | 1 | 1 | 0 | .054081 | .054081 |
| Equal dates | 55 total | 47 | 11 | **.066325** | **.065838** |

No forecast on 24 and 29 April 2014 or 26 and 31 March 2015. The 47 cases cover 12 recording and bout combinations. The five selected rows per forecast reuse 173 distinct rows across 55 forecasts. The gain was **.000488** against a target of .005, or .001369 pooling starts. Dropping 2 March leaves zero gain. Dropping either other date gives .000731. The plan required ten changes each way across three days each. We have eight and five on one day, so the result is **inconclusive**. Assigning every unresolved outcome to favor or hurt the update gives .000400 to .000438 gain over all 55, with new within-day denominators.

* Recency alone scored .072764. The clock without group acceleration scored .063811, better than the updated primary forecast. Adding the same shape rule to that simpler clock gave .063311 (post hoc).
* Reversing B's current gaps preserved the opening span and scored **.065589**, slightly better. Moving updates forward one position within conversations changed 20/55 and scored .065842. The cyclic shift wraps the last update to the first, so it only serves as a timing control. The reversal disagreed on eight updates. Three lacked follow-up. The other five gave A three times and B twice (post hoc, B rows 3327, 471, 647, 1199, 1242).
* On 2 March, bout 24, rows 349 and 350 preceded C at 351 and the A,B pair at 352 and 353. Distance shrank by .126. The probability rose from .292 to .382 and C was next at 354, 0.6942 s after decision. Reversing B gave the same update. Dropping 353 alone changes the gain to **−.000428** (post hoc). At 466 narrowing raised .154 to .215 but an outside number started at 467.
* C last appeared before both previous openings on 27/55 forecasts. C returned on 1/21 resolved there versus 10/26 elsewhere (post hoc). Requiring this longer absence **and** A's third click before B began left 16/20 resolved, one C return and loss rising from .034079 to .035188. None of the six resolved changes preceded C.
* Widening the collision veto to 10 ms left 45/52 resolved and gain .000796. Delaying the decision to 1.1 s left 42/49 and gain .000598. On the five dates with alternate views the primary tags had 3/6 resolved, zero updates among those. The b tags had 2/3 resolved, both on 119b, one A and one B, gain .001305. Never pool these views.

## Where the forecast stops

Of 2,413 starts, 74 lacked a predecessor in 30 s, 1,094 failed the pair rule, 127 crossed boundaries or ties, 683 lacked C and 66 lacked earlier A or B. Two histories touched flagged rows, three failed opening checks, 174 were late, 56 still had C marks and 59 had collisions. Of 75 left, 13 already had a start by 600 ms (eight C, four A, one other). Four of these 13 had narrowing (one C, two A, one other). Another seven had starts by 800 ms (four C, three others, all little change). Among 55 issued, eight had no mark in time and none failed the other endpoint checks.

These are reused, partial annotations from [Assayag, Gero, Paradise and Diamant, S19A](../../SOURCES.md#s19a-retagged-deployment), collected by the Dominica Sperm Whale Project. We tracked numbers within REC and Bout because [they reset](one-name.md). A single recorder avoids counting other tags as extra encounters but cannot separate callers from echoes, recover masked starts or establish when a cue reached C. Neither quiet nor hearing follows from a gap. Bout and caller labels are retrospective. Movement, range, noise, attachment and direct paths remain unverified.

On new synchronized, localized trios, record C's motion and activity before either arrival. Count cases where actual and reversed gap order give different updates **before** checking who came next. Keep repeats, fourth voices and missing coverage separate. This would test the order of the gaps beyond recent participation.

## Replay

Python 3.11+ standard library, no manual scoring. Use the linked S19A retagged CSV outside the repository. Both programs check the [pinned digest](../../experiments/pair-narrowing/plan.md). Dataset redistribution terms are unclear. Only fault locations were cross-checked against the [S01](../../SOURCES.md#s01-dominica-dialogues) dialogues of Sharma et al., CETI and DSWP (rows 52 and 129, same tag and start time). The replay uses S19A alone.

```sh
python3 -I experiments/pair-narrowing/score.py RETAG.csv --details
python3 -I experiments/pair-narrowing/check.py RETAG.csv
```

Keep detailed output private. It gives each forecast and miss by zero-based row. Removing later marks preserved all 55 forecasts and inserting a start exactly at decision vetoed all 55. Codex wrote both programs. The independent enumeration uses integer ticks and rational probabilities. A nanosecond precision assertion initially stopped the check, so it now preserves all 16 decimal places. It reproduced the counts and gain to 12 decimal places. This checks arithmetic on the same recordings.
