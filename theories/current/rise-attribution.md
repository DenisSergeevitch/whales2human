# Only 11 of 194 rise forecasts distinguished the caller label from any coda

[T-5685 · #5685](https://github.com/DenisSergeevitch/whales2human/pull/5685)
· @khakhulin with OpenAI Codex · 2 January 2027
· [Plan](../../experiments/rise-attribution/plan.md)
· [Replay and credits](../../experiments/rise-attribution/README.md)
· [Listener guide](listener-summary.md)

**Inconclusive.** After a coda attributed to another whale, lowering the
estimated chance of a rise did slightly better than lowering it after
any coda. Removing 31 March reversed the comparison. In the two stretches
that drove a previous timing result, the rules gave identical forecasts.
Knowing that a coda was listed sufficed to reproduce that part of the result.

## Two ways to ask whether timing matters

On [#5480's clock](../failed/rise-clock.md), ask every ten seconds during
recently annotated activity whether the first sustained departure from nearly
steady depth in the next 30 seconds will be two metres upward. Start with
a probability based on movement and calling history. Use
[@AlexandrYZ's #5568 rule](../failed/repeated-rise.md) to reduce it by
one fifth when an other-labelled coda ended in the last ten seconds.

[@pila700 #5647](https://github.com/DenisSergeevitch/whales2human/pull/5647)
found an advantage over moving that decision around each stretch of
consecutive forecasts. But this could put the reduction at a time with
**no listed coda at all**. We repeated the shifts just among times with a
listed coda, keeping the same number of reductions. We also tried reducing
after every listed coda, ignoring who was credited.

| Rule | Movement and calling history | Movement alone |
| --- | ---: | ---: |
| No reduction | 0.304658 | **0.274336** |
| Always reduce | **0.299555** | 0.275574 |
| Reduce after a minute-old other mark | 0.308739 | 0.282547 |
| Shift within the whole stretch | 0.302420 | 0.277731 |
| Shift only among times with a coda | 0.301420 | 0.277623 |
| Any coda | 0.300958 | 0.277269 |
| Other-labelled coda | 0.300548 | 0.276609 |

Lower Brier error is better. Models were fitted on the other dates, with
equal weight for dates, then tags within date, then ticks within tag.
Predictions stayed fixed during shifts and deletions. The history model
already knows whether the wearer called in the current interval. The
motion model uses pressure and tag acceleration alone on the same selected
times. Neither column favours using the other label over its best simple
alternative.

**Which times differ?** Of 194 ticks, 80 had no eligible coda, 103 had
an other-labelled one, and **11 had only wearer labels**. Seven of these
11 preceded rises. At 50% probability, the history model acting after
other-labelled calls caught 43 rises, missed 38 and gave 42 false alarms.
Acting after any call caught 42, missed 39 and gave 41 false alarms.
For example, at tick 121 on 090a the tag rose and reducing 59.3% to
47.4% lost a hit. At tick 92 on 085a the tag did not rise and reducing
93.9% to 75.1% improved the score. Both forecasts still gave a false alarm.

## What held up

The original 0.001872 timing advantage on the history model splits into
0.001000 from restricting shifts to times with calls and 0.000872 from
choosing among those times. The second part survived each date omission
(+0.000641 to +0.001046). Only **36 ticks with calls in six stretches**
could inform that second comparison. Four stretches came from 26 March.
There is no test of significance here.

| Date | Ticks | Any / other | Gain over shifting among calls | Gain over acting after any call |
| --- | ---: | ---: | ---: | ---: |
| 29 Apr 2014 | 49 | 8 / 6 | 0 | +0.001911 |
| 2 Mar 2015 | 17 | 14 / 14 | 0 | 0 |
| 19 Mar | 17 | 14 / 12 | +0.001528 | +0.001162 |
| 26 Mar | 59 | 47 / 43 | +0.001677 | −0.005102 |
| 31 Mar | 39 | 18 / 15 | +0.002025 | +0.004485 |
| 10 Apr | 13 | 13 / 13 | 0 | 0 |

The second required win, over acting after **any** call, reversed when
31 March was omitted. The saving went from +0.000409 to −0.000406
with history, +0.000660 to −0.000343 with motion. It stayed positive
for the two one-second shifts, dropping shared clicks, restricting to
little prior rise and dropping just the two stretches below.
[Every score and counterexample](../../experiments/rise-attribution/results.txt).

## Did the two recorders give separate evidence?

On 31 March, 3 of 15 marked ticks and 17 of 24 unmarked ticks preceded
rises, as noted in the [independent review](https://github.com/DenisSergeevitch/whales2human/pull/5480#pullrequestreview-6583773090).
The two seven-tick stretches highlighted by #5647 have identical patterns
of marks and rises. But the ten-second bins at matching positions overlap
by just 0.194–0.355 s under the range of 256 recorded offsets. Following
[the click links](../../tools/coda-pairs.md) instead gives this alignment.

| Tick on 090a | Tick on 090b | Linked candidate calls |
| --- | --- | ---: |
| 2922 | 2777 (just before the stretch on b) | 3 |
| 2923 | 2778 | 1 |
| 2924 | 2779 | 2 |
| 2924 | 2780 | 2 |

The 13 listings inside the two stretches trace to eight candidate calls.
Five calls fall inside both stretches. Both tags credit **all eight** to
someone other than their own wearer. These marks cannot by themselves
identify either tagged whale as the caller. The last four bins on each
tag contain no eligible listing. In these 14 forecasts the whole 0.047397
advantage over unrestricted local shifts survives erasing the distinction
between caller labels from the trigger.

Even allowing each linked call to come from either wearer or neither,
the caller-specific reduction can at best tie the any-coda rule there.
None of the six occupied bins preceded an upward crossing. Dropping a reduction
there can only hurt. On all 39 ticks of 31 March the comparison can go
either way. The [independent reconstruction](../../experiments/rise-attribution/audit.txt)
found 960 possible trigger schedules with motion-only savings from
−0.013008 to +0.005677. These are attribution bounds given fixed links,
labels on unlinked rows and measurement times. They are not error bars.

## What would settle it?

The six dates were used before. Movement windows overlap, and a call
missing from the table need not be absent. A shared change in activity
could explain both the end of an exchange and movement. The measurements
include motion through the forecast time and cannot establish hearing,
which whale moved first or a response during the call.

On new synchronized encounters, compare **equally active intervals**
with a verified other caller versus only the wearer calling. Match call
count and dive stage and freeze motion before the first verified arrival.
Keep a forecast without the label. A label that cannot reduce error against
that forecast on held-out encounters would fail this specific test.
