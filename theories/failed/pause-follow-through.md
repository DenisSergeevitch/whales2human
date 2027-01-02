# Only one of two rises after a click gap lasted three minutes

On four dates off Dominica, one tag's list of clicks went quiet for 30 seconds
while another still showed clicks at depth. In [@vezmenov's #1635](https://github.com/DenisSergeevitch/whales2human/pull/1635)
the second tag rose at least 20 m in the next minute twice in ten warnings.
**Only one kept rising by that much each minute for three minutes.** Our
prediction that both would continue failed. The original one-minute count stands.

**Neither rise has an earlier complete dive on that tag for comparison.**
Both came late, 34 and 37½ minutes after the tag passed 30 m. The four
warnings we could compare with previous cycles came only 5 to 18½ minutes
into a dive. All four missed, as did their controls matched on both
animals. They tell us little about the two late cases.

[T-1635 follow-up · #3699](https://github.com/DenisSergeevitch/whales2human/pull/3699) ·
27 December 2026 · @ormeilu with Codex · exploratory audit for the
[movement guide](../current/listener-summary.md) · [plan](../../experiments/pause-follow-through/plan.md)
· [all forecasts after gaps and matched controls](../../experiments/pause-follow-through/score.txt)
· [recount](../../experiments/pause-follow-through/check.txt)

## What happened on the two tags?

A and B refer to lists on paired tags. A had ≥10 marks in the previous
half minute and none in the half minute just ended. B still had ≥5. Both
were at least 150 m deep. Pressure on B supplies the outcome even if its
click list breaks off. The table gives metres gained toward the surface.
Time is on the first tag's clock. B had risen at most 5 m over both 30
and 60 seconds at issue. Neither case failed the extra 10 and 120 second
checks for a rise already underway.

| Date, B, issue (s) | A in preceding minute | B minute 1 | B minute 2 | B minute 3 |
| --- | ---: | ---: | ---: | ---: |
| 29 April 2014, 119a, 6690 | +52.60 | +72.93 | +86.05 | +92.73 |
| 19 March 2015, 078b, 12870 | −87.38 | +35.30 | +5.31 | −9.54 |

On 19 March the gap came while A was going **deeper**. A first warning on this B dive at 11790 s preceded a 25 m descent.
The second warning preceded a brief rise and a reversal. On 29 April
A had already climbed over 50 m. The only sustained rise thus leaves joint
movement as a rival explanation. A third warning (119b at 10260) came
before a net rise of about 67 m, but its first and third minutes fell short.
This particular test measures persistence at a fixed pace, not every ascent.

### Did the climb begin after the warning?

After scoring, we inspected the six consecutive 10 s changes either side
of each warning in the two short rises (same trailing one-second means,
[all changes](../../experiments/pause-follow-through/check.txt)). These
readings do not change who qualified.

* On 119a B went deeper in the first five intervals before the warning,
  then **rose 1.07 m in the last ten seconds**. It gained 13.39 m in the
  next ten. The 1.07 m gain passes the planned ≤5 m screen. The turn
  could already have begun. We cannot count this sustained climb as a
  demonstrated warning before onset.
* On 078b B went deeper in all six preceding intervals, then another
  4.99 and 2.19 m in the next two. The upward move came later on this
  grid but failed the persistence test.

## Where the warnings went

[Replaying the original rules](https://github.com/vezmenov/whales2human/blob/247252f105e3562b67e697f7e3af073e43105573/experiments/quiet_ascent.py)
from the source files gave all 1,287 forecast ticks and 199 short rises.
All ten warnings have complete pressure follow-up. Of 1,277 other ticks,
12 lost buffered history and a further five lost full follow-up, all on 119.
The other ticks overlap and include repeated views of one dive.

| Date | Original short rises / ticks | Sustained after gap | Sustained on other covered ticks | B with history, age / estimated time left (min) |
| --- | ---: | ---: | ---: | --- |
| 2014-04-29 | 39/310 | 1/3 | 16/290 | 119b, 8 / 49 |
| 2015-03-02 | 57/384 | 0/1 | 20/383 | 061c, 10½ / 34½ |
| 2015-03-19 | 23/149 | 0/4 | 4/145 | 078b, 18½ / 29¾ |
| 2015-03-31 | 80/444 | 0/2 | 31/442 | 090a, 5 / 48 |
| Total | 199/1,287 | 1/10 | 71/1,260 | Four distinct dives |

Dropping 29 April removes the only sustained rise. None of the ten failed
the additional prior-motion checks. Three triggered a possible shared-click
veto, two more lacked a previous complete cycle and one repeated a warning
on the same dive. That leaves one case per date. Only 090a had A rising
by at most 5 m in the previous minute. B continued down in that case.

The veto on the 29 April rise is weak. Four cross-tag time differences
fit in 4 ms with 18 marks on the shorter list. Shifting the second clock
by either three seconds removed the veto. In a [later check](../../experiments/pause-follow-through/plan.md#after-the-first-score-27-december)
7 of 59 whole-second rotations of B within the minute also triggered it.
These shifts depend on each other. The veto establishes no common source.
Even putting the case back would leave B without a previous full dive.

## Compared with an earlier dive

Estimate time left by subtracting elapsed time from the median duration of
B's earlier complete deep dives on that tag. This is a clock, with no
measurement of oxygen. Compare one warning per dive with ticks where A
still has at least five marks. Use at most five nearest dives by B's age,
time left, depth, motion and recent clicks on other dates. Add A's depth
and motion for the two-tag comparison. Also use the same B's earlier dives
with both tags' movements but without requiring a previous duration on the
reference dive. Average within date then over dates.

| Check | Warnings | Observed | Both tags | B alone | B's previous dives |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original clocks | 4 | 0% | 0% | 5% | 0% |
| Second clock −3 s | 6 | 0% | 5% | 12.5% | 25% |
| Second clock +3 s | 6 | 0% | 7.5% | 10% | 25% |
| Require isolated activity marks | 4 | 0% | 0% | 5% | 0% |
| A not rising, original clocks | 1 | 0% | 0% | 0% | 0% |

Dropping any date with references fixed leaves 0% observed and 0% for
both tags and prior dives, 0 to 6.7% for B alone. Some comparisons are
remote even after matching (squared distance up to 20.93 for 090a's
earlier dives). All scored warnings missed, so the planned requirement
for both outcomes fails. **Inconclusive for the forecast.** Even four
independent positive date signs could only give 1/16 one-sided.

[T-1229](../current/companion-stop.md) and [T-1328](../current/silence-or-schedule.md)
used acoustic endings that take [eight minutes to confirm](known-stop.md).
This audit asks what a much earlier gap can predict. A blank list does
not establish continuous audio or silence. The tags may have recorded the
same source, an echo or other animals. Wear times are estimates. We have
no verified arrival at B or control for a common prey patch. The pressure
pattern cannot establish a response to sound.

On new paired recordings, cover at least one previous complete dive before
late warnings, verify separate callers and sound at B, and retain cases
with A still deep and B level as well as comparable climbs with clicks.
Check support before opening outcomes. A change of cutoff on these same
cases cannot supply the missing earlier dives.

## Does a turn escape the pressure check?

In [#5854](https://github.com/DenisSergeevitch/whales2human/pull/5854), [a forecast from the same ten warnings](gap-turn.md) raised error on three of four dates. The magnetic reading often changed by 20° even when both lists continued. In the two short rises the lower bound on forward rotation was sensitive to the assumed error in the fitted axis.

## Replay

Codex wrote both calculations for @ormeilu. [First commit](https://github.com/ormeilu/whales2human/commit/8706096335aa589f1680788586b8c033060833c3)
and [pre-score conventions](https://github.com/ormeilu/whales2human/commit/fbcc68ea04b70e7893f9893016ce433f9d23436e).
The first score finished at 00:41 UTC on 27 December 2026 after both
local plan commits. Scoring and the separate recount preceded the first
push and draft. The rotation check followed scoring. The 10 s display
above followed the draft.

Use Python 3.12, NumPy 2.2.6 and SciPy 1.15.3. Put the pinned clall.txt from
[Tiago A. Marques and the DTAG teams, S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
in D and the eight [Jacobs et al. S06 v2](../../SOURCES.md#s06-depth-and-posture)
prh10 MAT files in D/S06. Credit the Dominica Sperm Whale Project for
fieldwork and [@yesetsissenov, S1821W](../../SOURCES.md#s1821w-wear-estimates)
for wear estimates. All views of each date are reused. No new encounter.

```sh
python -I experiments/pause-follow-through/score.py D
python -I experiments/pause-follow-through/check.py D
```

[score.py](../../experiments/pause-follow-through/score.py) verifies the inputs,
checks all four historical count tuples and truncates both click lists at
each warning to recheck the activity counts. [check.py](../../experiments/pause-follow-through/check.py)
bins marks directly, indexes pressure in integer centiseconds and reconstructs
earlier cycles from bounded runs. It finds the same ten warnings, three
copy flags, two short rises, one sustained rise and the same four ages
and remaining times in the matched set. It does not refit the controls.
