# A nearly unchanged rival count can hide lost references

[Plan](nearshift-plan.md) · [Per-date counts](nearshift.csv) · [S01 panel and credits](../coda-sequence-links/README.md)

The corrected line reproduces the [timing-only counts](near.txt) on every date. Using the published constant offsets with the same step correction reduces rival queries from 33 to 32 per direction, yet changes the actual rival set on 21 queries per direction. The constant loses 104 reference links, all on the second date. Twelve wrong unique assignments per direction occur there with the full roster.

| Clock and A convention | Reference inside / 366 | Rival queries A / B | Unique correct A / B | Wrong A / B |
|---|---:|---:|---:|---:|
| Line, corrected | 366 | 33 / 33 | 333 / 333 | 0 / 0 |
| Constant, corrected | 262 | 32 / 32 | 242 / 242 | 12 / 12 |
| Line, raw | 302 | 25 / 26 | 278 / 277 | 1 / 1 |
| Constant, raw | 198 | 25 / 26 | 186 / 185 | 13 / 13 |

With raw sw091a times both models lose all 64 third-date references. Only one rival query per direction remains there. No query has multiple rivals, so the rival count also counts unique substitutes after removing the reference. Fewer substitutes can therefore reflect clock mismatch. The same ledger links underlie both directions and timing helped select them. This tests clock conventions only, without four-mark filtering or an independent source standard.

CSV ordinals follow sw119, sw090, sw091. Step 1 applies the prescribed adjustment where relevant. Replay from the repository root with the pinned S01 input.

```sh
python3 -IB experiments/id-linklag/nearshift.py sperm-whale-dialogues.csv > experiments/id-linklag/nearshift.csv
```
