# T03 · Who decided that the call ended?

**Question.** Does the slowdown in [W01](../../discoveries/closing.md) predict a genuine ending, or does it partly anticipate how researchers draw a boundary around a run of clicks?

**Status on 20 December 2026: open and inconclusive.** A local, pre-registered diagnostic reanalysis found large descriptive differences between annotation batches, but the date-clustered permutation null did not support the batch explanation. It also failed the pre-registered consistency requirement for a clan-independent structural explanation. This is **exploratory**, not independent biological replication, because the same collections were already scored in W01/F03.

## Registered batch-versus-clan diagnostic

The frozen plan is in [experiments/t03-batch-vs-clan-preregistration.md](../../experiments/t03-batch-vs-clan-preregistration.md) (first plan commit `395b91e`; a pre-scoring clarification commit `48174fa` resolved the S02 location shorthand `JPN` to `JPN_Og` and stated the upper-tail test for nonnegative partial R²). The implementation is [experiments/t03_batch_vs_clan.py](../../experiments/t03_batch_vs_clan.py) (implementation commit `eac28d3`). No W01 threshold or endpoint was changed after scoring. A development run used deliberately small resampling counts only to check syntax and control totals; all inference below uses the registered 10,000 permutations and 10,000 bootstrap resamples.

The acoustic rule, trigger time and matched-peer comparison are exactly those of [W01](../../discoveries/closing.md). The primary endpoints were:

- `Y_imm`: no clicks remain after the first qualifying gap of at least 100 ms (`rem == 0`).
- `Y_w01`: at most two clicks remain (`rem <= 2`).
- `Delta_w01`: `Y_w01` minus the same-date matched-peer expectation.
- `G_cliff`: the tail of internal intervals from the gap ending at click nine onward. Percentiles use the nearest-rank rule; inferential contrasts first summarize the 95th percentile within each date.

The independence unit was a whole recording date. The primary decomposition used S02 rows with a known clan: **263 forecasts on 40 dates, 19 batches and 5 clans**. Rows with missing clan contributed **22 forecasts on 7 dates** and were excluded only from the primary factorial decomposition; they were retained in the overall launch control and in the explicit missing-clan sensitivity.

## What happened

The launch controls reproduced exactly:

| Source | Eligible | No forecast | Within two / forecasts | Remaining clicks [0, 1, 2, 3+] | Matched vs expected |
| --- | ---: | ---: | ---: | --- | ---: |
| S02 Pacific | 354 | 69 | **268/285** | 195, 66, 7, 17 | **123/129 vs 105.17** |
| S03 separate Galápagos | 18 | 5 | **10/13** | 8, 0, 2, 3 | no matches |
| S01 Dominica development | 115 | 41 | **71/74** | 8, 46, 17, 3 | **52/54 vs 32.67** |
| S05 birth encounter | 96 | 12 | **79/84** | 15, 42, 22, 5 | **72/76 vs 42.17** |

### Attrition and exclusions

| Source | Total rows | Rows with at least 8 gaps | Eligible | No forecast | Forecasts | Matched | Eligible / forecast dates |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| S02 Pacific | 24,237 | 2,069 | 354 | 69 | 285 | 129 | 56 / 47 |
| S03 separate Galápagos | 687 | 57 | 18 | 5 | 13 | 0 | 8 / 6 |
| S01 Dominica development | 3,840 file rows | 198 development rows | 115 | 41 | 74 | 54 | 5 / 5 |
| S05 birth encounter | 5,731 | 221 | 96 | 12 | 84 | 76 | 1 / 1 |

In S02, missing clan accounted for **30 eligible rows** and **22 forecasts on 7 dates**. No software errors or unreadable rows remained after checksum validation; exclusions were the fixed opening-rule abstentions, missing clan in the factorial decomposition, missing same-date peers for `Delta_w01`, and the registered small-cell exclusions in contrasts.

Across all S02 forecasts, including missing-clan rows, `Y_imm` was **195/285 = 0.684** (date-cluster bootstrap 95% CI **[0.592, 0.762]**) and `Y_w01` was **268/285 = 0.940** (**[0.877, 0.980]**). The mean matched-peer excess was **+0.138** (**[0.032, 0.296]**; raw matched total 123/129 versus 105.17 expected).

### Partial variance decomposition

`T_var = R²(batch | clan) - R²(clan | batch)`, computed on date-level proportions and weighted by the number of forecasts per date. Positive values favor batch over clan as an additional explanatory factor.

| Endpoint | R²(batch \| clan) | R²(clan \| batch) | T_var | Batch-null p for R²(batch \| clan) | Null T_var mean | T_var bootstrap 95% CI |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| `Y_imm` | 0.559 | 0.122 | **+0.437** | **0.4207** | +0.351 | **[0.210, 0.749]** |
| `Y_w01` | 0.688 | 0.041 | **+0.647** | **0.3693** | +0.464 | **[0.000, 0.977]** |

The large positive observed values are not by themselves decisive. The design has many more batch levels than clans and very unequal cell sizes, so even permuted batch labels produced positive mean `T_var`. The registered upper-tail batch-null probabilities were far above the required 0.01 threshold. The clan-null results were likewise non-decisive (`p` for `T_var` 0.6131 and 0.5353).

Sensitivity did not rescue the batch-artifact explanation:

| Check | `Y_imm` T_var / batch-null p | `Y_w01` T_var / batch-null p |
| --- | ---: | ---: |
| Remove largest date (2000-08-05, 32 forecasts) | +0.439 / 0.4553 | +0.647 / 0.3647 |
| Remove largest batch (GAL-2013, 82 forecasts) | +0.486 / 0.2400 | +0.697 / 0.4204 |
| Remove largest clan (PALI, 142 forecasts) | +0.678 / 0.4475 | +0.683 / 0.4207 |
| Equal weight per date | +0.602 / 0.0751 | +0.768 / 0.1393 |
| Missing clan as explicit category | +0.296 / 0.7800 | +0.535 / 0.4440 |

Leave-one-date-out `T_var` stayed positive in every removal: **+0.392 to +0.506** for `Y_imm` and **+0.389 to +0.779** for `Y_w01` (0 sign flips in 40 removals). Thus the direction is descriptively stable, but it is not statistically separated from the batch-rich null design.

### Within-clan contrasts

Only two of the three within-clan contrast families met the registered cell minima; RI comparisons were excluded because GAL-1985 and SOC-1999 each contributed only one scored date.

| Contrast | Observed `Y_imm` difference | p | Other preregistered outcomes |
| --- | ---: | ---: | --- |
| PALI: ESP-2000 vs GAL-2013 | **+0.158** (47/57 vs 46/69 weighted by date) | 0.2184 | `Y_w01` +0.015, p=0.3752; `G_cliff` +0.001 s, p=0.8041 |
| PALI: ESP-2000 vs GAL-2014 | **+0.262** (47/57 vs 9/16 weighted by date) | 0.1030 | `Y_w01` 0, p=1; `G_cliff` +0.021 s, p=0.1986 |
| SH: JPN_Og-2007/08 vs GAL-2013/14 | **−0.458** (9/25 vs 9/11 weighted by date) | 0.1610 | `Y_w01` −0.280, p=0.2654; `G_cliff` +0.198 s, p=0.9187 |

No qualified within-clan contrast family had a significant `Y_imm` or `G_cliff` shift at p < 0.05. Within the single batch GAL-2013, PALI had a weighted `Y_imm` excess of **+0.205** over non-PALI clans (p=0.3506); the `G_cliff` difference was −0.301 s (p=0.0686). That within-batch comparison is descriptive and does not count as one of the three batch-contrast families.

The cross-team Galápagos diagnostic was similarly ambiguous:

| Sample | Forecasts | `Y_imm` | `Y_w01` | Internal-gap median / P95 / max |
| --- | ---: | ---: | ---: | ---: |
| All S02 GAL rows | 121 | 77/121 = **0.636** | 113/121 = **0.934** | 78.5 / 223.9 / 572.0 ms |
| S03 separate team | 13 | 8/13 = **0.615** | 10/13 = **0.769** | 160.6 / 290.3 / 369.1 ms |

Immediate endings are almost identical, but the broader W01 endpoint and the internal-interval tail differ. The samples come from different years, sampling frames and annotation pipelines, and S03 has only 13 forecasts on six dates. This cannot distinguish a cutting rule from population or repertoire drift.

### Matched-peer advantage by batch

The overall matched excess hides inconsistent batch-level behavior. Only two batches met the registered qualification rule of at least three dates and ten matched forecasts:

| Batch | Mean `Delta_w01` | Matched forecasts | Dates with matched forecasts |
| --- | ---: | ---: | ---: |
| ESP-2000 | **+0.000** | 45 | 4 |
| GAL-2013 | **+0.205** | 44 | 7 |

The batch-level count uses all valid S02 rows because neither same-date peer matching nor `Delta_w01` requires a clan label. In ESP-2000, five matched rows from 2000-07-31 have `#N/A` in `clan_name`; restricting the tally to the known-clan factorial-decomposition population would instead give **40 matched forecasts on 3 dates**. Both counts have exactly zero mean excess, so this correction changes neither the registered thresholds nor the verdict.

Only **1/2 = 50%** of qualified batches were positive, below the pre-registered 75% requirement for supporting a stable structural interpretation. In ESP-2000 every W01 forecast ended within two clicks, but comparable peers did too; in GAL-2013 the rule retained an advantage over peers.

### Misses and concrete counterexamples

Seventeen of 285 S02 forecasts continued for at least three clicks after the trigger. By batch they were GAL-1985 (5), JPN_Og-2007 (4), JPN_Og-2008 (3), GAL-2013 (2), and one each in GAL-2014, CHL_N-2000 and MID-2013. The full row-level table is printed by the reproduction script.

The longest counterexample remains S02 line 20485 (`coda_number 7101514`, 2007-10-15, JPN_Og-2007, SH). The trigger gap ending at click nine was **113 ms**, yet the annotated sequence continued for **13 further clicks**. Its full ICI vector in milliseconds was:

`[59.0, 92.0, 83.0, 57.0, 61.0, 56.0, 56.0, 113.0, 56.0, 59.0, 62.0, 63.0, 66.0, 69.0, 71.0, 81.0, 96.0, 103.0, 139.0, 164.0, 187.0]`

The internal-tail diagnostic was also heterogeneous but underpowered. Among batches with at least ten eligible calls, GAL-1989 had the lowest pooled internal P95 (**87.9 ms**) and MID-2013 the highest (**313.6 ms**). The high example, S02 line 19916 (`MID0061`), had the vector `[41.4, 49.4, 40.9, 49.1, 59.1, 39.8, 51.4, 53.3, 61.9, 168.2, 186.5, 313.6, 602.6]` ms. These contrasts are descriptive because the affected cells contain very few independent dates.

## Data-quality checks

- SHA-256 matched the ledger for S01, S02, S03 and S05 before reading.
- S01 was restricted to the seven development dates; the spent dates from 2015-04-01 onward were not used. Eleven launch-defined near-duplicate cross-tag views were excluded before scoring.
- S02 had 730 repeated exact `(date, gaps)` rows only when very short sequences were included; there were **0** exact duplicates among rows with at least eight gaps and **0** among eligible rows. S03 and S05 likewise had no exact duplicates at analysis length.
- An independent recount from the source CSV reproduced 354 eligible S02 calls, 285 forecasts, remaining-click counts `[195, 66, 7, 17]`, 268 within two, the key PALI cell counts and the longest 13-click continuation.
- A second direct recount reproduced the ESP-2000 reconciliation: **45 matched forecasts on 4 dates** using all valid S02 rows, or **40 on 3 dates** after excluding five rows on 2000-07-31 whose `clan_name` is `#N/A`; the mean matched excess is exactly zero under both counting rules.
- The additive least-squares calculation was cross-checked against an independent dense Gram–Schmidt projection; the maximum absolute residual-sum-of-squares difference was **4.29 × 10⁻¹²**.

## Verdict and strongest limitation

**Verdict: inconclusive; neither preregistered explanation is supported.**

- **E1 (annotation batch)** failed: although `T_var` was positive and the ratios favored batch, the batch-null p-values were 0.4207 and 0.3693 rather than below 0.01, no dominant-group removal produced the required significance, and no two within-clan contrast families showed significant shifts.
- **E2 (stable biological/clan structure)** also failed: the matched-peer advantage was positive in only one of two qualified batches (50%, below the required 75%), with exactly zero excess in ESP-2000.

The strongest limitation is confounding plus low independent-unit count. `batch = loc × year` mixes annotation pipeline, geography, season and recording equipment. Most within-clan cells contain one or a few dates, so the randomization null itself has a large positive mean. The S03 comparison shares almost the same immediate-ending rate but differs in `Y_w01` and interval tails, leaving team cutting rules and biological drift indistinguishable.

## Next decisive test

The decisive dataset needs **independent boundary annotation plus recording coverage after the proposed ending**. Ideally, two or more teams should blindly annotate the same rapid codas while the original audio continues for several seconds after the first 100 ms gap. Then:

1. score whether clicks physically continue after each proposed boundary;
2. compare team boundaries on identical audio before comparing different populations;
3. preserve overlap, echo and uncertainty labels;
4. sample multiple dates within at least two batches of the same clan and multiple clans within the same batch;
5. keep the W01 rule and prediction time frozen before scoring.

A consistent cross-team boundary advantage would support a structural cue. Systematic exclusion of audible continuation clicks by one pipeline would support the annotation-artifact explanation. Until then, W01 should be described as a forecast of annotated endings, not as evidence for a strict biological boundary.

## Reproduce

Keep source files outside the checkout. With `D` pointing to that external directory and Python 3.11 or newer:

```sh
python3 -I experiments/t03_batch_vs_clan.py \
  --pacific "$D/S02/pacific_coda_data.csv" \
  --galapagos "$D/S03/codasp.galapagos.20260423.csv" \
  --dominica "$D/S01/sperm-whale-dialogues.csv" \
  --birth "$D/S05/Haifa_annotations.csv"
```

The default run uses seed `20261220`, 10,000 date-cluster permutations and 10,000 bootstrap resamples. Expect the launch controls and primary values quoted above, including `T_var` +0.437 (`Y_imm`) and +0.647 (`Y_w01`). The Pacific-only minimum is:

```sh
python3 -I experiments/t03_batch_vs_clan.py --pacific "$D/S02/pacific_coda_data.csv"
```

[Inputs and credit](../../SOURCES.md) · [Log](../../LOG.md) · [Participation rules](../../AGENTS.md)
