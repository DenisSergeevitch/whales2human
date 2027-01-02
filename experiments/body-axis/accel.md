# The prescribed offset changes too quickly within six series

[Plan](accel-plan.md) · [Code](accel.py) · [Counts](accel.csv).
All 68 consecutive triples had unambiguous time order. Every violation
occurred among the 38 triples within one series. None occurred among
30 crossing boundaries or for the fixed positive x control.

| Relative cap (m/s²) | Violations | Series | Mark-disjoint maximum | After any series omission |
|---|---:|---:|---:|---:|
| 4 | 8 | 6 | 6 | 5–8 |
| 12 | 2 | 2 | 2 | 1–2 |

If both A and the prescribed point have acceleration norm at most
2 m/s², their difference has cap 4. For actual adjacent emission
gaps p and q, the middle vector differs from linear interpolation
by at most cap × p × q / 2. Project onto the direction of the residual
and apply the scalar linear interpolation remainder. The planned
subsegment covers every possible middle fraction because it increases
with middle time and decreases with either endpoint. Maximizing each
gap separately only relaxes the bound. The code rounds coordinates to
nanometres, allows a micrometre of slack and compares squares exactly.
Choosing earliest-ending violations gives maximum disjoint count by
interval scheduling. Disjoint triples still share a deployment.

A common yaw or vertical reflection preserves the distances. This
tests the nominal sampled vectors imposed at emission. Posture errors
and tag movement could change them. Neither cap is an estimate of
animal motion. No receiver trajectory or caller is recovered.

Use the [original inputs](README.md#replay) and run from repository root.

```sh
python -IB experiments/body-axis/accel.py INPUT_DIRECTORY
```
