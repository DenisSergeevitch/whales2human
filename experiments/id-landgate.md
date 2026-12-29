# Removing upper groups prevented two of nine substitutions

The [planned comparison](id-landgate-plan.md) retained all 60 correct
choices at the printed [nested cutoffs](id-landcal.csv). With the
timing link hidden, the screen prevented one issue on October 28 and
one on November 2. Dropping any single date still prevented one or
two issues without losing a correct choice. The effect rests on
two recording pairs in a retrospective test.

| Angular limit | Screen | Correct | Wrong | Held | Issued with link hidden |
|---|---|---:|---:|---:|---:|
| Nested | None | 60 | 8 | 34 | 9 |
| Nested | Upper groups removed | 60 | 6 | 36 | 7 |
| 15° | None | 88 | 14 | 0 | 72 |
| 15° | Upper groups removed | 89 | 12 | 1 | 71 |

Each row covers the same 102 recording pairs on eight dates. At the
nested limit two intact errors became holds (October 28 and 30).
The hidden-list benefit occurred on different dates in part because
the screen can change when a direction disappears. At 15° one intact
error became correct (October 30), one became a hold (November 2)
and one changed to another wrong index. Two hidden issues changed
indices. Omitting November 2 erased the single reduction at 15°.
Neither ±10 s control generated any edges or changed any decision.
These shifts test timing dependence but cannot isolate the effect
of deleting 97 groups from the effect of which groups were deleted.

## Why the hidden graph matters

The [AMAR705 rule](id-landscreen-plan.md) found 98 directed edges
across 51 queries. We removed all 97 distinct upper endpoints at
once, including one linked target. When simulating a missing link
we first removed its index and every incident edge. Only 89 upper
endpoints remained removable. Seven other groups lost all incoming
evidence. These included one original hidden winner at the nested
limit and five at 15°. No screened list became empty.

The [transition counts](id-landgate.csv) distinguish intact
correct/wrong/hold from hidden issue/reject. Changed indices are
subsets of wrong-to-wrong and issue-to-issue. Counts of removed
vertices and lost evidence refer to groups, not queries. The
rotation and acceptance limits stayed fixed. A deleted direction
need not be a reflection, and a timing link need not identify a
source. The [matched deletion control](id-landfilter.md) checks whether
targeting adds value.

## Replay

Follow the [roster](id-landroster.md) and [screen](id-landscreen.md)
instructions to build local inputs. Run the [scorer](id_landgate.py)
with NumPy. It verifies both inputs and the daily nested baselines.
A separate SciPy align_vectors fit and ordered chord-distance scan
reproduced every daily transition count for all six comparisons.

```sh
python3 -IB experiments/id_landgate.py "$INPUTS"
git diff --exit-code -- experiments/id-landgate.csv
```

Credit to UNH, JASCO Applied Sciences, the ADEON team,
[NOAA NCEI](https://doi.org/10.25921/0ysj-0c90) and the
[earlier data and method contributors](id-bandnull-approach.md#reproduction).
