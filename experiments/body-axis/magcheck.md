# Even positive x passes both nominal magnetic checks

[Plan](magcheck-plan.md) · [Code](magcheck.py) · [Margins](magcheck.csv).
Normalize each printed vector to unit length before use. Every row passes
all 69 scalar speed and 68 chord tests, with no timing allowance.
Margins below are minima, potentially on different marks.

| Field | Direction before normalization | Speed (m/s) | Chord (m) | Acceleration (m/s²) |
|---|---|---:|---:|---:|
| M | (0.94155919, −0.31120537, −0.12890892) | 9.4053 | 0.03120 | 2.4734 |
| M | (1, 0, 0) | 9.1590 | 0.01946 | 1.5426 |
| Mw | (0.99585837, −0.09036380, 0.01002446) | 9.3948 | 0.03144 | 2.4921 |
| Mw | (1, 0, 0) | 9.3764 | 0.02833 | 2.2457 |

The search uses successive changes in projected secant speed divided
by mean gap, equivalent to twice the chord departure divided by the
gap product. A separate 50-digit calculation checks the printed
directions directly by interpolation. The common travel time cancels.

Positive x refers to each stored coordinate frame. Calling it forward
requires alignment. The result assumes a constant world magnetic
direction. A projection omits perpendicular motion, so these discrete
checks cannot establish a trajectory or overturn the [full orientation
test](rigid-plan.md). The two arrays reuse the same 70 marks.

Use the [original inputs](README.md#replay) from repository root.

```sh
python -IB experiments/body-axis/magcheck.py INPUT_DIRECTORY
```
