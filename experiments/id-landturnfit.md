# The early limit accepted two substitutes on four later test dates

**Descriptive only.** Thirty recording pairs qualified across four UTC
dates, short of the [planned five](id-landturnfit-plan.md). The limit
from the 102 earlier removal trials was 4.410720137° (display rounded).
It retained 19 correct links out of 30 and admitted two substitutes
after removal. Both pooled rates fall within the numerical targets,
but there is insufficient date coverage to establish transfer.

| November 2019 | Tests | Ranked first | Uniform expected | Early limit correct | Wrong | Withheld | Substitutes at early limit | At 15° |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 5 | 15 | 11 | 3.37 | 7 | 0 | 8 | 1 | 10 |
| 6 | 10 | 9 | 2.05 | 8 | 1 | 1 | 1 | 7 |
| 10 | 2 | 2 | 0.83 | 2 | 0 | 0 | 0 | 2 |
| 11 | 3 | 3 | 0.95 | 2 | 0 | 1 | 0 | 3 |
| 12 | 0 | — | — | — | — | — | — | — |
| Total | 30 | 25 | 7.21 | 19 | 1 | 10 | 2 | 22 |

The 15° rule issued all 30, with five wrong. Tightening it cost six
correct links and prevented four intact errors. November 5 supplied
half the tests and fewer than half were correct at the early limit.
November 12 supplied one training link without a competitor. No date
lost training links to file overlap and no choice tied. All rotations
had adequate rank. Averaging the four dates equally gives 73.3% correct
and 4.2% substitutions at the early limit. [Dropping one test date](id-landturnfit.csv)
from the frozen results leaves 55–80% correct and 5–7.4% substitutions
pooled, with only three dates left.

The cutoff came from [earlier held-day errors](id-landbeam.md).
Each later rotation used other later dates, including future dates.
None of the 114 later links shared an early roster file. The same
deployment and detections still shape directions and timing labels.
A substitute may represent the same animal. The next check needs
more dates with competitors and independent evidence of association.

## Replay

Follow the [roster instructions](id-landturn.md) to create both JSON
files outside Git. Run the [scorer](id_landturnfit.py) with NumPy.

```sh
python3 -IB experiments/id_landturnfit.py /path/to/inputs
git diff --exit-code -- experiments/id-landturnfit.csv
```

A separate check with SciPy's align_vectors and angles from cross
and dot products reproduced the early limit and every reported
correct, wrong and substitute count. Credit to UNH, JASCO Applied
Sciences, the ADEON team, [NOAA NCEI](https://doi.org/10.25921/0ysj-0c90)
and the [prior data and method contributors](id-bandnull-approach.md#reproduction).
