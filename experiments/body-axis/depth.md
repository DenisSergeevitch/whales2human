# Pressure alone can exclude the larger minimum separation

[Plan](depth-plan.md) · [Code](depth.py) · [Counts](depth.csv).
With free horizontal bearing and independent receiver positions at each
mark, no pressure interval was incompatible with the range shell itself.
Of 70 marks in 16 series, these exceed the target plus 1.605 m even
at the closest allowed position.

| Range floor | Vertical sign | Marks | Series | Largest signed excess (m) |
|---|---:|---:|---:|---:|
| 4 m | − | 0 | 0 | −1.351 |
| 4 m | + | 0 | 0 | −3.412 |
| 8.28 m | − | 24 | 6 | 1.424 |
| 8.28 m | + | 11 | 4 | 0.361 |

Aligning horizontal components minimizes distance at any fixed
radius and height. In this half-plane the closest unconstrained shell
point lies along the offset vector. If outside the pressure strip,
the closest feasible point lies on a strip boundary. Along a circular
arc distance decreases toward the offset direction, and on a horizontal
line the nearest allowed radius follows by clipping the horizontal
coordinate. A check at 10,001 equally spaced heights per strip agreed
within 0.0003 m.

The [fixed example](README.md) compares B at b. Evaluating B at a adds
at most 5 m/s times 2.13 ms here, under 0.011 m beyond the original
bound below 1.54 m. The 1.605 m allowance still covers this. The result
assumes those clocks, pitch, speed and pressure bounds. The larger
floor is conditional. The smaller floor passing this one-sided screen
does not construct continuous tracks or identify a source.

Use the [original inputs](README.md#replay) and run from repository root.

```sh
python -IB experiments/body-axis/depth.py INPUT_DIRECTORY
```
