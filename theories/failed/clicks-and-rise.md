# Does faster clicking on one tag warn that the other whale will rise?

[T-3849](https://github.com/DenisSergeevitch/whales2human/pull/3849) ·
27 December 2026 · @khakhulin with OpenAI Codex · exploratory ·
[Plan](../../experiments/clicks-and-rise/plan.md) ·
[Credits, inputs and replay](../../experiments/clicks-and-rise/README.md)

**The whale's own history gave the lowest probability error.**
There is a useful distinction between what we can hear and what we
can measure. In 104 of 105 windows where a click run ended, the tag
also rose at least 100 m. But in **37 more windows the tag rose
that far and the list still showed regular clicks in the final minute**.
Those 37 observations come from just 15 runs.

## Hold the forecast fixed and change what we measure

[@Waland2's T-3348](paired-hunt-pace.md) asked if a speedup on tag A
warned of the end of a run of hunting clicks on B within ten minutes.
We reproduced all 777 forecast pairs across eight dates. Adding A's
speedup to both histories saved 0.84% of mean squared probability
error. Only 37.178% of that small saving came from timing within
pairs of runs, as [@ormeilu found](within-hunt-warning.md).

Would a warning about the list also predict movement?
We kept those probabilities and compared them
with pressure on **the same five paired Dominica dates** where we had
both records. All 340 eligible forecast windows on those dates had
full pressure coverage. They come from 39 B runs on ten tags.
The other 437 pairs contributed to the earlier model, never to the
movement score. [Click lists](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
carry depth at clicks. [Continuous pressure](../../SOURCES.md#s06-depth-and-posture)
also measures the intervening movement, including after clicks stop.
These are reused dives and can share the same sensor.

We issued at a listed B click. A's speedup compares typical intervals
in two successive minutes ending 90 seconds before issue. A run ends
at its last listed mark before a gap of at least eight minutes.
A rise means B's median depth in **each half of the final minute**
was at least 100 m shallower than in the 30 seconds before issue.
This defines a net change. It does not date the start of a climb
or establish surfacing.

| Date | Forecasts | Neither | Rise only | End only | Both | Gain for rise from adding A's speedup |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 29 Apr 2014 | 54 | 29 | 6 | 0 | 19 | +0.001286 |
| 2 Mar 2015 | 63 | 40 | 2 | 1 | 20 | +0.002485 |
| 19 Mar 2015 | 14 | 13 | 0 | 0 | 1 | −0.000376 |
| 31 Mar 2015 | 140 | 80 | 22 | 0 | 38 | −0.001338 |
| 1 Apr 2015 | 69 | 36 | 7 | 0 | 26 | −0.001442 |
| **All** | **340** | **198** | **37** | **1** | **104** | **+0.000506** |

These are overlapping windows. Twenty-nine runs contributed end
windows and 34 contributed rises. March 31 and April 1 form one
block, with 209 forecasts and 29 of the 37 rise-only windows. Each
of four blocks gets equal weight. No fit used the block it scored.

We [checked after seeing this split](../../experiments/clicks-and-rise/check-plan.md)
whether a gap bridged by the run definition explained the 37.
Every one had at least ten adjacent intervals of 0.25 to 2.50 s
on B in **each** of the final two half-minutes. Twenty-eight remained
after the wider screen for possible copies, eleven after excluding
prior upward steps, considered separately. This is evidence of
listed activity. It cannot tell us that B produced each click or
was still chasing prey.

## What did the companion add?

Mean squared probability error on the same 340 windows, lower is
better. Own includes B's elapsed hunt time, prior runs, recent
depths and click pace. Both adds the corresponding history of A
with its pace pooled. The last two columns add its change of pace.

| Target and training | Own | Both | Both + recent | Both + two minutes older |
| --- | ---: | ---: | ---: | ---: |
| End, trained on ends | **0.095628** | 0.103677 | 0.102945 | 0.103698 |
| Rise, same predictions | **0.135706** | 0.142238 | 0.141732 | 0.142292 |
| Rise, trained on rises with continuous history | **0.117512** | 0.137242 | 0.138381 | 0.136560 |

The first comparison saved 0.706%. Scoring the same predictions
on rises cut that to **0.356%**, below the planned 3%. For each
row, switching the target changes the saving by twice the change
in predicted probability times the change in outcome. The 37 rises
without endings cost 0.000505. The one ending without a rise
restored 0.000279. At a 0.5 cutoff the cue fixed two mistakes
and introduced two, leaving 78. For example, on April 1 at minute
29 of 091b run 3 it raised 0.400 to 0.501. Neither event followed.

The probabilities trained on endings may be poorly calibrated
for movement. Fitting **directly on rises**, adding the past six
minutes of continuous movement, the recent speedup raised error
by 0.830% against Both. At 0.5 the four models missed 70, 67,
68 and 67 cases. Lowest probability error and fewest misses can
select different models.

Was the full model carrying too many features of A? In the
[follow-up](../../experiments/clicks-and-rise/check.txt), adding
**only** its speedup to Own gave 0.117589 versus 0.117512.
The older change gave 0.117800. Recent reduced the miss count
from 70 to 69 but slightly worsened the probability score. Dropping the
largest block reversed that small loss.

## How fragile is the warning?

* Across all 256 ordered resamples of four blocks, the middle 95% of
  the transferred gain ran from −0.000874 to +0.001885. For the
  pressure refit it ran from −0.002890 to +0.000169. These describe
  sensitivity with fixed fits. Four blocks cannot establish a
  population limit.
* Omitting March 2 turned the transfer saving into a 0.105% loss.
  Omitting the largest block gave a 0.904% saving. On the 97
  forecasts without a preceding one-minute step up of 20 m or more,
  the speedup cost 0.559%. Movement already in progress matters.
* On 317 common forecasts, moving A's listed times three seconds
  earlier changed the speedup sign 14 times and turned a 0.297%
  saving into a 0.096% loss. Three seconds later gave a 0.417%
  saving. Ignoring the [11.23 s skip](next-click.md#a-clock-that-is-11-seconds-off)
  in 091a's pressure record changed one rise label.
* [Full accounting](../../experiments/clicks-and-rise/results.txt).
  Of 3,276 candidate ticks across all dates, 208 lacked a trigger,
  944 failed B's history, 1,014 failed A's, 230 lacked depth
  separation and 42 matched possible copies. Short list follow-up
  removed 27 speedups and 34 other rows. A much wider search for
  copies left 228 of the 340 movement cases. The transferred saving
  was still only 0.475%.

Retire this speedup warning. The [listener question](../current/listener-summary.md)
remains open. Depth separation supports different tag paths, but a
tag can record another whale's clicks. Shared prey, detection gaps
and ongoing ascent remain alternatives. No sound arrival at B was
verified. The next test needs fresh paired dives with clicks
assigned independently of timing, continuous pressure and a forecast
issued before the climb begins.
