# Ending transfer

[Result](../../discoveries/local-key.md) · T-3085 · @danissimov · [#3085](https://github.com/DenisSergeevitch/whales2human/pull/3085)

At click three, how long will the call still last? A forecast learned off Dominica fails in other seas. The same procedure learned in each sea holds there.

| Step | Commit | What |
| --- | --- | --- |
| [First plan](plan.md) | `767e9b329` | Dominica forecast on S02, S782M, S03. Before any target gap was read |
| Programs and home check | `afee19e79` | [results/home.txt](results/home.txt). Before any target score |
| First score, [second plan](plan-2.md) | `5c484a76f` | [results/score.txt](results/score.txt): FAILED. Second plan before S28V was read |
| Second score, recount, later checks | this PR | [second.txt](results/second.txt), [check.txt](results/check.txt), [after.txt](results/after.txt) |

No rule changed after a score. `after.py` was written after both scores and decides nothing.

## Repeat it

Python 3.11 or newer with NumPy. Inputs, none bundled: [S19A](../../SOURCES.md#s19a-retagged-deployment) retagged table, [S02](../../SOURCES.md#s02-pacific-codas) `pacific_coda_data.csv` version 2, [S782M](../../SOURCES.md#s782m-mediterranean-dialects) analyzed codas, [S03](../../SOURCES.md#s03-galapagos-codas) `codasp.galapagos.20260423.csv`, [S28V](../../SOURCES.md#s28v-caribbean-repertoires) `rsos211737_si_002.xlsx`. Each program refuses a file whose SHA-256 differs from the pinned one.

```sh
cd experiments/ending-transfer
python3 -B test_transfer.py                                   # 12 synthetic tests
python3 -B transfer.py "$S19A"                                # results/home.txt
python3 -B transfer.py "$S19A" --s02 "$S02" --s782m "$S782M" --s03 "$S03"   # results/score.txt, about 90 s
python3 -B second.py "$S19A" "$S28V" "$S02" "$S782M" "$S03"   # results/second.txt, about 2 min
python3 -B check.py "$S19A" "$S02" "$S782M" "$S03" "$S28V" results          # results/check.txt, ALL AGREE
python3 -B after.py "$S19A" "$S28V" "$S02" "$S782M"           # results/after.txt
```

| File | What it is |
| --- | --- |
| [transfer.py](transfer.py) | Readers, neighbours, CRPS, date weights, decision, first plan |
| [second.py](second.py) | Second plan: Caribbean workbook, forecasts learned on other dates |
| [workbook.py](workbook.py) | Reads `.xlsx` sheets with the standard library |
| [check.py](check.py) | Second count. Shares no code with the others, uses another CRPS formula, compares 16 primary lines |
| [after.py](after.py) | Post hoc: learned from other years, from other places, openings moved |
| [test_transfer.py](test_transfer.py) | Synthetic tests, no whale data |

## Details

- **Dates left out of S28V.** 14 dates carry a recording of a training tag. They hold every eligible call of 2014 to 2016, so "without 2014 to 2016" equals the main line.
- **Dates scored.** Dates with fewer than 10 eligible calls are forecast but not averaged: 35 of 256 in S02, 34 of 110 in S782M, 1 of 139 in S28V, 1 of 23 in S03.
- **Pacific rows without a full date** (36) are dropped, as the first plan says.
- **Seen before each plan** is listed in the plans. One shell command printed one row of the side sheet `less 25` of the workbook.
