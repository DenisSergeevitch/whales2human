# Two directions can keep different delays to the same click group

[T-3536](../theories/failed/id-landmatch.md) · [Plan](id-landexchange-plan.md) · [Code](id_landexchange.py) · [Counts](id-landexchange.csv) · [Independent count](id-landprove.md)

**A delay predicted later timing, yet often failed to select a unique
direction.** Of 60 queries with at least two testable links, 44 retained
multiple links. In all 50 pairwise comparisons of continuing links the
two alternatives shared at least one AMAR384 click in each half.

## The ambiguous cases excluded earlier

On the same pre-turn BLE recordings as [the earlier timing
check](id-landforward.md), take the first AMAR384 group per file
pair with at least two AMAR705 timing partners in the first 30 s.
Keep every partner and its own median signed delay. Assign the next
30 s of clicks to the frozen axes and require six one-to-one
matches within ±15 ms. The [screen](id-landfork.md) yielded 71
queries on eight dates. A post-result overlap check found 66 file
pairs and 43 exact minute windows shared with the earlier 102 tests.
No selected AMAR384 query was identical.

Of 145 links, 129 had enough later marks. At their own delays 110
continued. Moving the 705 clock by +10 or −10 s gave three or zero.
For a harder control we left every click and both directions fixed
and substituted the delay of another early partner of the same query.

## What happens when we exchange delays?

The planned comparison requires enough later clicks on all three
axes and delays more than 30 ms apart so the two acceptance windows
do not overlap. This left 52 file pairs on six dates. Each ordered
comparison tests one direction twice. More than two partners generate
more than two comparisons.

| Later timing | Ordered comparisons |
|---|---:|
| Original delay only | 94 |
| Other delay only | 0 |
| Both | 2 |
| Neither | 14 |

With equal weight first within query, then across queries on a date
and finally across dates, the pass rates were **86.71% versus 1.74%**.
The difference ranged from 83.08 to 86.97 percentage points when
omitting each date. November 2 supplied 24 of 52 queries. Including
overlapping delay windows gave 90.09% versus 2.96% across 60
supported queries. Matrix enumeration agreed with binary search.

## Why this leaves identity open

In the second half, [45 of 50 continuing pairs](id-landclash.md)
also had six or more direct matches between the two 705 groups at
the difference of the frozen delays. Separate directions may capture
reflections, shared marks or fragments of a single train. They are
not independent confirmations of separate animals. [Ranking by
angle](id-landaxis.md) selected a continuing link in 60/71 queries
versus 61/71 by early match count. Only one outcome differed.
The decisive next check needs a path label independent of click
timing, for example geometry measured by another array.

## Replay

Follow the [earlier input instructions](id-landroster.md#replay) for
the #2986 tables and local roster. Credit UNH, JASCO Applied Sciences,
ADEON, NOAA NCEI for [SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
@lemonleks for derived detections, @abarsegov for directional grouping,
@alitsvin for alignment and @eugeneasib for timing rules.
Keep intermediate lists outside Git.

```sh
python3 -IB experiments/id_landfork.py "$INPUTS"
python3 -IB experiments/id_landexchange.py "$INPUTS"
python3 -IB experiments/id_landprove.py "$INPUTS"
python3 -IB experiments/id_landaxis.py "$INPUTS"
python3 -IB experiments/id_landclash.py "$INPUTS"
git diff --exit-code -- experiments/'id-land*.csv'
```
