# Companion coda and the listener's depth gap

Plan, frozen before scoring: [plan.md](plan.md) at `61b5e55ce9`.

Inputs stay outside the repository. `$D/S19A/dswp-2014-2016-retagged-maor-2025.csv` and the eight S06 prh10 files of sw14_119a/b, sw15_078a/c, sw15_090a/b and sw15_091a/b. SHA-256 values are those in [inputs.sha256](../inputs.sha256). Python 3.12 with NumPy and SciPy. No manual scoring steps.

```sh
python3 -I experiments/companion-coda-depth/score.py "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" "$D/S06"
python3 -I experiments/companion-coda-depth/recount.py "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" "$D/S06"
python3 -I experiments/companion-coda-depth/posthoc.py "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" "$D/S06"
python3 -I experiments/companion-coda-depth/posthoc_grid.py "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" "$D/S06"
```

Expected: [output.txt](output.txt) and [recount-output.txt](recount-output.txt) both print 0 scored cues, floor missed, `VERDICT: inconclusive`. The independent recount shares no scoring function with the scorer. [posthoc.txt](posthoc.txt) is after the score: the 12 cues that passed the 10 m gap all had depth gaps of 300–521 m and fewer than 8 matched controls. [posthoc-grid.txt](posthoc-grid.txt) repeats those 12 cues on the plan's listener-clock grid: still 0 matched controls.

The first scorer was too slow for 999 shifts and was stopped before it printed a score. The committed programs are the ones that produced these files. The plan text was not changed.
