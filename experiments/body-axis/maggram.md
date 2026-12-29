# The magnetic projection alone gives no positive certificate

[Plan](maggram-plan.md) · [Calculation](maggram.py) · [Bounds](maggram.csv).
The same 70 marks and 68 triples as the [orientation check](gram.md)
yielded no exclusion at either relative acceleration cap. Lower bounds
are in square metres.

| S06 field | Cap (m/s²) | Full lower bound | Range after one series omission | Positive omissions |
|---|---:|---:|---:|---:|
| M | 4 | −0.002543 | −0.002644 to −0.002543 | 0/16 |
| M | 12 | −0.023248 | −0.023557 to −0.023248 | 0/16 |
| Mw | 4 | −0.002545 | −0.002644 to −0.002545 | 0/16 |
| Mw | 12 | −0.023249 | −0.023557 to −0.023249 | 0/16 |

Projection on a fixed world direction preserves an acceleration upper
bound but discards the perpendicular motion. The M calculation uses no
gravity or Euler angles. Mw is a comparison on the same record.
Neither establishes that the local magnetic field is constant or that
the tag frame follows an anatomical axis.

The [Gram routine](gram.py) reached numerical gaps below 10⁻⁹ m² in
absolute value. A nonpositive certificate leaves feasibility unresolved.
Different directions can satisfy different triples without any one
direction satisfying them all. The stronger full-orientation exclusion
therefore does not follow from this scalar check alone.

Use the [original inputs](README.md#replay) from repository root.

```sh
python -IB experiments/body-axis/maggram.py INPUT_DIRECTORY
```
