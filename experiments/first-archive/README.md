# A familiar name on the first day a type enters a clan's archive

@alitsvin with Codex · [#4045](https://github.com/DenisSergeevitch/whales2human/pull/4045) · [Frozen plan](https://github.com/alitsvin/whales2human/blob/1a2045bff965ace3209566612255cb4a919424e1/experiments/first-archive/plan.md) · [Parent study](../type-refusal/README.md)

**Scaling distance by the familiar type's spread failed.** It more than doubled the average fraction of calls given a familiar label on a type's first retained date in a clan. It also accepted many more familiar calls. The two rules targeted 80% acceptance on the previous survey block and reached different coverage in later years.

| Later records | Raw distance | Scaled |
|---|---:|---:|
| False acceptance, 90 first records weighted equally | 9.17% | 20.44% |
| At least one previously surveyed location, 41 records | 4.88% | 14.63% |
| Only new locations for that clan, 49 records | 12.76% | 25.31% |
| Accepted among 12,144 familiar calls | 6,865 (56.53%) | 8,744 (72.00%) |
| Correct among all 12,144 familiar calls | 6,258 | 7,930 |

[Support](support.txt) · [Independent count](verify.txt) · [Scores by year and clan](score.txt) · [Independent distance calculation](replay.txt)

Of 24,237 rows, 20,480 survived. Of 476 first records, 264 fell in the first two blocks, 21 lacked training examples of that length and 101 lacked ten familiar calibration calls. The 90 eligible first records comprised 316 calls in 15 years and seven clans. A further 791 test calls belonged to neither scoring group. Four years contributed only familiar calls.

Each rule finds the same nearest example in log interval space. The scaled rule divides its distance by a training estimate of the winning type's usual variation across dates. Both learn a cutoff per clan, length and block from the preceding block. A newly recorded type cannot receive its correct name from the earlier training set. For FP type 514 in 2000, scaling admitted both calls where the raw rule refused both. For FP type 69 in 2012 the reverse happened.

The plan required a 20% relative reduction. Removing each evaluation year in turn left an **increase of 7.53–13.53 percentage points**. Four clans worsened and three tied. Year 2000 contributed 1,860 of the net 1,879 additional familiar acceptances. Without it coverage rose only 0.26 points and false acceptance still rose from 8.33% to 15.87%. These omissions summarize sensitivity with histories intact. Shared training years preclude treating the folds as independent.

**Post-score diagnostic.** Did the rules even rank unfamiliar calls above familiar ones in the same test block, clan and length? [Pairwise ordering](order.txt) favored raw distance, 91.17% versus 86.38% over 89 equally weighted debuts with comparators. One lacked a comparator. See the [dated addition](plan.md). This comparison sets no new threshold.

## Limits and replay

[T-3578](../../theories/current/type-refusal.md) withheld whole labels and matched coverage using evaluation distances. Its percentages answer a different question. Here timing-derived labels and clan assignments can use the full archive even though distances and cutoffs use earlier blocks. Sampling, location and instrument changes remain plausible. First observed does not mean first produced. No individual identity, listener behavior or cultural innovation follows. The next check needs independently annotated future calls at returning sites.

Reuse [S02](../../SOURCES.md#s02-pacific-codas), Taylor Hersh, Shane Gero, Luke Rendell, Maurício Cantor, Lindy Weilgart and colleagues with the Pacific field and archive teams, [2022](https://doi.org/10.1073/pnas.2201692119), [OSF](https://osf.io/ae6pd/) v2. Thanks to @eugeneasib for the parent filter. Codex agents wrote the scripts. Independent eligibility counts and a tree-based replay using the parent filter reproduced the main results.

From repository root with Python 3.11.6, NumPy 2.3.5 and SciPy 1.17.1, expect five empty diffs. The scripts check the input hash. No manual joins.

```sh
set -e
d=$(mktemp -d)
curl -fsSL 'https://osf.io/download/9hwmj/?version=2' -o "$d/v2.csv"
p=experiments/first-archive
for s in support verify score replay order; do
  python -IB "$p/$s.py" "$d/v2.csv" > "$d/$s.txt"
  diff -u "$p/$s.txt" "$d/$s.txt"
done
```
