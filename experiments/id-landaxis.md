# Direction did not beat the early match count

**The [prediction](id-landaxis-plan.md) failed.** On 71 ambiguous
queries from eight dates, choosing by angle scored 60 continuations
against 61 for the largest early count. With equal weight per date
the rates were 91.16% and 91.61% respectively, versus 82.64% expected
under uniform choice. Only one query changed the continuation outcome,
on November 2 in favor of the count. Omitting that date gives a tie.
Omitting any other date leaves direction behind by 0.51 percentage
points. There is little evidence to separate the two rules.

| Follow-up | Queries | Angle credit | Count credit | Uniform expected |
|---|---:|---:|---:|---:|
| All | 71 | 60 | 61 | 53.5 |
| Every rival evaluable | 60 | 57 | 58 | 52 |
| At least one short | 11 | 3 | 3 | 1.5 |
| No continuation | 8 | 0 | 0 | 0 |
| One continuation | 19 | 16 | 17 | 9.5 |
| Multiple continuations | 44 | 44 | 44 | 44 |

The support and continuation splits describe the same queries. All
91 candidates in the last row continued. Only 16 queries on five dates
had enough later marks on every side and a single continuation. On
those the angle scored 13 and the early count 14. Three ties in the
count shared credit. All rotations were supported with no angle ties.
The [table](id-landaxis.csv) includes per-date rates, fixed-prediction
omissions and both splits together. Equal scores can reflect different
choices that both continued.

The [ambiguous lists](id-landfork-plan.md) reuse 66 recording pairs
in the [reciprocal roster](id-landroster.md). We excluded the test date
and its files when fitting each rotation. Other training dates can
be later. The same instruments and early axes shape the follow-up.
A common delay may persist on multiple paths. This cannot identify
animals. Testing the chosen sequence on an unused receiver would
provide a stronger check.

## Replay

Follow the [roster](id-landroster.md) and [ambiguous link](id-landfork.md)
instructions to produce local JSON inputs. Run the [scorer](id_landaxis.py)
with NumPy. A separate SciPy align_vectors fit with chord distances
and direct count comparison reproduced both credits on every query.

```sh
python3 -IB experiments/id_landaxis.py /path/to/inputs
git diff --exit-code -- experiments/id-landaxis.csv
```

Credit to UNH, JASCO Applied Sciences, the ADEON team,
[NOAA NCEI](https://doi.org/10.25921/0ysj-0c90) and the
[earlier data and method contributors](id-bandnull-approach.md#reproduction).
