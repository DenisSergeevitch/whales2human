# Five triples exceed 4 m/s² under all eight sampling choices

[Plan](interp-plan.md) · [Code](interp.py) · [Counts and series omissions](interp.csv).
Across 68 triples in the same encounter, five common violations span
three series at 4 m/s². Omitting any one series leaves at least two.
At 12 m/s² **no single triple fails throughout**. Each variant still
has at least one violation, but spherical interpolation leaves only
one, which disappears with its series.

| Sampling | 4 m/s² arrival | 4 m/s² emission | 12 m/s² arrival | 12 m/s² emission |
|---|---:|---:|---:|---:|
| Nearest | 8 | 9 | 2 | 2 |
| Previous | 14 | 14 | 3 | 3 |
| Next | 10 | 10 | 2 | 2 |
| Spherical interpolation | 6 | 6 | 1 | 1 |

The nearest arrival reproduces [the original counts](accel.md).
Changing sample selection can create or remove violations. Equal
totals can also hide different triples. Emission here means sampling
the posture proxy 1/300 s earlier, with the original emission uncertainty
unchanged. These eight choices cannot bound unknown sensor errors or
establish actual animal acceleration.

Use the [original inputs](README.md#replay) from repository root.

```sh
python -IB experiments/body-axis/interp.py INPUT_DIRECTORY
```
