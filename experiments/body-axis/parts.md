# Either recorded angle alone rules out this particular substitution

[Plan](parts-plan.md) · [Code](parts.py) · [Results](parts.csv).
At the nominal clock, even the most favorable whole-series omission
left a worst residual of 1.664 m with heading alone, above the relaxed
1.605 m allowance. Every angle variant failed all 16 omissions. The
fixed five-metre positive x control passed all 70 marks and all omissions.

| Variant | Minimum worst error (m) | Inside at minimax | Maximum inside |
|---|---:|---:|---:|
| Fixed | 1.481523 | 70 | 70 |
| Heading only, either sign | 1.794880 | 66 | 67 |
| Pitch only, − | 4.181743 | 40 | 40 |
| Pitch only, + | 3.695334 | 40 | 40 |
| Both, − | 4.181743 | 38 | 39 |
| Both, + | 3.695334 | 39 | 40 |

Pitch alone reproduces the combined minimum worst errors to six
decimals. The number inside can differ because the largest error
does not determine the other residuals. The full rows reproduce
[the original grid](axis.csv) using Cartesian differences. This
holds the example tracks fixed on one date. It does not exclude
other trajectories or establish an anatomical axis or source.

Use the [parent inputs](plan.md) from repository root. An optional
second directory locates axis.py in another checkout.

```sh
python -IB experiments/body-axis/parts.py INPUT_DIRECTORY
```
