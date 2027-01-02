# Companion coda and depth gap on three other pairs

[Plan](plan.md) · [Result](../../theories/current/companion-depth-other-pairs.md) · [Score](output.txt) · [Recount](recount-output.txt) · [Post-hoc counts](posthoc-output.txt)

Keep the S19A CSV and the six S06 `prh10.mat` files outside the checkout. The programs check the hashes in the plan. Python 3.12 with NumPy and SciPy.

```sh
python3 -I experiments/companion-depth-other-pairs/score.py "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" "$D/S06"
python3 -I experiments/companion-depth-other-pairs/recount.py "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" "$D/S06"
python3 -I experiments/companion-depth-other-pairs/posthoc.py "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" "$D/S06"
```

Expect 194 wearer Focal codas, 0 double-credited, 57 cues with both whales at least 5 m and at least 10 m apart, and 0 scored cues. The recount prints the same counts. The verdict is `inconclusive`. The post-hoc program does not change that verdict. No source rows are included.
