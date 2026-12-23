# Silent companion coda

[Plan](plan.md) · [Result](../../theories/current/silent-companion.md) · [Score](output.txt) · [Recount](recount-output.txt) · [Checks](checks-output.txt)

Keep the S19A CSV and the eight S06 `prh10.mat` files outside the checkout. The programs check the hashes in the plan. Python 3.12 with NumPy and SciPy.

```sh
python3 -I experiments/silent-companion/score.py "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" "$D/S06"
python3 -I experiments/silent-companion/recount.py "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" "$D/S06"
python3 -I experiments/silent-companion/checks.py "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" "$D/S06"
```

Expect 1 matched cue, 0 departures, 2 control uses, 0 control departures, `D 0.000000`, `p 1.0000`, verdict `inconclusive`. The recount prints the same matched and control counts. No source rows are included.
