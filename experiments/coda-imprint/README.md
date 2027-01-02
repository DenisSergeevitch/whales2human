# How to check a trace inside one coda

T-4003 · [#4003](https://github.com/DenisSergeevitch/whales2human/pull/4003)
· 27 December 2026 · Performed by: @weals-theater with OpenAI Codex

[Question and results](../../theories/failed/coda-imprint.md) ·
[Plan](plan.md) · [Additional control](overlap.md)

## Replay

Use Python 3.11 or later, NumPy and SciPy. Tested with Python 3.12,
NumPy 2.3.5 and SciPy 1.16.2 from the root of this revision.

```sh
python3 -I experiments/coda-imprint/check.py
python3 -I experiments/coda-imprint/score.py DATA
```

The first command needs only NumPy. It fits a known pulse under a
slope, tests both orders, a symmetric schedule and an exact cutoff of
1.5. Three overlapping windows are checked by planting eight complete
recordings. The second command rebuilds comparisons from source files.
It checks hashes, including the LF versions of both local tables, and
prints rates, example CSV line numbers and omissions. It also checks
squared residuals, both planted alternatives and a change of axis sign
on 114b. No machine learning package, random field simulation, network
or credential needed to score.

Keep the following files outside the checkout, under DATA.

- **S06/** contains twelve Jacobs et al. v2 files (CC BY 4.0).
  Use the [S06 catalogue](../../SOURCES.md#s06-depth-and-posture)
  and names such as `sw14_106aprh10.mat` for the
  [listed tags](plan.md#fixed-inputs). Use the repository
  [reader](../../tools/s06.md) with end repair. These are native sensor
  axes. A constant sign change affects both fitted and observed
  coordinates, preserving all inner products. A tag slipping during
  the recording could change the relation between them.
- **S19A/** contains `dswp-2014-2016-retagged-maor-2025.csv` from
  [Assayag et al.](../../SOURCES.md#s19a-retagged-deployment), aab40e2.
  Link only. See the [S19A and S06 digests](../same-call/inputs.sha256).
- **S429C/** contains `clall.txt`, under Related Files in Tiago A.
  Marques's [analysis supplement](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
  f35af43, SHA-256
  `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`.
  Tag and sss only, no separate licence identified, local analysis only.

Credit the Dominica Sperm Whale Project for fieldwork, the original
tag and annotation teams, @yesetsissenov for the
[wear estimates](../../SOURCES.md#s1821w-wear-estimates) and
@lemonleks for the later 461-link S19A
[pair inventory](../../SOURCES.md#s3092l-cross-tag-links)
(LF digest ending in 45c8b). The local tables are derived from the
same observations. No new recording is added.

## What amplitude is enough?

Consider the detrended three-axis samples as one long vector. Let
p and q be the pulse sums for the listed and reversed gaps, m their
mean and u half their difference. All are on the same sample grid.
Subtract the squared residual for p from that for q and divide by
four. This gives (y−m)·u. The outer clicks make identical contributions
to p and q and cancel in u.

Inject αp and αq separately onto the same background b. At the
correct scale the signed margins for the two true orders are

```text
α ||u||² + b·u          α ||u||² − b·u .
```

Above α = |b·u|/||u||² both orders win. Below it, one of the two
wins. At a positive threshold one wins and one ties. At zero amplitude
the balanced score is half. If u vanishes no strength can separate
these choices. With weights divided equally between shifts, calls
within date, and dates, the **infimum** for 60% correct is the
20th percentile of finite and infinite thresholds together. Each
resolved case contributes half a point above the 50% starting level.
Use exact fractional weights for that percentile. This is a sensitivity
calculation for one measurement rule. It places no upper limit on
information available to a different rule.

For simultaneous addition the background term in each window becomes

```text
b·u + α sum_j v_j·u
```

where v_j is the neighbouring pulse sum for one of its two orders,
projected off a line **in this window**. A pulse outside the window
adds zero. Marginalizing the remaining independent fair signs therefore
weights each local assignment equally. The mean of these local means
is the mean over complete recordings by linearity of expectation.
No independence of measured windows is required. For the separate
fixed-scale check the extra term instead equals (α−1)m·u.

## Counts and controls

Rates in percent. Within cells the order is actual / shifted by
±17 s. The two F columns refer to S19A Focal. Plant uses the F1
schedules with α = 1. The 24-click columns use regular marks,
with one five-click control per group. See the
[summary](../../theories/failed/coda-imprint.md) for equal-date rates.

| Tag | F1 / F0 cases | F1 acceleration | F0 acceleration | Plant | Groups | 24-click acceleration |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 14_106a | 16 / 10 | 56.25 / 56.25 | 80.00 / 35.00 | 50.00 | 57 | 49.12 / 50.88 |
| 14_114b | 18 / 12 | 72.22 / 41.67 | 75.00 / 33.33 | 56.94 | 54 | 50.00 / 50.00 |
| 14_119a | 15 / 30 | 60.00 / 33.33 | 60.00 / 50.00 | 55.00 | 61 | 49.18 / 45.08 |
| 15_061b | 149 / 396 | 39.60 / 51.34 | 49.49 / 47.47 | 60.91 | 96 | 67.71 / 45.83 |
| 15_078a | 32 / 53 | 46.88 / 50.00 | 64.15 / 41.51 | 59.38 | 34 | 58.82 / 47.06 |
| 15_085a | 94 / 73 | 52.13 / 50.53 | 49.32 / 47.26 | 53.19 | 47 | 55.32 / 46.81 |
| 15_090b | 23 / 124 | 56.52 / 63.04 | 53.23 / 49.19 | 50.00 | 105 | 51.43 / 56.19 |
| 15_091b | 32 / 54 | 56.25 / 45.31 | 55.56 / 50.00 | 57.03 | 137 | 64.23 / 44.89 |
| 15_097a | 9 / 22 | 44.44 / 44.44 | 50.00 / 54.55 | 55.56 | 65 | 53.85 / 48.46 |
| 15_100b | 23 / 59 | 39.13 / 50.00 | 61.02 / 55.93 | 54.35 | 34 | 70.59 / 47.06 |
| 16_103a | 19 / 45 | 42.11 / 63.16 | 57.78 / 50.00 | 50.00 | 100 | 48.00 / 53.00 |

16_133a had 18 / 8 and nine search groups, below ten, so the entire
date was excluded. On 085a the listed order won on S19A line 1538
and lost on 1526. On 100b the corresponding examples are 2932 and
2942. Lines include the header. Another Codex calculation from the
plan using QR and direct residuals agreed on both roles' acceleration
scores and the F1 strength-one control across the 11 dates. This
checks arithmetic on reused material.

Regular training clicks are in even 120 s blocks, at least 60 s
from coda starts. Even taking the 17 s shifts, every search test
window remains inside its odd block with at least .5 s to the
boundary, beyond the .35 s reach of a training pulse fit. A shifted
coda window reaches at most 19.5 s from its start. Training and test
cannot share a sensor sample. Nearby test windows can still depend
on one another. The same deployments were used in prior work.

The six deletion groups on included dates are 061, 106, 103,
078/085/090, 119/091/097 and 114/100. Links use all S19A views.
One-date omissions give F1 49.33–52.64% with advantages of
−1.41 to +3.75 points over shifts and −9.33 to −6.63 over F0.
Group omissions give F1 50.46–52.59%. For the 24-click control
these two ranges are 54.77–57.03% and 55.05–57.03%. The planned
55% applies to the overall rate only. Omitting 100b, for example,
brings it below that threshold. These are sensitivity ranges over
the available dates, without a claim of independent trials.

| Strength of plant in F1 windows | 0 | 1 | 2 | 4 | 8 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Reader knows the amplitude | 50 | 54.76 | 58.66 | 62.91 | 71.72 |
| Reader assumes strength one | 50 | 54.76 | 58.03 | 61.98 | 67.07 |

[Simultaneous planting](overlap.md) gave exactly the first row.
None of these 430 selected F1 windows contained any of another
selected F1 plant, maximum neighbourhood zero. This does not exclude
other marks or shared movement on the original recording.

## After seeing the two roles

[Exchanging interior rhythms](another.md) gave the following date
breakdown. Rates are percentages for F0. Last column gives the F1
pair count and its own minus substituted difference in percentage
points. A role with fewer than three pairs on a date is excluded.

| Date by tag | F0 pairs | Own vs reverse | Substitute vs reverse | Own vs substitute | F1 pairs / difference |
| --- | ---: | ---: | ---: | ---: | ---: |
| 106 | 2 | — | — | — | 5 / −10.00 |
| 114 | 5 | 70.00 | 70.00 | 40.00 | 8 / −12.50 |
| 119 | 12 | 62.50 | 79.17 | 37.50 | 6 / 0.00 |
| 061 | 184 | 49.18 | 49.73 | 51.63 | 68 / −1.47 |
| 078 | 23 | 60.87 | 60.87 | 47.83 | 14 / −7.14 |
| 085 | 31 | 48.39 | 51.61 | 48.39 | 42 / +9.52 |
| 090 | 55 | 54.55 | 53.64 | 50.00 | 9 / 0.00 |
| 091 | 24 | 60.42 | 60.42 | 60.42 | 14 / +3.57 |
| 097 | 9 | 55.56 | 66.67 | 44.44 | 2 / — |
| 100 | 25 | 60.00 | 62.00 | 38.00 | 10 / 0.00 |
| 103 | 19 | 57.89 | 36.84 | 60.53 | 7 / −21.43 |

All primary cases, moving only A earlier / later by the given seconds.

| Offset | F1 | F0 |
| --- | ---: | ---: |
| 0 | 51.41 | 59.59 |
| .1 | 47.40 / 48.48 | 56.02 / 57.72 |
| .2 | 45.29 / 47.26 | 55.22 / 57.52 |
| .5 | 49.05 / 49.57 | 46.87 / 49.97 |
| 1 | 47.05 / 55.42 | 49.78 / 49.17 |
| 2 | 52.31 / 48.06 | 48.41 / 47.25 |
| 5 | 44.11 / 48.38 | 46.60 / 50.49 |
| 17 | 49.11 / 50.72 | 44.77 / 48.73 |

[Distance and sensitivity check](scale.md) on retained exchange pairs.
No two compared schedules coincided exactly. Distances give the pooled
quartiles of the mean absolute displacement of an interior click, in
ms. Rates for planted orders give dates equal weight, α=0 always 50%.

| Role and comparison | Quartiles in ms | α=1 | 2 | 4 | 8 | α for 60% |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 own vs reverse | 34.74 / 167.56 / 312.90 | 55.04 | 58.76 | 64.41 | 72.31 | 2.43 |
| 0 substitute vs reverse | 34.57 / 167.82 / 312.73 | 55.47 | 59.81 | 64.53 | 72.59 | 2.11 |
| 0 own vs substitute | 7.10 / 13.76 / 23.57 | 52.32 | 54.09 | 57.88 | 62.63 | 5.70 |
| 1 own vs reverse | 27.50 / 151.25 / 301.35 | 54.60 | 57.82 | 62.84 | 71.27 | 2.82 |
| 1 substitute vs reverse | 27.58 / 152.42 / 301.84 | 53.89 | 58.89 | 62.98 | 71.11 | 2.86 |
| 1 own vs substitute | 5.06 / 8.84 / 13.37 | 51.92 | 52.97 | 55.10 | 59.48 | 8.16 |

## Type overlap

Following [@crimeacs's review](https://github.com/DenisSergeevitch/whales2human/pull/4003#issuecomment-8123238539),
rerun the second [replay command](#replay) and find `type review` for
each role. Count each retained pair once. Compare the two original
S19A rows within each field before stretching either call. The last
column requires mean absolute interior displacement of at least one
sample in **each** direction of exchange.

| Focal | Pairs | Same `guy_coda_type` | Same `decision_tree_coda_type` | Different under both | Both ≥100 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0 | 387 | 371 | 370 | 10 | 8 |
| 1 | 183 | 180 | 179 | 1 | 1 |

Of the 16 Focal 0 pairs differing in the first field, 15 came from
061b and one from 078a. These are descriptive counts after scoring.
Neither type field was used in pairing or scoring.
