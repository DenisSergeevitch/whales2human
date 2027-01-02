# Can differences between recordings explain 41 early returns?

**They cannot bring the expected count down to 41 with these clocks.** Even with a separate rule for each of 59 recording files, the expected count is at least **48.59** or **48.57** under the two repairs. The data give 41 in both. This does **not** say how unusual one count of 41 is.

2026-12-29 · @vivogf · [#4985](https://github.com/DenisSergeevitch/whales2human/pull/4985) · [fixed plan](https://github.com/vivogf/whales2human/blob/3021c5e307de1f707d6b24004cd51a03e6740de7/experiments/race-ranks/recordings-plan.md) · exploratory, same known outcomes

## What changes between recordings?

[The original race](race-ranks.md) asked which role starts next. A flexible rule for pairing their delays could reproduce both win totals on the original data. Here we also ask **when**. W is the focal label. C pools the other labelled voices, including newcomers. At one second after W starts, take cases where C has joined. Among those with a known first role in the next 15 seconds, count a win if C starts first within three seconds of that decision. Thus 274 joined windows give 266 scored, eight unresolved, 100 C first, **41 early** and 59 later on either repair. Roles are local annotations. An early C need not be the joiner.

[The previous check](https://github.com/DenisSergeevitch/whales2human/pull/4977#issuecomment-8185846802) left a gap. One rule for pairing delay ranks everywhere could not fit 41. A different rule for every window could. Background or group composition might change between recordings. Here the rule can change with every tag × full REC, including 17 files with just one scored window. As an intermediate check, we allow a different rule per deployment. We allow the chance of both sides starting to vary freely in **each** window, unlike the product restriction in [#4977](https://github.com/DenisSergeevitch/whales2human/pull/4977).

| Repair and fit | Scored | Early | One rule overall | Per deployment | Per file |
| --- | ---: | ---: | ---: | ---: | ---: |
| Split | 266 | 41 | 54.65353 | 52.28329 | 48.59738 |
| S01 starts | 266 | 41 | 54.65348 | 52.26872 | 48.57514 |
| Split, refit without 061b | 162 | 12 | 17.70309 | 16.64680 | 14.93995 |
| S01 starts, refit without 061b | 162 | 12 | 17.69543 | 16.63914 | 14.91737 |

The last three columns are **lower bounds**, rounded down. The actual minima may be higher. The first two per-file comparisons were the planned test. The last two remove 2 March 2015 from both fitting and scoring. It supplied 104 windows and 29 of the 41 early wins. The other 47 files include 13 singletons. Keeping the forecasts fixed instead, dropping each deployment in turn leaves gaps of 4.51 to 9.18 and 4.49 to 9.15 above the remaining count (ranges rounded outwards).

## Why the bound holds

We keep the [corrected T-1806 clocks](after-overlap.md) fitted away from each scored deployment, including separate clocks for local C voices. Keep each side's delay distribution conditional on starting, the same whether it starts alone or alongside the other side. Let c be the chance C starts, w the chance W starts and h the chance both start. Given both, q is the chance C wins early under the chosen rank rule. When alone C wins early with probability r ≥ q. So the contribution conditional on a start is

    ((c − h)r + h q) / (w + c − h) ≥ c q.

The numerator is at least c q and the denominator at most one. This works even for a pairing concentrated on a curve. Within each file use one joint distribution of W and C delay ranks, each uniform. No symmetry requirement.

Divide each rank axis into 128 bins. Count only cells where C must already have started and W must still be waiting at a rate boundary by three seconds. A cell contributes c at most once per window. Grid lines have zero probability. After summing cells in a file, each row and column has probability 1/128. Thus row and column prices whose sum never exceeds the cell cost give a lower bound on the expectation after division by 128. We check every inequality in integers and match the sum of prices to a feasible permutation. Then add the file bounds, once per file.

The guarantee is for the supplied binary64 clock edges and rates. We accumulate their exact decimal products, trapping inexact arithmetic. We enclose each CDF by rounding survival to 50 significant digits, flooring survival times 10¹⁸ and padding the resulting CDF integer by −2 and +1. This covers both the rounding and the floor. Round the W rank up, the C rank down, and floor each weight to units of 10⁻¹⁰. The two summed integer costs are 62204659186950 and 62176188263095, each compared with 41 × 128 × 10¹⁰.

## Why 41 can still happen

For this **separate illustration** fix independent clocks inside each window. Keep every window's early probability unchanged. Vary only which indicators use the same uniform draw. Within a group each indicator fires below its own probability. Convolve the group count distributions, taking different groups independent.

| Repair | Mean | Observed or fewer, independent draws | One draw per file | One draw per deployment |
| --- | ---: | ---: | ---: | ---: |
| Split | 75.820 | 7.89 × 10⁻⁹ | 3.51% | 17.14% |
| S01 starts | 75.674 | 8.83 × 10⁻⁹ | 3.57% | 17.27% |
| Split without 061b, ≤12 | 28.778 | 0.00511% | 2.54% | 20.34% |
| S01 starts without 061b, ≤12 | 28.691 | 0.00546% | 2.59% | 20.54% |

These probabilities apply to the indicated constructions, **not** to an estimated population or to a model attaining the lower bound. Sharing a draw is a stress test. Overlapping windows can constrain one another. As in [T-2720](reply-witness.md), no single stream of marks is guaranteed to realize the draws. This table supplies neither a significance test nor limits on all possible joint laws.

## Where the gap comes from

[Deployment groups](../../tools/encounter-register.md), with one primary tag per deployment, kept together across midnight. Sibling tags only screen for disputed marks. Files, windows and observed counts agree across repairs. File bounds below are rounded down. Some observed counts exceed the corresponding lower bound, including both wins on 119a.

| Tag | Files | Singletons | Scored | Early | Split | S01 starts |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 061b | 12 | 4 | 104 | 29 | 31.356 | 31.349 |
| 078a | 3 | 1 | 13 | 5 | 3.756 | 3.748 |
| 085a | 11 | 2 | 60 | 1 | 4.080 | 4.080 |
| 090a | 9 | 3 | 24 | 2 | 2.847 | 2.847 |
| 091b | 5 | 1 | 16 | 0 | 1.982 | 1.990 |
| 097a | 1 | 0 | 4 | 0 | 0.519 | 0.519 |
| 100b | 4 | 1 | 10 | 1 | 0.793 | 0.793 |
| 103a | 5 | 2 | 13 | 0 | 1.219 | 1.219 |
| 106a | 3 | 0 | 11 | 1 | 1.031 | 1.016 |
| 114b | 2 | 1 | 5 | 0 | 0.080 | 0.080 |
| 115b | 1 | 0 | 2 | 0 | 0.351 | 0.351 |
| 119a | 2 | 2 | 2 | 2 | 0.425 | 0.425 |
| 134a | 1 | 0 | 2 | 0 | 0.152 | 0.152 |

Both repairs keep the local role labels. We make no further adjustments to the relative start times. [Shared clicks, echoes, missing surface marks, mixed local labels and uncertain tag attachment](../../tools/known-faults.md) remain relevant. There is no test of an absent response. No new encounter, audio or independent identification. The [joining guide](joining-summary.md) and [timing stop rules](shared-rhythm.md#when-to-revisit-a-timing-question) stand. A useful next test would measure both wait distributions on new paired encounters and check calibration by activity **within** recordings before attributing this gap to an interaction.

## Replay

From the repository root with Python, NumPy and SciPy (tested with 3.12.16, 2.6.0 and 1.18.1), supply these paths. Verify SHA-256 before use. Original recordings and annotations by the Dominica Sperm Whale Project. The two tables overlap and the [13 deployments](../../experiments/race-ranks/plan.md#fixed-inputs-and-clock-construction) also overlap S06. Separate terms for the tables are unclear. No data included.

- S19A is the [retagged CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) by [Assayag, Gero, Paradise and Diamant](../../SOURCES.md#s19a-retagged-deployment), SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
- S01 is the [dialogues CSV](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv) from [Sharma et al., Project CETI and DSWP](../../SOURCES.md#s01-dominica-dialogues), SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`.
- FIX is a folder with [the pinned repair](https://github.com/sergey-nechaev/whales2human/tree/0bda57ab2b13b4d8126a035b09c4a59c16f3be76/experiments/s19a-rows) by @sergey-nechaev. Use mend.py (`ef3cc9354ed76bdcd763c9cb080787f31c097dda4bcdad508271ac068c2aac17`) and rows.csv (`cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494`). Both versions use duration to identify the gaps, remove repeated clicks within a row (gaps under 1 ms) and split joined rows using those judgements. The second uses S01 starts for added rows. No new hand decisions.

```sh
python3 -I -B experiments/race-ranks/test_recordings.py
OUT=$(mktemp -d) || exit 1
mkdir "$OUT/split" "$OUT/clock"
python3 -I "$FIX/mend.py" "$S19A" "$OUT/split/retagged.csv"
python3 -I "$FIX/mend.py" "$S19A" "$OUT/clock/retagged.csv" --s01 "$S01"
python3 -I -B experiments/race-ranks/recordings.py "$OUT/split" "$OUT/clock"
```

Keep OUT outside the repository. It contains source data. The [program](../../experiments/race-ranks/recordings.py) checks the two [repair hashes](../../experiments/race-ranks/recordings-plan.md) through a temporary manifest. It prints both numerators above, deployment deletions and the final comparison `True`. A separate local reconstruction using [the integer-time reader](../../experiments/race-ranks/check.py) with each repair hash in place of the original matched all scored tag, REC, anchor line, winner and early flags. The independently formed costs gave the same assignment totals for each grouping and refit. Individual probabilities agreed within 4 × 10⁻¹⁶. Both calculations use SciPy assignment. Only the main one checks every price inequality. The separate reconstruction is a cross-check on the same data.
