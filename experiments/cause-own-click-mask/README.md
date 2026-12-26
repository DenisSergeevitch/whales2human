# Own-click masking as a natural experiment · replay

Result page: [theories/failed/own-click-mask.md](../../theories/failed/own-click-mask.md) · plan: [plan.md](plan.md) (committed before the score, notes settled while coding added before scoring)

## Input

[S19A](../../SOURCES.md#s19a-retagged-deployment) `dswp-2014-2016-retagged-maor-2025.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` (listed in [inputs.sha256](../inputs.sha256)). The scorer checks the hash and stops if it differs. Keep the file outside the repository.

## Commands

```sh
python3 -I experiments/cause-own-click-mask/score.py   --csv PATH/dswp-2014-2016-retagged-maor-2025.csv --out experiments/cause-own-click-mask/score.txt    # about 1 min
python3 -I experiments/cause-own-click-mask/check.py   --csv PATH/dswp-2014-2016-retagged-maor-2025.csv --out experiments/cause-own-click-mask/check.txt    # independent recount
python3 -I experiments/cause-own-click-mask/posthoc.py --csv PATH/dswp-2014-2016-retagged-maor-2025.csv --out experiments/cause-own-click-mask/posthoc.txt  # post hoc, chosen after the score
```

Each program writes its own output file. Expected key lines:

- `score.txt`: `cases 673 dates 14 tags 20 C=1 331 sum p_hat 335.94`, `A1 R = 0.985`, `A2 pass=False (min p 0.0002)`, `OUTCOME MH risk difference +0.0485`, `F copy excess E = +0.0252`, `F MDE = 0.1533  verdict = too weak`, `STAGE 5 found passes: False`.
- `check.txt` (separately written with the `csv` module, own permutation and bootstrap seeds): the same 673 / 331 / 335.94, R 0.985, A2 differences +1.0226 and −0.1265 (p 0.0005 and 0.0040), RD +0.0485, E +0.0252, MDE 0.1503 → too weak, placebo −0.1455. Permutation p values and the bootstrap SE differ slightly because the random draws differ. No verdict changes.

### Post hoc after review

```sh
python3 -I experiments/cause-own-click-mask/check2.py  --csv PATH/dswp-2014-2016-retagged-maor-2025.csv --out experiments/cause-own-click-mask/check2.txt   # widened recount, about 2 min
```

The reviewer found that `check.py` rechecked only part of the verdict. `check2.py` is again written separately from `score.py`. It recomputes A1 with its interval and the mark bins, all six A2 covariates, the outcome with its interval and one-sided p, E with its interval, the MDE, the placebo with its interval and the found flag. It does this for the primary run, the development and later dates, the run without 2015-03-02, both shared-mark variants and both windows. It adds a date-clustered interval for the type gap: `date-clustered prior gap -0.1265 CI -0.2258 +0.0148`. That interval includes zero, which weakens the A2 failure (see the result page). Every planned verdict is reproduced (`found passes: False` in all eight runs). `check.txt` is kept unchanged.

## What a reader can repeat by hand

Every rule and constant is in the plan. No manual decision enters. The recount does not apply the duplicate/echo exclusion, because the scorer excluded 0 rows by that rule.

## Change before the first committed output

On the first run the permutation blocks were listed in `set` order. Python randomizes string hashing per process, so the permutation p values changed between runs, by up to 0.018 (second decimal). The blocks are now sorted. Only permutation p values moved (for example A2 `o_dur` 0.1692 → 0.1514). No gate or verdict changed. The output committed is from the sorted version. The unsorted output was not kept, so this rests on the values quoted here.
