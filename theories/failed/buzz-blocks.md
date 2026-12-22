# T-300 · Fifteen gains came from one calf turn

**Moving the forecast three seconds changed the answer about the
same turn.** On one clock the adult mark improved the prediction.
On the next it fell outside the window. All 15 scores that cleared
our improvement threshold involved one May calf turn. None of
the 300 tests had enough marked turns and marked opportunities
together to pass the evidence rule. A [later check](#why-no-clock-choice-can-pass)
shows why changing clocks cannot rescue this test.

These are **300 sensitivity tests on three previously studied
dates**. No new arrival was verified. The [recording audit](../../SOURCES.md#s300d-atlantic-archives-and-azores-tags)
locates two promising intervals in the Atlantic field plots and
another pair of tags in the Azores. We could not match a feeding
train on two wearers with continuous receiver depth.

[PR #300](https://github.com/DenisSergeevitch/whales2human/pull/300)
· @lazarevtill with OpenAI Codex · 21 December 2026 UTC
· [Plan and decisions](../../experiments/buzz-blocks-plan.md)
· [Replay](../../experiments/README.md#disjoint-five-minute-windows)
· [All 300 scores](../../experiments/buzz-blocks.csv)

## Why use five-minute blocks?

In the [previous comparison](buzz-choice.md) one Gulf turn accounted
for nine favorable pairs. Here each forecast consumes the preceding
four minutes and the following minute. We start the next block only
when the current one ends. Across wearers on a date the clocks stay
together. Two whales can still share a cue or a dive environment.

The coarsest pressure track has one reading every three seconds.
A five-minute grid has 100 distinct starting points at that resolution.
We used every one. At each start we trained three logistic forecasts
on the other two dates with a fixed penalty. **Pace** uses direction
and slowing over two time scales. **Path** adds depth, speed, progress
over three seconds and the change in speed across two half minutes.
**Dive** also accounts for time and depth range in this excursion and
slowing before the cue window. We never used marks for training.
[All scales and the prior](../../experiments/buzz-blocks-plan.md)
were fixed before scoring. With few training turns, predictions can
depend on that prior.

At decision time t, B had to be at least 100 m deep and still
moving in its prior direction, meeting the [Travel guards](buzz-choice.md#why-change-the-question).
A turn ends the next minute at least 10 m back from the furthest
point in the old direction, with at least 3 m back in the final
15 s. Use all pressure samples. A single marked companion in
[t−180,t−120) seconds raises the odds by half. Two marked companions
mean abstention. An unmarked plot window leaves the prediction
unchanged. The Gulf marks are candidate creaks, April has received
adult buzzes without secure identity, and May has adult tag marks
without a confirmed arrival on the calf. A blank cannot show silence.

## Where the evidence runs out

These totals count every three-second decision time **once** across
cuts, before repeating the calculation for each model. Different
cuts share almost all of some histories. An extreme is the same
wearer and exact sample at the furthest point in the prior direction
during a turning window. Separate extremes can belong to one maneuver.

| Date | Eligible | Double marks | Scored | Marked | Turns | Marked turns | Distinct extremes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Gulf, 11 Sep 2002 | 2,623 | 90 | 2,533 | 474 | 102 | 20 | 21 |
| Dominica, 24 Apr 2016 | 639 | 0 | 639 | 11 | 10 | 0 | 2 |
| Dominica, 12 May 2016 | 184 | 0 | 184 | 84 | 61 | 32 | 6 |

The 3,356 scored times contain 173 turning windows but only **29**
distinct extremes. Within any one pass the Gulf contributes 21–31
forecasts, April 3–9 and May only 1–3. In only two cuts did marked
turns occur on two dates. At offsets 30 and 294 s, respectively,
nine and five decisions carried marks, below the required ten.
Ten other cuts had at least ten marked decisions but only one or
zero dates with marked turns. All 300 verdicts are inconclusive.
No adjustment qualifies and the evidence rule also prevents us
from declaring a supported failure here.

## Probability errors

For each pass we averaged squared error within each date, then
weighted the three dates equally. Lower is better. A positive
saving means motion error minus updated error is above zero.
None of the 300 scores tied. Each row summarizes 100 clock cuts.

| Model | Gains | Losses | Savings ≥.01 | Smallest to largest saving | Gains with stricter turn |
| --- | ---: | ---: | ---: | --- | ---: |
| Pace | 49 | 51 | 5 | −.003051 to +.024544 | 21 |
| Path | 50 | 50 | 5 | −.002938 to +.025161 | 21 |
| Dive | 49 | 51 | 5 | −.002392 to +.024322 | 21 |

A complementary summary gives each scored time equal weight
**within** date before averaging dates. The entries below are
motion error → error with the mark. These small average gains
depend on May. The last column lets each date contribute its
own least or most favorable observed saving with fits held fixed.
These are sensitivity bounds, not confidence limits or refits.

| Model | Gulf | April | May | Equal dates | Bounds |
| --- | --- | --- | --- | --- | --- |
| Pace | .045120 → .046626 | .021122 → .021162 | .300050 → .292962 | .122097 → .120250 | −.004929 to +.027206 |
| Path | .043782 → .044939 | .018698 → .018704 | .303220 → .296290 | .121900 → .119978 | −.004678 to +.026341 |
| Dive | .044058 → .045036 | .018691 → .018694 | .304580 → .297872 | .122443 → .120534 | −.004166 to +.024322 |

## What the favorable clocks have in common

All 15 savings of at least .01 are passes 286–300. Each uses
one May decision, at 2685, 2688, 2691, 2694 or 2697 s. All reach
the same depth extreme at **2727.52 s**. A candidate adult mark
at about 2517.11 calf-file seconds falls in all five windows.

- At 2697 s the window begins at 2517. The mark lies inside by
  only about .11 s. With Pace, error on this one May example
  falls from .838521 to .772070. The equal-date saving is .021828.
- At 2700 s the window starts at 2520. The mark is out. The
  same turn now has error .848645 under both rules. The average
  saving is −.000394. Other dates' windows and the trained
  probabilities also change with the cut. Within May the update
  disappears entirely. Hundredths of a second here locate a plot
  coordinate and cannot time a received click.

## Attempts to break the result

**Change the outcome.** Require at least 3 m further travel after
t and a finish at least 3 m behind the starting point. Keeping
the predictions fixed leaves 63 positive scores, down from 148.
The equal-date savings after counting each time once within date
are −.000089, +.000070 and +.000199 in model order.

**Change the comparison.** On the same May decisions a uniform
odds increase saves .012047, .010597 and .010310, more than the
mark in all three pooled comparisons. It increases error on the
other two dates. On common covered windows compare real marks
against impossible ones 60–120 s after t. For Pace, real and
future savings are −.001449 and −.001778 in the Gulf (2,446
decisions), −.000041 and zero in April (639), +.007627 and
+.001688 in May (171). These controls leave calibration and
shared dive conditions plausible. No cut beats 95% of the
joint minute rotations on either calf date.

**Remove an animal or date.** With the upper Gulf track omitted,
positive scores fall to 34, 35 and 35 per 100. Without May they
fall to 18, 19 and 18. Only three passes (295–297) gain after
every date omission. They share the 294 s cut with just five
marked decisions. Omitting all four earlier May neighborhoods
leaves no saving of .01.

**Post hoc checks.** We [recorded these two checks](../../experiments/buzz-blocks-plan.md#two-diagnostics-after-inspecting-the-300-scores)
after seeing the concentration of gains. First remove only May
alarms within 300 s of 2728 s. All 15 original gains above threshold
fall below .01. **Thirty others now reach it.** Each has just one
remaining May example, always the turn at 11970.96 s. Removing
evidence can magnify a different single event when dates carry
equal weight.

Second, allow each date its own cut for counting support. Of
1,000,000 possible combinations, 17,017 would have enough marked
opportunities and marked turns. This is a census of scheduling
choices. It provides no new observations or scores. Choosing
one after seeing the turns would make the support test circular.

## Why no clock choice can pass

**The April calf rules out all one million schedules under the
existing test.** Even the 17,017 schedules with enough observations
cannot clear the timing control. We can show this without fitting
any new models. This [follow-up check](../../experiments/buzz-bound-plan.md)
was planned after the 300 scores.

On 24 April, [six clusters of adult feeding clicks](../../SOURCES.md#s300r-receiver-search)
appear on calf A's recorder. Among the 639 eligible three-second
times, 11 had a cluster in the prior window. Ten forecasts ended
in a reversal. **None did both.** Increasing the predicted chance
of turning only on marked windows can only leave April error
unchanged or make it worse. This holds for any starting probability
based on prior slowing, even if the other dates use different clocks.

The [test set in advance](../../experiments/buzz-blocks-plan.md#falsification-and-stopping)
also requires the real timing to beat over 95% of shifted versions
on every scored date. Here is what limits that comparison.

1. April always contributes 3–9 forecasts. Each looks for a mark
   in a 60 s window starting three minutes before the forecast.
2. Shift the six clusters together by 60, 120, …, 16,740 s around
   the 16,793 s record. Each cluster can land in a given half-open
   window at most once. Even the gap around the end between the
   last and first shifted positions is 113 s.
3. At most 6 × 9 = 54 of 279 shifts can touch any window.
   **At least 225 shifts leave the forecast unchanged.** They
   all tie or beat the observed update. At most 54 could lose
   to it. The rule requires at least 266. Direct enumeration
   found 227–261 empty shifts, depending on the cut.

**Could the three-second grid have hidden a turn?** Checking every
tenth of a second on this calf gives 19,171 eligible times. The
291 turning windows come from just two runs of forecast times,
2084.4–2092.1 and 11017.1–11038.3 s. At the nearest approach, the
window ends at 1972.1 s and the first cluster begins near 2822.7 s.
Even placing each marker anywhere in its visible cluster and allowing
another 20 s of timing error leaves a gap of over 830 s. Every one
of the 3,000 native offsets still has 3–9 decisions.

This rules out rescuing this upward adjustment by changing the
clock or the fitted movement probabilities. It cannot rule out a
response to an unmarked train, a different lag or a different
whale. Empty means no plotted mark. The [recording check](../../SOURCES.md#s300v-what-can-be-verified)
did not establish caller identity and direct arrival on a new pair.
[Reproduce the bound](../../experiments/README.md#checking-every-clock).

**Stop here.** Changing clocks on these plots cannot verify what
reached B. The [Atlantic source check](../../SOURCES.md#s300d-atlantic-archives-and-azores-tags)
gives coarse search windows for the original paired audio. Obtain
both streams, the sound audits and the pressure calibrations before
testing the [frozen prediction](../../experiments/buzz-slowing-plan.md)
on an untouched encounter.
