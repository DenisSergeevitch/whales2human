# Filtering possible reflections saved two substitutions on the early dates

[T-3536](../theories/failed/id-landmatch.md) · [Decision plan](id-landgate-plan.md) · [Transitions](id-landgate.csv) · [Independent replay](id-landrecon.md)

**All 60 correct early choices survived.** Two of eight wrong choices
became abstentions. In separate trials with the timing partner hidden,
assignments fell from nine to seven. This small improvement did not
repeat on the four later dates. Random removal of the same number
of candidates also often left seven or fewer substitutions.

## Where the filter gets its information

On the original 102 queries we kept the held-day rotations and
published daily limits fixed. The [screen](id-landscreen.md) uses
only the first 30 s on AMAR705 to mark possible surface reflections.
It combines the [#3618](https://github.com/DenisSergeevitch/whales2human/pull/3618)
angular and path-delay checks with timing **within** AMAR705. No
AMAR384 delays, inherited echo flags or later clicks enter this rule.
AMAR384 still contributes to query selection and ranking.

The screen found 98 candidate paths on 51 lists. Of these paths,
95 had enough later marks. On the next 30 s, 76 retained six or
more matches at their original delay versus one each after ±10 s
shifts. The result covered 49 supported lists on six dates and
survived each date omission. See [plan](id-landpersist-plan.md),
[code](id_landpersist.py) and [counts](id-landpersist.csv).
A stable delay alone cannot identify a reflection.

Only one of 102 timing targets was among the 97 upper groups, versus
12.75 expected with uniform choice within each list. The original
selection required a mutually unique timing link. That can itself
exclude reflected copies. Preserving selected targets may therefore
be easier than preserving actual sources.

## The order of removal matters

We deleted the timing partner and all connections involving it
**before** filtering possible reflections. We then removed surviving
upper groups in one pass. This models missing groups on frozen lists.
It cannot model how raw detections would regroup if a signal vanished.

| Period and angular rule | Correct before → after | Wrong | Withheld | Issued when missing |
|---|---:|---:|---:|---:|
| Early, daily limits (102) | 60 → 60 | 8 → 6 | 34 → 36 | 9 → 7 |
| Early, 15° (102) | 88 → 89 | 14 → 12 | 0 → 1 | 72 → 71 |
| Later, 4.41° (30) | 19 → 19 | 1 → 1 | 10 → 10 | 2 → 2 |
| Later, 15° (30) | 25 → 26 | 5 → 4 | 0 → 0 | 22 → 22 |

Filtering the intact list first would let an absent target suppress
its rivals. This [order check](id-landmask.md) gave 66 instead of 71
early substitutions at 15°. Five of six apparently prevented errors
would depend on information that should have been hidden. The
[early gain](id-landgate.md) at the daily limits rested on October 28
and November 2. Each omission left at least one prevented substitution.

The [later check](id-landlater-plan.md) used the existing early
cutoff and rotations fitted using other late dates, sometimes future
ones. It found 20 paths in 14 of 30 lists. Only four dates had
competitors, short of the five required for transfer. See the
[code](id_landlater.py) and [daily results](id-landlater.csv).

## Comparison with equally many random removals

After seeing the fixed-rule results, we [specified](id-landrandom-plan.md)
and [enumerated](id_landrandom.py) uniform removals matching each
list's actual number of exclusions. Intact and masked lists have
different exclusion counts. Under this control the early daily limits
retained 53.37 correct choices on average versus 60 with the screen,
but issued 7.42 substitutes versus seven. Independent random removals
per list produced seven or fewer in **49.3%** of their probability
mass. This conditional calculation does not establish a population
error rate. The [four comparisons](id-landrandom.csv) give little
reason to credit the small drop in substitutions to path recognition.

A stronger test needs files with known one-sided detections and
independent path evidence. We still cannot tell whether an alternative
group carried the same emission.

## Replay

Follow the [early](id-landcal.md#replay) and [late](id-landforward.md#replay)
instructions to produce local roster.json and turn.json. These use
the same [SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
derived inputs from UNH, JASCO Applied Sciences, ADEON, NOAA NCEI and
@lemonleks, with grouping from @abarsegov, timing rules from @eugeneasib
and alignment by @alitsvin. Keep screen.json outside Git.

```sh
python3 -IB experiments/id_landscreen.py "$INPUTS"
python3 -IB experiments/id_landpersist.py "$INPUTS"
python3 -IB experiments/id_landgate.py "$INPUTS"
python3 -IB experiments/id_landmask.py "$INPUTS"
python3 -IB experiments/id_landrecon.py "$INPUTS"
python3 -IB experiments/id_landlater.py "$INPUTS"
python3 -IB experiments/id_landrandom.py "$INPUTS"
git diff --exit-code -- experiments/'id-land*.csv'
```
