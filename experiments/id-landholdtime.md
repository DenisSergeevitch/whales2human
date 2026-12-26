# Later click timing supports the original link more often than an accepted substitute

[Plan](id-landholdtime-plan.md) · [Code](id_landholdtime.py) · [Counts by date](id-landholdtime.csv)

On the [102 early queries](id-landbeam.md), 13 AMAR384 axes had fewer
than six later marks. Four more lost support on the linked AMAR705
axis. Of 85 testable original links, 52 passed the same timing check
on fresh marks and 46 passed alone among all 705 axes. At least one
705 group linked on 54 queries. The other 48 include sparse windows.

| Early ranking outcome | Queries | Six marks on both axes | Later link | Sole later link |
|---|---:|---:|---:|---:|
| 15° correct | 88 | 72 | 45 | 41 |
| 15° wrong | 14 | 13 | 1 | 1 |
| 15° accepted substitute | 72 | 55 | 2 | 1 |
| Nested correct | 60 | 50 | 30 | 28 |
| Nested wrong | 8 | 8 | 0 | 0 |
| Nested withheld, inspect top | 34 | 27 | 16 | 14 |
| Nested accepted substitute | 9 | 9 | 0 | 0 |

**Paired comparison.** At 15°, 52 of 72 accepted substitutions
had six marks on all three axes. Timing supported the original only
in 29, substitute only in one, both in one and neither in 21. The
original had more links on each of eight dates. Both linked on
30 October. The substitute alone linked on 2 November. For the
[nested gate](id-landcal.md), six of nine supported the original
alone, three neither. Eight of these nine substitutes were already
the intact wrong choice. These comparisons overlap.

Unlike the [early rival screen](id-landrival.md), the timing check
uses the following 30 seconds. All choices were frozen first, including
the nested cutoffs displayed in the [daily table](id-landcal.csv).
Counts match both earlier replays on every date. The CSV uses j for
the early timing partner, top for the intact leader even on holds,
and backup for an accepted replacement. Its last four counts compare
j and the indicated axis only when both are testable. Sole requires
no other link, including the original axis when testing substitutes.

Temporal separation does not remove geometric selection. The new
marks still need to fall within 3° of a frozen axis. Motion, missed
detections, competing paths or similar rhythms can break or create
a link. As in [#3308](https://github.com/DenisSergeevitch/whales2human/pull/3308)
the encounters recur. This cannot identify an animal or establish
whether two groups refer to different emitters.

## Replay

After [roster construction](id-landroster.md) on the same
[BLE data](id-bandnull-approach.md#reproduction) from
[SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
run from the repository root with DuckDB and NumPy.

```sh
PYTHONPATH=../inputs/landers3536/lib ../inputs/env/bin/python -B experiments/id_landholdtime.py ../inputs/landers3536
```
