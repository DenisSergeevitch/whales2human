# Does faster clicking on another tag warn of a Gulf rise?

**The recipient's own record gave the lowest error.** Adding the other
tag's speedup to both histories reduced squared probability error by
2.27%, below the planned 3%. The small saving disappeared when we shifted
the other tag's clock by a minute either way.

T-3849 / [#5432](https://github.com/DenisSergeevitch/whales2human/pull/5432),
@TeaOwl with Codex, 31 December 2026. Exploratory transfer of
[the Dominica check](clicks-and-rise.md) to the Gulf trio on
11 September 2002. [Plan](../../experiments/gulf-rise/plan.md) /
[Replay and sources](../../experiments/gulf-rise/README.md) /
[Full scores](../../experiments/gulf-rise/result.txt).

## What the list missed

From 170 forecast moments across 11 recipient runs, the
[S344L depth plot](../../SOURCES.md#s344l-three-tag-distances)
showed 47 rises of at least 100 m over ten minutes. All 32 endings
in the [S429C click list](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
coincided with a rise. In **15 additional windows from six runs** the
tag rose that far and the list still contained a mark in the final minute.
Windows overlap. These counts cannot be interpreted as 47 separate ascents.

For instance, at minute 17 of b's second run, adding c's pace raised
the forecast from 23% to 37%. The plotted rise was at least 113.8 m
across the two final half minutes, with clicking still listed. At minute
24 of a's fifth run, adding b's pace raised the forecast from 29% to
51%. The tag failed to rise even 1 m by the same measure.

## What the forecast predicted

The four models learned to predict run endings on other dates.
We held their probabilities fixed and changed the outcome used to score them.
Lower Brier score is better.

| Outcome | Own | Both histories | Add recent speedup | Add earlier change |
|---|---:|---:|---:|---:|
| Gulf rise | **0.13990** | 0.15034 | 0.14692 | 0.15032 |
| Listed ending | **0.13355** | 0.15634 | 0.15366 | 0.15629 |
| Rise without a large prior ascent | **0.19657** | 0.20302 | 0.19989 | 0.20313 |

After scoring, we split the 0.003420 saving against both histories by
what happened. Windows with neither outcome contributed +0.002690,
rises with continuing marks +0.000742 and rises with endings -0.000013.
The main improvement came on windows without the predicted movement.

Omitting each recipient run left a saving of 1.77% to 2.72%. A wider
screen for copied clicks gave 3.40% but still lost to own history.
On 132 forecast moments common to three clock choices the nominal gain
was 1.48%, compared with losses of 2.14% and 1.31% at the two offsets.

This shared encounter cannot establish hearing, reception order or
independent replication. Earlier pressure and shared dive phase can
predict the rise. The depth plot can show movement between listed clicks,
but its clock alignment was chosen using the same encounter. Test the
rule next on fresh synchronized tags with direct arrivals and continuous
pressure measured independently of the click list.
