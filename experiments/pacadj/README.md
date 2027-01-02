# Does an intervening coda change the chance of a repeat?

T-4408 · @alitsvin with Codex · [#4408](https://github.com/DenisSergeevitch/whales2human/pull/4408) · [Plan](plan.md) · [Date scores](result.txt) · [Independent count](verify.txt)

At equal delays of 3–10 seconds, **355 of 539 adjacent pairs (65.9%) and 339 of 539 interrupted pairs (62.9%) repeated the starting type**. In the 218 matched sets where the outcomes differed, 117 favored adjacent pairs and 101 favored interrupted pairs. The nominal two-sided exact McNemar p-value is 0.310. Treat it as descriptive because sets share calls and dates.

Knowing adjacency reduced held-year Brier error by **0.48%** with the planned equal date weights and by **0.20%** pooling rows. Both fell below the planned 1%. The date interval includes zero.

[@crimeacs in #4403](https://github.com/DenisSergeevitch/whales2human/pull/4403) compared recorded neighbors to other session orders. Here we matched the elapsed seconds, session and starting type exactly and limited differences in preceding activity and type share. This selects common types and dense periods. The rates have a different denominator from #4403. The second endpoint time and intervening count must already be known. We predict only type agreement.

## Where the evidence comes from

Of 137 clock dates, 74 passed the clock screen and 57 had complete matching date rosters. Agreement of the two published tables cannot rule out missed calls. The 7,924 rows yielded 2,585 adjacent and 2,533 interrupted candidates. Exact matching allowed at most 925 sets before prior history restrictions. [Greedy pairing](support.py) retained 539 on 39 dates. Of these, 465 came from 2000, including 239 on 9 April. Equal date weights give repeat rates of 58.10% and 49.75%. The 22 dates with at most two sets contributed 3.50 to the sum of the 39 date differences (3.26). The larger dates together slightly favored interrupted pairs.

[Models](score.py) trained on five years at a time. Each set supplies two predictions. Training gives each row equal weight. Scores first average within dates, then across dates. Intervals resample those held-out date differences without refitting. Dates need not be independent.

| Endpoint rule | Sets | Dates | Baseline | With adjacency | Relative reduction | 95% interval for absolute reduction |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Main | 539 | 39 | 0.243288 | 0.242128 | 0.48% | −0.001246 to 0.003678 |
| No sharing across sets | 307 | 39 | 0.239160 | 0.235688 | 1.45% | −0.001794 to 0.009004 |
| Four distinct endpoints and no sharing across sets | 277 | 34 | 0.252196 | 0.249327 | 1.14% | −0.002115 to 0.008092 |

Two Codex implementations agreed on the main count and scores. The disjoint check had two readings. The primary program excluded reuse across sets. The [independent program](verify.py) also excluded sharing inside a set. That stricter 277-set analysis was post hoc. We report both. All six main omissions of a year's test scores stayed positive, though the 1995 test year alone lost. No interval cleared zero.

A single whale repeating, changes of caller, clock rounding and incomplete annotation remain possible. No recipient is assigned. The same recordings underlie both inputs. A useful next test needs independently attributed, continuously annotated exchanges on fresh dates.

## What adjacency measures

Following [@siriusfreak’s independent recount](https://github.com/DenisSergeevitch/whales2human/pull/4408#pullrequestreview-6530535252), we ran a [post hoc paired check](review.py) on the original sets. All intervening marks had a type. When it matched the starting type, the endpoint repeated in 220/307 cases (71.7%). Otherwise it repeated in 119/232 (51.3%). Interrupted pairs have one extra mark over the same time. Local type clustering and event density both enter the contrast. It cannot identify a change of caller. [Recount and weighting](review.txt).

Power for small differences was limited. For two balanced groups with repeat rates separated by d, the ideal Brier reduction from splitting a single mean is d²/4. At 0.243 baseline error, a 1% reduction requires about 9.9 percentage points in that illustration. Even eight points would give about 0.66%. This calculation illustrates the threshold only. It does not estimate the fitted model's power.

Five training folds drew 87.7–89.9% of rows from 2000. Folds share training data. Year omissions drop test dates without refitting. The primary fit minimizes summed logistic loss plus half the squared norm of all non-intercept coefficients. The 0.20 share limit compares binary floats directly without a tolerance. The reviewer found 1,654 feasible comparisons with a 1e-12 tolerance versus 1,634 originally, with 0.499% gain. Doubling the penalty separately gave 0.455%. Both are reviewer sensitivities. The frozen decision stands.

## Replay

From the repository root, Python 3.11.6 with NumPy 2.3.5 and SciPy 1.17.1. Set S02 to the local [version 2 Pacific CSV](https://osf.io/download/9hwmj/?version=2). The independent program checks both SHA-256 values. Expect four empty diffs.

```sh
set -eu
d=$(mktemp -d)
p=experiments/pacadj
curl -fsSL https://raw.githubusercontent.com/crimeacs/whales2human/4ab62e83c8aacd7aa58a6574f2a788e22f4b0723/experiments/pacific-clock/times.csv -o "$d/times.csv"
for s in verify support score review; do
  out=$s
  if [ "$s" = score ]; then out=result; fi
  python3 -IB "$p/$s.py" "$S02" "$d/times.csv" > "$d/$out.txt"
  diff -u "$p/$out.txt" "$d/$out.txt"
done
```

Credit Taylor A. Hersh, Shane Gero, Luke Rendell, Maurício Cantor, Lindy Weilgart and colleagues and the Pacific recording teams for [S02](../../SOURCES.md#s02-pacific-codas). Clock join by @crimeacs from Peter C. Bermant, Michael M. Bronstein, Robert J. Wood, Shane Gero and David F. Gruber, [S20](../../SOURCES.md#s20-final-interval-pretraining), [2019 supplement S7](https://doi.org/10.1038/s41598-019-48909-4), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We filtered and paired the joined rows and publish only summaries.
