# Checking both directions cost five correct links to prevent two substitutes

[T-3536](../theories/failed/id-landmatch.md) · [Plan](id-landback-plan.md) · [Program](id_landback.py) · [Daily results](id-landback.csv) · @alitsvin with Codex · 27 December 2026

**A return check failed on both periods.** The early rule lost five correct links across three dates. It blocked two substitutions, one on October 28 and one on November 2. On four later dates it changed no decisions despite competing directions on all 30 queries.

| Test | Correct | Wrong | Withheld | Issued after hiding the timing partner |
|---|---:|---:|---:|---:|
| Eight early dates, one way | 60 | 8 | 34 | 9/102 |
| Same queries, require return | 55 | 7 | 40 | 7/102 |
| Four later dates, either rule | 12 | 3 | 15 | 3/30 |

## Which competitors count?

For each query from AMAR384 we took the closest direction on AMAR705 within the [existing cutoff](id-landcal.md). We then asked whether that direction picked the original query when offered **all** AMAR384 groups in the same 30 seconds. We repeated the choice with the reference removed from AMAR705 first. The last column is a separate trial. Calibration excluded each early date and shared files. We froze the early rotation and 4.41072° cutoff for the later period, the fixed row of the [earlier comparison](id-landforward.md). These dates were known when we proposed the check.

* The [independent quaternion replay](id-landbackcheck.md) reconstructed both lists. Eleven early queries had no reverse competitor. Omitting any early day still cost three to five correct decisions for one or two fewer substitutes. No late omission changed the comparison.
* Withholding six intact decisions [at random within date](id-landbackchance.md) leaves 55.015 correct in expectation versus 55 observed. On deletion trials every decision is a substitution, so withholding the same number necessarily gives the same count.
* [Restricting the return list to timing links](id-landbackpool.md) reduces early queries with competitors from 91 to 42 and later ones from 30 to 14. It loses only two early correct choices but uses timing labels to remove competitors.

* A [post hoc check on later clicks](id-landbackfresh.md) found the reference was the only continuing timing link for two of five lost correct choices. Of 55 retained links, 45 were testable and 28 continued.

The timing references and directions share detections. Split tracks, reflections and incomplete lists could all yield a mutual choice. A direction check alone cannot certify source identity. The next test needs independently located sources and genuinely missing recordings.

## Replay

Follow the [input instructions](id-landroster.md#replay) and [calibration replay](id-landcal.md#replay) with Python 3.11, NumPy 2.3.5, DuckDB 1.2.2 and SciPy 1.17.1. Use the same external INPUTS folder. Credit University of New Hampshire, JASCO and NOAA NCEI for [SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) and the earlier grouping and timing work credited there.

```sh
python3 -B experiments/id_landturn.py "$INPUTS"
python3 -B experiments/id_landback.py "$INPUTS"
python3 -B experiments/id_landbackcheck.py "$INPUTS"
python3 -B experiments/id_landbackpool.py "$INPUTS"
python3 -B experiments/id_landbackchance.py
python3 -B experiments/id_landbackfresh.py "$INPUTS"
git diff --exit-code -- experiments/'id-landback*.csv'
```

Expect the totals above and no CSV changes.
