# The first click changes the constant-range conclusion

On the ten-event run (S19A A rows 2686–2695), the listed roles need about one metre of horizontal range variation **only when using first clicks**. The second through fifth clicks each permit a constant range. Reversing the roles requires more than 40 m for every ordinal. The two shorter runs admit constant range in both assignments at every ordinal. All offset intersections are nonempty when horizontal range can change.

Minimum span in metres for 2686–2695, bounds rounded outward

| Click | Listed | Reversed |
|---|---:|---:|
| 1 | 1.048–1.057 | 40.379–40.389 |
| 2 | 0 | 43.386–43.396 |
| 3 | 0 | 43.390–43.400 |
| 4 | 0 | 43.663–43.673 |
| 5 | 0 | 43.505–43.515 |
| Last (identical to 5) | 0 | 43.505–43.515 |

[All clock and span bounds](id-bandnull-jointpath-ordinal.csv) · [Event witnesses](id-bandnull-jointpath-ordinal-witness.csv) · [Plan](id-bandnull-jointpath-ordinal-plan.md)

The [original calculation](id-bandnull-jointpath.md) is replayed in scratch and checked byte for byte. All 21 event pairs on April 1 have five clicks on both tags. This reuses the same 18 switches in three connected runs (8, 10 and 3 events). Fixed index and last-click fits use separate nuisance parameters. They do not show that one fit explains all clicks together.

Each mark is TsTo plus preceding intervals on its own tag. Depth is sampled again at that mark. Holding the lag tolerance at 1 ms tests dependence on this convention. It does not validate timing errors accumulated over several intervals. The change combines timing and depth changes. The model fixes the hypothetical source at the assigned receiver and allows either own path and direct arrival at the other receiver. No speed, path, identity or actual displacement follows from this calculation.

Every witness is checked using separate travel times on both tags. The original 0.009 m solver tolerance left one bracket touching zero without a zero witness (2697–2699 reversed, fourth mark, 0 to 0.005768 m). For that numerical ambiguity an additional check of 4,096 equal subdivisions of the feasible clock interval found an exact constant-range construction at −2000.067218295072 s. The original upper bounds remain in the CSV.

Run from repository root with the [original solver](id-bandnull-jointpath.py), its two archived CSVs and its hash-checked inputs.

```sh
python3 -IB experiments/id-bandnull-jointpath-ordinal.py ../inputs
```
