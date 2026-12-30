# T-28 peer-ceiling audit

Exploratory rebuild of [T-28](../../discoveries/fourth-click-new-encounters.md) from the pinned [S28V](../../SOURCES.md#s28v-caribbean-repertoires) workbook. The [plan](plan.md) was committed before this audit opened the workbook.

## Commands

```sh
D="$HOME/whale-inputs"
python3 tools/originals.py get "$D" 'S28V/rsos211737_si_002.xlsx|S01/DominicaCodas.csv'
python3 -I experiments/w04-peer-ceiling/score.py "$D/S28V/rsos211737_si_002.xlsx" "$D/S01/DominicaCodas.csv"
python3 -I experiments/w04-peer-ceiling/check.py "$D/S28V/rsos211737_si_002.xlsx"
```

`score.py` and `check.py` use only the standard library. `check.py` does not import `score.py`. Expected output is in [score-output.txt](score-output.txt) and [check-output.txt](check-output.txt).

## Expected counts

* S28V SHA-256 `0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8`. 18,063 rows; drop 8,625; 3 bad; 11 duplicates; 9,424 kept; 712 mild; 24 sharp.
* Frozen T-28 match: **7/19 vs 0.3333** on 9 date keys. Verdict of the original gates: TRANSFER HOLDS.
* Full eligible peer list: **7/19 vs 0.8409**. The same T-28 gates still print TRANSFER HOLDS.
* Among openings with at least six clicks: sharp **8/14**, mild **11/40**.
* 2019–2020 survey files: 0/4 sharp reached seven; 0/2 matched. Underpowered by T-28's own floor.
* S01 implementation check: 4/11 sharp, 6/271 mild, 4/7 vs 1.00.

These rows are the same spent S28V encounters as T-28. The audit adds no recording.
