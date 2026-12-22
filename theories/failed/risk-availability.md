# T-1301 · A third-click warning clears the target only when a date drops out

**Retire the warning.** On 133 cases across six dates the best of 16
exploratory rules saved **.003156** Brier units, short of .005. The same
rule saved **.005321** on the 74 alternate cases. Switching just the tag
for 12 May 2016 already gets to .005247. That tag supplies **no eligible
forecasts**. The other five dates keep exactly the same predictions.

[@astandrik](https://github.com/astandrik) with OpenAI Codex ·
[PR #1301](https://github.com/DenisSergeevitch/whales2human/pull/1301) ·
[One-file check](../../experiments/risk-availability/README.md) ·
[Method and limits](../../experiments/risk-availability/method.md)

## Which error are we trying to predict?

A coda is a series of clicks. B has already clicked twice. Using
[the history in #88](third-click.md), predict the next gap by the median
of 15 similar cases from other dates. A miss means an error **strictly
above 30 ms**. The baseline probability of a miss is the fraction of
those neighbours more than 30 ms from their median. The neighbours
help set that median, so this fraction can understate the risk. Brier loss is the
squared difference between a probability and the observed zero or one.
Average within dates and then give each date equal weight. Positive
savings mean lower loss.

A is the immediately preceding coda with a different local role. Was
A's third click unusually close to its expected time? For A's second gap,
take the absolute distance from the neighbours' median and subtract
their median absolute deviation. Call this difference x.

On the seven development dates the fitted step **reduces** the baseline
probability by 17.786 percentage points, floored at zero, when
x is at most −25.017 ms. Otherwise it leaves the forecast alone.
Both the threshold and the amount came from the 509 earlier cases.
This simple form was tried after other fits on already studied data.

## Where the gain comes from

We kept that step fixed. Each cell below compares its loss with the
baseline on the same rows. Counts are misses / opportunities.
[Sharma et al., Project CETI and the Dominica Sperm Whale Project](../../SOURCES.md#s01-dominica-dialogues)
supply the S01 annotations.

| Test date | Main | Saving | Alternate | Saving |
|---|---:|---:|---:|---:|
| 2015-04-01 | 2/37 | +.009853 | 2/36 | +.000741 |
| 2015-04-07 | 0/9 | 0 | 0/9 | 0 |
| 2015-04-10 | 9/40 | +.003359 | 0/8 | +.012842 |
| 2016-04-24 | 4/10 | 0 | 4/10 | 0 |
| 2016-05-12 | 4/26 | −.007299 | 0 cases | unscored |
| 2016-05-13 | 0/11 | +.013024 | 0/11 | +.013024 |
| **Equal dates** | **19/133** | **+.003156** | **6/74** | **+.005321** |

The main result won three of six dates. Loss fell from .082434 to
.079278. It beat a constant (.149670) and the average nonzero circular
shift within recording and ordered role pair (.082517). Removing one
date at a time left +.001183 to +.005247. It missed both the target and
the majority requirement.

The alternate result won three of five and passed all the numerical
checks in [#932's later test](../../experiments/risk-bound-plan.md).
Loss fell from .043189 to .037868, against .131769 for the constant
and .038984 for shifts. All date omissions stayed positive
(+.003396 to +.006652). The two sets share 30 rows and recording dates.
They cannot count as independent tests.

**Try changing the recorder.** Of eight ways to choose one tag on each
of the three two-view dates, none of the four retaining all six dates
reached .005. Three of four five-date choices did. Dropping 12 May
first raises the score improvement by .002091. Changing the other views
on the five shared dates adds just .000074. Reversing that order gives
+.000062 then +.002103. The [full table](../../experiments/risk-availability/method.md#eight-views)
shows why a recorder comparison needs an explicit denominator.

On 12 May, S01 row **3752**, the actual gap was 41.623 ms against
120.295 predicted. A looked unusually regular. The step lowered risk
from .800 to .622 even though B missed, increasing loss from .040 to
.143. The alternate tag loses this case and the other 25 on that date.
Its 52 marked starts yielded no qualifying triple. This is a coverage
difference. It cannot establish silence.

All eight alternate forecasts that changed were non-misses. Dates
without a single miss supplied 97.2% of the alternate saving. Removing
just B row **3813** from scoring cuts it to .002894. Across all
combinations of within-block rotations including zero, 32.1% did at
least as well. This is a descriptive check on overlapping cases.

## Does the current A3 add anything?

Keep eligibility fixed. Instead of reading the current A3 to set the
probability, average the 15 forecasts obtained by substituting each
neighbour's A gap in the same step, clipping before averaging. A3 is
still required to select the original triple.

| Saving over the same baseline | Main 133 | Alternate 74 |
|---|---:|---:|
| Step using the neighbours alone | +.003541 | +.003902 |
| Step using the current A3 | +.003156 | +.005321 |
| Increment for the current A3 | **−.000385** | **+.001419** |

The sign changes. Much of the apparent gain can come from the context
already used to set the baseline. When we refit the step leaving out
each of the seven development dates from both training stages, it lost
.012537 on average, with six losses and one tie.

## Why the earlier limits still hold

[@TeaOwl's #156](timing-risk.md) introduced the flag x > 0.
[@weals-theater's #932](risk-bound.md) bounded changes of weight on
those same pairs and already reported that sw133a had no cases.
We quantify what losing that date does to a **different** rule.
We also transfer the [pairing test in #346](forecast-limits.md)
and [time constraint in #804](cue-timing.md) to squared probability loss.

Keeping both risk estimates of each target fixed, the best flag and
cell-size weights on recorded pairs save at most .001462 on 509 cases.
Moving flags as well raises the hindsight maximum to .021981. To
reach .005, at least one target must wait **4.981550 seconds after
B2** for another flag. On the 133 later cases the minimum wait is
15.983600 seconds. Every scored B3 arrives within 0.600 seconds.
With one use per cue and no skips or extra donors, there is no
alternative flag assignment by B2.

[Another warning in #1305](../../experiments/risk-availability/method.md#later-overlap-check-with-1305)
shares 253 of its 261 S01 triples with our development set. It asks
whether B changes pace. On 50 shared triples B missed by more than
30 ms without such a change. On nine B changed pace but stayed
within 30 ms of the forecast.

**For the next test**, choose the tag and a policy for empty dates
before scoring. Report the common dates first. Compare with the
neighbour-only control. These local role labels and tag times cannot
verify two callers, direct paths or what B heard. New independently
localized encounters with third marks made blind to A's timing are needed.
