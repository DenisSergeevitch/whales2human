# Independent implementation

A separate implementation reconstructed the [plan](../plan.md) and
[rules](../rules.md) from their text before inspecting the scoring code.
Headline scores were already known. This checks computation on the same
data. It gives no extra test sample.

From the experiment directory, after running `forecast.py`, use a new
destination. `$PWD` should be the full experiment path.

```sh
python3 -IB check/check.py "$PWD" INPUT MAY REMOTE OUTPUT NEW --chronological
```

[Complete run](check-final.txt). The separate implementation reads
bounded sections of the original audio, issues before opening the later
window, and repeats all 1,618 primary and 973 secondary Remote-pass
measurements. It recovers 1,724 dictionary openings (24 without a vote),
85 repeated row locators and all 19 training counts. Across four tables
it compares 221,794 fields including identifiers. No disagreements
at the reported precision. Integers must match exactly. For nine-place
decimals it allows 0.00000000051.

| Table | Rows | Fields per row |
|---|---:|---:|
| `private-audit.tsv` | 3,126 | 7 |
| `private-events.tsv` | 2,591 | 75 |
| `score.tsv` | 222 | 11 |
| `contrast.tsv` | 185 | 17 |

Four primary and seven alternative Remote rows change when processing
workbook anchors in **sound order**. The totals stay at 971 and 973.
For O versus R the gains change from .300206 to .299691 and from
.300617 to .296506 respectively. All four other gains remain the same
to six decimals. Worksheet order can select observations using later
anchors. Predictions conditional on the selected first and third marks
need only the corresponding audio prefix. Detector performance is a
separate question.
