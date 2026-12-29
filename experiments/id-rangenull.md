# Two substitutes survive every height setting

[Plan](id-rangenull-plan.md) · [Code](id_rangenull.py) · [Decisions and transitions](id-rangenull.csv)

Requiring the same unique choice at all six microphone heights
retained three of five correct decisions at 4.5 m. After removing
the timing reference it also retained two of three substitutions.
Stability across heights therefore cannot guarantee a safe choice
in these data. Only six microphone/reference pairs contribute,
below the [planned eight](id-rangeselect-plan.md).

| Height above bottom (m) | Reference within 20% | Correct | Wrong | Held | Substitutions after removal |
|---|---:|---:|---:|---:|---:|
| 4 | 6 | 3 | 0 | 7 | 2 |
| 4.5 | 10 | 5 | 0 | 5 | 3 |
| 5 | 10 | 5 | 0 | 5 | 3 |
| 5.5 | 10 | 4 | 0 | 6 | 4 |
| 6 | 8 | 4 | 2 | 4 | 4 |
| 6.5 | 8 | 4 | 2 | 4 | 4 |
| All six required | 4 | 3 | 0 | 7 | 2 |

Each row uses the same ten sequences, with at least two eligible
tracks each even after reference removal. The intact lists contain
37 eligible entries in total and the reduced lists 27. The two
wrong choices at 6 and 6.5 m were holds at 4.5 m. No sequence
switched between distinct unique choices across the grid in either
panel. Instead some heights left no passing track or several.
The CSV reports transitions from 4.5 m. On the grid row those
two reasons for withholding can overlap.

This extends the [#3251 height sweep](measured-whales/count.py)
to selection among tracks. Only the range formula changes. The
[original extraction](measured-whales/ear.py) also used height
to constrain echo paths. Rerunning that step might change which
sequences qualify. The grid is a stress test, not a distribution
of measured heights. One encounter, repeated detections and possible
duplicate tracks preclude an independent identity or field error
estimate.

## Replay

Credit to the US Navy range and Monaco workshop for
[SMONACO](../SOURCES.md#smonaco-bahamas-workshop-recordings),
@abarsegov for tracking and @Tenischev for the [derived tables](measured-whales/plan.md).
The code verifies original reference errors and checks each candidate
error with a separate scalar form of the range equation.

```sh
python3 -IB experiments/id_rangenull.py
git diff --exit-code -- experiments/id-rangenull.csv
```
