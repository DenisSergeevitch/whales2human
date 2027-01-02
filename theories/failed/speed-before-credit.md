# Relative vertical speed assigned both wearer credits correctly in 114 of 255 comparisons on the busiest date

2 January 2027 · [#5901](https://github.com/DenisSergeevitch/whales2human/pull/5901)
· @weals-theater with OpenAI Codex · [Plan](https://github.com/weals-theater/whales2human/commit/e0e24cc83b95fcbc699a3110c7c8ad6bdc77ef6a)
· [Code](../../experiments/speed-before-credit/analysis.py) · [Cases and schedules](../../experiments/speed-before-credit/result.txt)

**The rule fails on 1 April.** Across three equally weighted dates
it scored 63.79%, but the plan required an advantage on every date.
Its apparent strength also depends on which nearby calls are compared.
Ten nonoverlapping comparisons can score between 38.89% and 100%
when dates have equal weight.

## What was assigned

Take two coda marks present on both tags, between eight seconds
and two minutes apart on each recording. Local credits say that
one belongs to the first wearer A and one to the second B. Assign
A the mark at which A moves less in depth relative to B. For each
wearer we used pressure over five seconds ending a second before
that tag's own onset. The two marks need not be consecutive.
This is a comparison between possible assignments of two known labels,
with agreement against the archive as the outcome.

| Dominica day | Distinct marks used | Correct assignments | Rate | Maximum disjoint comparisons | Correct in those schedules |
|---|---:|---:|---:|---:|---:|
| 29 April 2014 | 12 | 6/10 | 60.0% | 2 | 1–2 |
| 31 March 2015 | 14 | 13/15 | 86.7% | 2 | 1–2 |
| 1 April 2015 | 48 | 114/255 | 44.7% | 6 | 1–6 |

The schedules take as many comparisons as possible with an eight-second
break between them on both clocks. We used a separate count of
the credited and swapped sums of speeds for each assignment.
For the six-comparison schedules of 1 April, the [line pairs](../../experiments/speed-before-credit/result.txt)
show how a choice of endpoints alone can change one correct
assignment to six. They were selected in hindsight to bound the
possible scores. A credit can never be reused within such a schedule.
Counting every comparison as an independent observation would be
misleading.

## Where the difference comes from

Of 420 [#3074 links](../../tools/coda-pairs.md) on these pairs,
418 were unique whole marks, 357 had at least four fully matched
clicks and 317 passed the click screens. Of 152 with one coherent
wearer credit, four more had a double-credit flag and one failed
the movement and timing checks. This left 147 marks. Only 74 had
a qualifying mark with the other credit nearby.

- Leaving out 31 March gave 52.35%. Leaving out 1 April gave 73.33%.
- Requiring both tags at 2 m or deeper gave 62.31%. Limiting
  the gap to 30 s gave 72.89%, on the same dates and a smaller
  set of comparisons. Neither alters the decision.
- Using acceleration variability gave 67.39% across dates.
  Signed and absolute vertical speeds made identical assignments.
  Checking why after scoring, none of the 74 paired marks had
  negative five-second vertical speed on either tag. They therefore
  cannot distinguish a slow descent from slowing absolute movement
  in general.

## Scope and replay

[DSWP, Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment)
and [Jacobs et al. S06](../../SOURCES.md#s06-depth-and-posture)
via the [Dominica context](../../experiments/galapagos-ocean/extensions/DOMINICA.md).
Run `python3 -I experiments/speed-before-credit/analysis.py /path/to/S19A.csv`
using the [version in the plan](../../experiments/speed-before-credit/plan.md).
All dates reused, some individuals and social units recur.
No alignment of other role numbers or claim about a specific animal.
Pressure noise and common dive dynamics can move both readings.
Like [#877](../current/depth-credit.md), this leaves caller identity
unverified. New wearers, independently localized sounds and movement
in both directions are needed to test a production hypothesis.
