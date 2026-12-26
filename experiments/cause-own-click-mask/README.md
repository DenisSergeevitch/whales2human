# Own-click masking as a natural experiment · replay

Result page: [theories/failed/own-click-mask.md](../../theories/failed/own-click-mask.md) · plan: [plan.md](plan.md) (committed before the score, two coding notes added before scoring)

## Input

[S19A](../../SOURCES.md#s19a-retagged-deployment) `dswp-2014-2016-retagged-maor-2025.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` (listed in [inputs.sha256](../inputs.sha256)). Keep the file outside the repository. `$D` is the folder that holds it. `posthoc2.py` and `check3.py` also read [deployments.csv](../behaviour-labels/deployments.csv) of T-1632 from this repository.

## Commands

Python 3 with NumPy and pandas. The four `check` programs need only the standard library. Each program writes its own output file, and a second run gives the same bytes.

```sh
C="$D/dswp-2014-2016-retagged-maor-2025.csv"; X=experiments/cause-own-click-mask
python3 -I $X/score.py    --csv "$C" --out $X/score.txt     # planned score, about 1 min
python3 -I $X/check.py    --csv "$C" --out $X/check.txt     # recount from the plan
python3 -I $X/posthoc.py  --csv "$C" --out $X/posthoc.txt   # post hoc, after the score
python3 -I $X/check2.py   --csv "$C" --out $X/check2.txt    # post hoc, after the first review
python3 -I $X/posthoc2.py --csv "$C" --out $X/posthoc2.txt  # post hoc, after the second review, about 2 min
python3 -I $X/check3.py   --csv "$C" --out $X/check3.txt    # recount of posthoc2
python3 -I $X/posthoc3.py --csv "$C" --out $X/posthoc3.txt  # post hoc, after the third review, about 5 min
python3 -I $X/check4.py   --csv "$C" --out $X/check4.txt    # recount of posthoc3, about 3 min
```

| Output | What it holds | Lines to look for |
| --- | --- | --- |
| [score.txt](score.txt) | The planned score. **The verdict comes from here.** | `cases 673 dates 14 tags 20 C=1 331 sum p_hat 335.94`, `A1 R = 0.985`, `A2 pass=False (min p 0.0002)`, `OUTCOME MH risk difference +0.0485`, `F MDE = 0.1533  verdict = too weak`, `STAGE 5 found passes: False` |
| [check.txt](check.txt) | First recount, with the `csv` module and its own draws | 673, 331, 335.94, both A2 gaps, +0.0485, +0.0252 |
| [posthoc.txt](posthoc.txt) | A2 with 10 and 20 bands, a regression, cases needed | `about 10406 (37 times this sample)` |
| [check2.txt](check2.txt) | Wider recount: every planned gate for eight runs. It resamples whole dates for the **type gap only** | `date-clustered prior gap -0.1265 CI -0.2258 +0.0148` |
| [posthoc2.txt](posthoc2.txt) | Both A2 gaps with whole dates resampled, the centre of the shuffled values, copy excess by collision, a made-up table with merged near misses, disputed credits, attachment | `o_n    planned statistic +1.0226 (+0.5436 to +1.5395)`, `prior  planned statistic -0.1265 (-0.2390 to +0.0249)` |
| [check3.txt](check3.txt) | Recount of posthoc2, and the planned gates with one tag per date | `n planned +1.0226, dates resampled +0.5715 to +1.5133`, `found passes: False` three times |
| [posthoc3.txt](posthoc3.txt) | **The planned balance test on tables with a random phase**, the cause of its failure there, the detectable effect from their spread | `A2 fails in 36 of 40 tables`, `A2 fails by the planned rule in 381 of 400`, `type gap, planned`, `click gap, planned` |
| [check4.txt](check4.txt) | Recount of the control with its own moves and shuffles | `A2 fails in 37 of 40 tables with random phase` |

`check.py` and `check2.py` share no code with `score.py`. `check3.py` and `check4.py` take cases and planned gates from `check2.py`. Intervals and p values of the recounts differ a little because the random draws differ. A1, A2, F and `found` agree in every run that both programs make. One gate does not: with the 10 ms window the placebo interval just includes zero in `score.txt` (−0.2398 to +0.0036) and excludes it in `check2.txt` (−0.2380 to −0.0123). `found` is not passed there in either.

## Known differences and faults

- **Expected chance.** `score.py`, as planned, takes `p_hat` from shifts of 25 to 100 ms around the actual position. So `p_hat` is low where the clicks collide, and A2 fails in about 19 of 20 tables with a random phase (`posthoc3.txt`). All A2 and placebo gaps in the other outputs use this `p_hat`, also those with finer bands, a regression, resampled dates or a centred p value. **They do not show that collided and clean overlaps differ.**
- **Permutation.** `score.py` shuffles collision labels inside band and date, while the statistic is weighted over bands only. So the shuffled values do not centre on zero, and the covariate `later` always gives p = 1.0000. The scorer stays as planned. `posthoc2.txt`, part B, gives the centre and p values measured from it. That is the centre of the shuffled labels, not of a random phase.
- **10 ms window.** One overlap has 91 of 152 shifts colliding in `score.py` and 92 in `check2.py`, a rounding tie at exactly 10 ms. The limit between two bands is 0.6, or 91.2 shifts. This moves three A2 differences in the third decimal. *(Corrected 26 December 2026: an earlier version blamed a chance of exactly 0.4, which no overlap has.)*
- **Duplicates.** The recounts do not apply the duplicate and echo rule, because the scorer excluded no row by it.
- **Before the first committed output.** On the first run the permutation blocks were listed in `set` order, which changes between runs. The blocks are now sorted. By our notes only permutation p values moved, by up to 0.018 (A2 `o_dur` 0.1692 → 0.1514), and no gate changed. The unsorted output was not kept, so this cannot be checked.
- **Plan.** It says that S19A has 13 dates without sw133b. There are 14, since sw133a has the same date. Its ceiling for F is too low ([why](../../theories/failed/own-click-mask.md#how-much-room-is-there-for-an-effect)).
