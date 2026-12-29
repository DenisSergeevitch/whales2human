# Keeping similar five-click runs does not rescue paired accuracy

[Plan](copy-plan.md) · [Per-date counts](copy.csv) · [Original inputs and credits](../tag-motion-clicks/README.md)

All four variants score the same four dates. The third date has no eligible calibration windows under either policy. The first row reproduces the [joint result](result.txt). Accuracies below weight dates equally, while wins pool test windows.

| Flagged windows retained | Wins | Joint fast | Separate fast | Joint slow | Joint shifted | Minimum joint fast minus slow after one omission, pp |
|---|---:|---:|---:|---:|---:|---:|
| Neither | 318/541 | 59.60% | 56.30% | 55.05% | 49.13% | +0.379 |
| Calibration | 318/541 | 59.47% | 56.76% | 54.86% | 49.57% | +0.204 |
| Test | 322/550 | 59.38% | 56.17% | 55.11% | 49.36% | +0.002 |
| Both | 322/550 | 59.24% | 56.64% | 54.92% | 49.90% | −0.190 |

Including 34 flagged calibration windows changes net wins on the original test dates by −4, 0, +3 and +1 in chronological order. The nine flagged test windows add only four wins under either calibration. Including them leaves the original test scores unchanged within numerical tolerance. No variant reaches 60% or a five-point gain over separate fast and joint slow. With both inclusions, dropping the last date even reverses the small advantage over slow.

This checks sensitivity to a timing flag on the same recordings. It cannot establish that the flagged windows contain identical pulses or recover an emitter. CSV ordinals follow the five #3598 dates. Clean means unflagged only. Reproduce from repository root with Python 3.11, NumPy, SciPy and the pinned inputs.

```sh
python3 -IB experiments/id-tagjoint/copy.py clall.txt SENSOR_DIRECTORY > experiments/id-tagjoint/copy.csv
```
