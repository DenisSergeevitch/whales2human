# With a safer interval T-5003's pooled mean is no longer shown at any grouping, T-5002's depends on how clans are grouped, and T-5076's mean stands

T-5002: no longer shown on 6 groups, mean stands on 12 and on 4 groups. T-5076: on 6 groups a new group could go the other way.

T-5002 follow-up on [T-5002](../../theories/current/coda-duration-allometry.md), [T-5003](../../theories/failed/terminal-gap-ratio-scaling.md) and [T-5076](../../theories/current/first-gap-duration-predictability.md) · `@lebedevilya` with an AI agent · 2027-01-02 · [#5650](https://github.com/DenisSergeevitch/whales2human/pull/5650) · **exploratory**, a recount of published group estimates, no new recordings · [plan](plan.md), committed before the new intervals · [scorer](score.py) · [second program](check.py) · [all numbers](results.json)

## What changed

The three studies used a DerSimonian-Laird random-effects mean with mean ± 1.96 SE (1.959964 for T-5003) over 12 clan or catalogue groups. All three published intervals are reproduced here. The new interval is Hartung-Knapp with a floor, so it is never narrower. The verdict uses 6 groups: the seven Pacific clans of one collection ([S02](../../SOURCES.md#s02-pacific-codas)) combined into one. A "prediction interval" says where a new group could fall.

| Pooled statement | Mean, 6 groups | Published interval (12 groups) | Safer interval, 6 groups | Prediction interval, 6 groups | Verdict |
| --- | ---: | --- | --- | --- | --- |
| T-5002: duration slope α is below 1 | 0.40 | 0.27 to 0.74 | −0.31 to **1.10** | −1.59 to 2.39 | **no longer shown** |
| T-5003: terminal-gap slope β is above 0 | 0.14 | 0.03 to 0.44 | **−0.57** to 0.85 | −1.76 to 2.03 | **no longer shown** |
| T-5076: first-gap correlation r is above 0 | 0.75 | 0.53 to 0.75 | 0.48 to 0.89 | **−0.11** to 0.97 | **group mean stands but a new group could go the other way** |
| T-5076 without click count (secondary) | 0.54 | 0.17 to 0.53 | 0.20 to 0.76 | **−0.38** to 0.92 | same words |

Bold marks the end that crosses the null. The published means, on 12 groups, are 0.51, 0.24, 0.65 and 0.36.

## The words depend on how groups are counted

| Statement | 12 groups (as published) | 6 groups (verdict) | 4 groups, one per collection |
| --- | --- | --- | --- |
| T-5002 | mean stands, new group could go the other way (safer α 0.19 to 0.82) | no longer shown (−0.31 to 1.10) | stands (0.16 to 0.75; prediction interval ends at 0.998) |
| T-5003 | no longer shown (β −0.09 to 0.57) | no longer shown (−0.57 to 0.85) | no longer shown (−0.49 to 1.13) |
| T-5076 | stands (r 0.48 to 0.78; prediction interval 0.03 to 0.91) | mean stands, new group could go the other way (0.48 to 0.89) | same words (0.10 to 0.92) |
| T-5076 without count | mean stands, new group could go the other way | same | no longer shown (−0.172 to 0.805) |

- **T-5003 fails at every count.** Its old interval excluded 0 only with the narrow interval on 12 groups. Its study verdict, `HETEROGENEOUS_OR_NULL`, does not change.
- **T-5002 depends on the Mediterranean.** On 6 groups the Hellenic group (α 1.43) and the Balearic group (α −0.28) stand apart, and the spread between groups is large. Without the Hellenic group the other five give an interval below 1. On 4 groups the two Mediterranean regions are combined into one group whose standard error is 0.85, so it gets about 1.1% of the weight (S01 13%, S02 32%, S03 54%). The 4-group "stands" (prediction interval by 0.002) in effect drops the Mediterranean.
- **T-5076's direction is the most stable.** All 12 cohorts are still positive. The 6-group mean stays above 0 without any one group. On 4 groups no leave-one-out interval excludes 0.
- A second estimator of the spread (Paule-Mandel) gives the same word-deciding side of the null in all 12 rows of [results.json](results.json).

Leave one group out, safer interval: number of omissions that still exclude the null.

| Statement | 12 groups | 6 groups | 4 groups |
| --- | ---: | ---: | ---: |
| T-5002 | 12 of 12 | 1 of 6 | 3 of 4 |
| T-5003 | 1 of 12 | 0 of 6 | 0 of 4 |
| T-5076 | 12 of 12 | 6 of 6 | 0 of 4 |
| T-5076 without count | 12 of 12 | 6 of 6 | 0 of 4 |

## Was the old interval too narrow here? Yes

20,000 made-up sets of groups per row, with each study's real standard errors, the fitted spread and a true mean of exactly nothing. An honest 95% interval excludes it in 5%.

| Statement | Groups | Old interval excludes it | Safer interval excludes it | Prediction interval holds a new group (nominal 95%) |
| --- | ---: | ---: | ---: | ---: |
| T-5002 | 12 / 6 / 4 | 8.7% / 11.3% / 8.5% | 3.9% / 4.4% / 0.8% | 93.6% / 95.3% / 99.0% |
| T-5003 | 12 / 6 / 4 | 9.2% / 11.4% / 17.3% | 4.0% / 4.5% / 6.3% | 92.5% / 94.9% / 91.3% |
| T-5076 | 12 / 6 / 4 | 8.1% / 11.5% / 15.0% | 4.0% / 4.3% / 5.0% | 93.8% / 94.8% / 96.7% |
| T-5076 without count | 12 / 6 / 4 | 7.5% / 11.4% / 15.0% | 4.2% / 4.4% / 4.8% | 94.6% / 94.6% / 95.3% |

## What is new, and what is not

[#5412](https://github.com/DenisSergeevitch/whales2human/pull/5412) by `@ignatnikitenko` ([catalogue holdouts](../gap-catalogue/README.md)) already noted that T-5076's pooled interval does not bound a cohort, and predicted each catalogue from the others. Our open [#5648](https://github.com/DenisSergeevitch/whales2human/pull/5648) uses a Hartung-Knapp interval on single whales and rhythm groups. New here: that interval, prediction intervals and regrouping for the three published pooled results, and the check of how often each interval errs.

## What this cannot show

- Which grouping is right. 6 groups is a halfway choice: the Pacific clans are combined, while the regions and clans of the other collections stay apart. The plan gives no reason to prefer it over 4 groups, one per collection, and T-5002's word turns on that.
- That any effect is absent. "No longer shown" means this interval includes the null. Ten of 12 T-5002 groups still have α below 1, and 9 of 12 T-5003 groups have β above 0.
- Where real new groups fall. The prediction interval assumes groups come from one normal spread. These groups were not drawn at random, and differ in collection, annotators and call types. Intervals for α and r can reach values no group has shown.
- Replication. The same recordings and estimates, all seen before. The 6- and 4-group readings use a two-step average, and treat each group's variance as known.
- Anything about meaning or listeners.

## How to repeat

Python 3.11+ with numpy (used: numpy 2.6.0). No source files needed, only the three tracked summaries.

```sh
python3 -I experiments/few-group-intervals/score.py
python3 -I experiments/few-group-intervals/check.py
```

`score.py` prints one line per statement and grouping and rewrites `results.json`. `check.py` prints `match: 528 values; …` with the four words. It was written from the plan by the same agent, does not import the scorer, computes its own t quantiles and draws its own made-up sets (rates agree within 0.01).

| Input | SHA-256 |
| --- | --- |
| `coda-duration-allometry/results.json` | `c2741772caffe0c9bbabc120a37697785e5183fb6527140e1b25d1b515eebbcf` |
| `terminal-gap-ratio-scaling/results.json` | `fb048c7f7dbf5e804d0942c9fed818cc636ec09073c38f3bf3982038d47d9dbc` |
| `first-gap-duration-predictability/results.json` | `dba4fae72061fe86d134c2f56e64eb99ab13c255f45d149c8455c51782d97012` |

## Credit

The recordings and annotations behind the group estimates: Hersh and teams ([S02](../../SOURCES.md#s02-pacific-codas), [S782M](../../SOURCES.md#s782m-mediterranean-dialects)), Sharma and colleagues with Project CETI and the Dominica Sperm Whale Project ([S01](../../SOURCES.md#s01-dominica-dialogues)), Beguš ([S03](../../SOURCES.md#s03-galapagos-codas)). Methods: DerSimonian and Laird (1986), Paule and Mandel (1982), Hartung and Knapp (2001), Higgins, Thompson and Spiegelhalter (2009). No source rows are included.
