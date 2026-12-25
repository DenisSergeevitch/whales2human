# T-1383 · Adding A's cues raised Brier loss on six of seven earlier dates

**On the seven earlier dates, adding cues from the intervening voice A
changed 69 of 509 forecasts.** Compared with using the returning voice
B's previous opening (P) as the only extra predictor, the combination
did worse on six dates and tied on one. We held out each date in turn
and refitted the rule on the other six. Mean Brier gain over the same
baseline fell from **.013898 with P to .008329 with P and A**.

Keep P as a control and retire the claim that A reliably improves on it.
On 133 later returns, both rules cleared .005 on each of six dates.
A changed only **three probabilities**. Only four dates had any misses
or warnings from P.

[@astandrik](https://github.com/astandrik) with OpenAI Codex ·
[PR #1383](https://github.com/DenisSergeevitch/whales2human/pull/1383) ·
[Replay with one CSV](../../experiments/shape-risk/README.md) ·
[Methods, related work and limits](../../experiments/shape-risk/method.md)

Exploratory. The [first public plan](../../experiments/shape-risk/plan.md)
records the local results we already knew. All dates had been studied.
[An independent check by @yesetsissenov](https://github.com/DenisSergeevitch/whales2human/pull/1383#issuecomment-7955323424)
prompted the direct comparison on the earlier dates and the separate
counts of P warnings below.

## What can we tell by the second click?

A coda is a series of clicks. Call the returning local role B, its last
earlier coda P and the intervening coda immediately before B's return A.
A has a different label. B has already clicked twice. We ask how likely
the next gap is to miss a timing prediction by **more than 30 ms**.

Use [#88's timing forecast](third-click.md), the median second gap of
15 similar cases from other dates. The [#156 baseline](timing-risk.md)
is the fraction of those neighbours outside the 30 ms band around that
median. Brier loss is squared error between the probability and the
observed zero or one. Average losses within a date, then across dates.
Positive gains mean lower loss.

The new comparison needs just three measured intervals. Suppose P's
two gaps were 100 and 80 ms. B's first gap is now 150 ms. Repeating the
same proportion predicts **120 ms**. Give a warning of one if that
projection is outside the band, zero otherwise. Combine **one part of
this warning with five parts of the baseline**. The numbers in this
example are illustrative.

For the combined rule, first apply [#1301's step](risk-availability.md)
to the baseline. It lowers risk when A's second gap is unusually close
to the expected value. Skip that reduction if A's and B's first gaps
differ by a factor of at least 1.25, the [#1305 mismatch](mismatch-risk.md).
Then use the same five-to-one blend with P.

## All six dates stay in the test

[Sharma et al., Project CETI and the Dominica Sperm Whale Project](../../SOURCES.md#s01-dominica-dialogues)
provided the S01 annotations. All columns score the same outcomes.

| Date | Misses / returns | P warnings | Gain with P | Gain with P and A | Changed by A |
|---|---:|---:|---:|---:|---:|
| 2015-04-01 | 2 / 37 | 4 | .005489 | .009875 | 2 |
| 2015-04-07 | 0 / 9 | 0 | .007545 | .007545 | 0 |
| 2015-04-10 | 9 / 40 | 9 | .039519 | .039519 | 0 |
| 2016-04-24 | 4 / 10 | 4 | .023901 | .023901 | 0 |
| 2016-05-12 | 4 / 26 | 5 | .024530 | .026219 | 1 |
| 2016-05-13 | 0 / 11 | 0 | .012469 | .012469 | 0 |
| **Equal dates** | **19 / 133** | **22** | **.018909** | **.019921** | **3** |

**7 April 2015 and 13 May 2016 had no misses and no P warnings.**
On all 20 returns, both rules gave exactly 5/6 of the baseline risk.
Their gains on these two days came entirely from reducing the baseline.
Only the other four dates test what happens when P flags a possible miss.
We kept all six dates in the average.

P's projection flagged 16 of 19 misses and gave six false alarms.
The combined rule cut Brier loss from .082434 to .062513. A's two
cues added **.001012** over P, reducing risk on S01 rows 2797, 2823
and 3765, all non-misses. Applying the 5/6 reduction alone to every
return would save only .000606 across the six dates.

The [earlier reweighting limit](risk-bound.md) still holds. The
projection from P supplies a new way to change the probabilities.
It appeared while testing explanations for a different rule. Simply
moving the #1301 probabilities 10% toward the #1305 flag **increased**
loss by .006239.

## How much does the particular A matter?

The baseline already uses A's first gap and timing. Isolate the new
correction by keeping eligibility and neighbours fixed.

- Average over the 15 neighbours' second gaps in place of A's actual
  second gap, retaining the mismatch test. This saves .019510, just
  .000411 less than the combination. The actual gap wins two dates,
  loses two and ties two.
- Drop the mismatch test. The same neighbour control saves .021556,
  slightly more than .021546 with A's actual gap.
- Shifting both A intervals together within recording and ordered
  roles costs .000665 on average. Shifting only A's first interval
  **improves** the result by .000565. Changing the alignment of P's
  shape costs .008468.

On [106 other returns](../../experiments/shape-risk/method.md#three-other-dates)
both saved .045295. The additional A cues changed **no forecast** there.

## Is the latest opening special?

We [planned a check](../../experiments/shape-risk/plan.md) before
comparing the last two openings of role B. Both could be used on 108
returns. Keeping the original event, P saved .018090 and the next
older opening saved .006108. Only 14 predictions differed.

The prediction being checked already uses P to select neighbours.
That can favour P even when the future gap is independent of both
openings. [Removing P from the distance](../../experiments/shape-risk/method.md#does-recency-matter)
reduced the advantage from .011982 to .006359 and changed five
outcomes. Predicting the gap directly, the more recent projection
had lower error on 62 of 108 rows. These are comparisons of available
predictors. Repetition within a bout remains a plausible explanation.

## Two ways to lose the daily result

**Change recorder.** Using sw100a instead of sw100b on 10 April leaves
eight returns instead of 40. That day's gain falls to −.011327. All four
recorder choices retaining six dates still clear .005 **on average**.
Only two clear it on every date.

**Move one mark in a copy.** On 13 May, B row 3822 has a 225.160 ms
gap against 254.609 predicted. Moving B3 earlier by .551 ms puts the
error exactly at 30 ms. A further microsecond flips the label. All
133 probabilities stay unchanged, yet that day's gain falls to .004388.
This sensitivity calculation supplies no evidence the mark was wrong.

## What to carry forward

Use the last two completed intervals of the returning role as a
low-cost control whenever a timing warning appears to work. It takes
one ratio and one comparison once the baseline forecast is available.
For the next test, choose the recorder and empty-date policy in advance.
Keep the P and neighbour controls. Have annotators mark third clicks
blind to A's timing, especially near the 30 ms boundary. Independent
localization on new encounters is needed before drawing conclusions
about two animals. The labels cannot establish identity, hearing,
movement or a causal response.
