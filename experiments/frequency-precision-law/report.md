# Usage Frequency vs. Within-Type Timing Precision Across Three Oceans (`S02`, `S782M`, `S01`): `NULL_OR_MIXED`

- **Status:** Pre-registered reanalysis of familiar coda catalogues ([S02](../../SOURCES.md#s02-pacific-codas), [S782M](../../SOURCES.md#s782m-mediterranean-dialects), [S01](../../SOURCES.md#s01-dominica-dialogues)) — **does not advance the translation progress bar**.
- **Pre-registered plan:** [plan.md](plan.md) (frozen at commit `ab3f1f050` before any scoring code was written or executed).
- **Summary note:** [theories/failed/frequency-precision-law.md](../../theories/failed/frequency-precision-law.md).
- **Owner:** `@lebedevilya` with Antigravity · 2026-12-26.
- **Verdict:** **`NULL_OR_MIXED`** (tempo spread `tempo_mad`: `NULL_OR_MIXED`; rhythm-shape spread `rhythm_l2`: `NULL_OR_MIXED`).

## Scientific Question

Does coda-type usage frequency (`ln_count` primary; `date_prevalence` secondary) negatively correlate (**motor-practice law**: frequent types produced with tighter precision) or positively correlate (**phonetic-reduction law**: frequent types produced with broader spread) with **equal-sample rarefied** (`k = 10`, `R = 200`, seed `20261226`) within-type timing variability — (a) **tempo spread** (`MAD(ln Duration)`) and (b) **rhythm-shape spread** (mean pairwise L2 distance of relative ICI vectors) — after controlling for `nclicks` and mean `ln Duration`, across **11 cohorts in 3 oceans** (7 Pacific clans in `S02`, 2 Mediterranean regions in `S782M`, 2 Caribbean clans in `S01`)?

## Summary Result (`NULL_OR_MIXED`)

Across `34,131` kept calls (`38,247` raw rows) and `262` eligible `(coda_type, nclicks)` units (`n >= 15`, out of `586` total) spanning all **11/11** cohorts, neither a universal motor-practice law nor a universal phonetic-reduction law passed the pre-registered criteria:

1. **Total call count (`ln_count`, primary predictor)** showed a negative pooled partial correlation in both tempo (`mean r_partial = -0.2144`, median `-0.1512`, `9/11` cohorts negative, cross-cohort permutation `p_meta = 0.0080`) and rhythm shape (`mean r_partial = -0.3458`, median `-0.5325`, `8/11` cohorts negative, `p_meta = 0.0010`), with negative means in all 3 oceans and under date-balanced rarefaction (`k = 5` dates, 1 call/date: tempo `-0.3239`, `p_meta = 0.0010`; rhythm `-0.3705`, `p_meta = 0.0010`; both `9/11` negative). However, **exact two-sided sign consistency failed `< 0.05`** for both outcomes (`p_sign = 0.0654` for `9/11` tempo; `p_sign = 0.2266` for `8/11` rhythm; with 11 cohorts, 10/11 is required for exact two-sided `p < 0.05`). Well-sampled cohorts were positive or near zero: tempo positive in `S01:EC1`, `S782M:BAL`; rhythm positive in `S02:FP`, `S02:RI`, `S782M:BAL`.
2. **Date prevalence (`date_prevalence`, pre-registered secondary predictor) failed completely and reversed sign for tempo:** tempo spread shifted to positive (`mean r_partial = +0.0622`, `7/11` positive, `p_sign = 0.5488`, `p_meta = 0.4070`, positive in all 3 oceans: Pacific `+0.0166`, Mediterranean `+0.1280`, Caribbean `+0.1562`), and rhythm-shape spread collapsed to null (`mean r_partial = -0.1165`, `6/11` negative, `p_sign = 1.0000`, `p_meta = 0.1240`).

### Cross-Cohort Synthesis

| Predictor -> Outcome | Cohorts | Mean `r_partial` | Median `r_partial` | Pos / Neg | Sig `p<0.05` (+ / -) | Sign `p` (2-sided) | Meta perm `p` | Pacific | Med. | Carib. |
| --- | ---: | ---: | ---: | :---: | :---: | ---: | ---: | ---: | ---: | ---: |
| **`ln_count` -> `tempo_mad`** (primary) | 11 | `-0.2144` | `-0.1512` | 2 / 9 | 0 / 2 | `0.0654` | `0.0080` | `-0.2761` | `-0.1422` | `-0.0707` |
| **`ln_count` -> `rhythm_l2`** (primary) | 11 | `-0.3458` | `-0.5325` | 3 / 8 | 0 / 5 | `0.2266` | `0.0010` | `-0.3624` | `-0.2134` | `-0.4202` |
| `date_prevalence` -> `tempo_mad` (secondary) | 11 | `+0.0622` | `+0.0136` | 7 / 4 | 1 / 1 | `0.5488` | `0.4070` | `+0.0166` | `+0.1280` | `+0.1562` |
| `date_prevalence` -> `rhythm_l2` (secondary) | 11 | `-0.1165` | `-0.1232` | 5 / 6 | 1 / 3 | `1.0000` | `0.1240` | `-0.1348` | `+0.0035` | `-0.1726` |
| Date-balanced `ln_count` -> `tempo_mad` (`k=5` dates) | 11 | `-0.3239` | `-0.2240` | 2 / 9 | 0 / 3 | `0.0654` | `0.0010` | `-0.3685` | `-0.1453` | `-0.3465` |
| Date-balanced `ln_count` -> `rhythm_l2` (`k=5` dates) | 11 | `-0.3705` | `-0.4482` | 2 / 9 | 0 / 4 | `0.0654` | `0.0010` | `-0.3687` | `-0.1685` | `-0.5785` |

### Per-Cohort Breakdown & Heterogeneity (11 Cohorts Across 3 Oceans)

| Cohort | Ocean | Calls | Dates | Eligible types | `ln_count` tempo `r` (`p`) | `ln_count` rhythm `r` (`p`) | `date_prev` tempo `r` (`p`) | `date_prev` rhythm `r` (`p`) | Date-bal. tempo / rhythm `r` |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `S01:EC1` | Caribbean | 6,828 | 91 | 22 / 24 | `+0.2950` (`0.2050`) | `-0.1062` (`0.6830`) | `+0.3863` (`0.0990`) | `+0.1496` (`0.5340`) | `+0.1016` / `-0.1925` (21 types) |
| `S01:EC2` | Caribbean | 842 | 6 | 8 / 15 | `-0.4364` (`0.3620`) | `-0.7341` (`0.1010`) | `-0.0739` (`0.9200`) | `-0.4948` (`0.2720`) | `-0.7947` / `-0.9646` (7 types) |
| `S02:FP` | Pacific | 2,465 | 27 | 31 / 72 | `-0.0778` (`0.6970`) | `+0.0022` (`0.9920`) | `+0.3395` (`0.0800`) | `+0.4789` (`0.0130`) | `-0.2240` / `-0.1274` (27 types) |
| `S02:PALI` | Pacific | 2,038 | 15 | 27 / 64 | `-0.5669` (`0.0060`) | `-0.5936` (`0.0030`) | `-0.2464` (`0.2370`) | `-0.4449` (`0.0300`) | `-0.5838` / `-0.5500` (26 types) |
| `S02:PO` | Pacific | 1,979 | 15 | 18 / 54 | `-0.7287` (`0.0030`) | `-0.5925` (`0.0100`) | `-0.6248` (`0.0150`) | `-0.5477` (`0.0100`) | `-0.8330` / `-0.6142` (18 types) |
| `S02:REG` | Pacific | 8,017 | 50 | 36 / 74 | `-0.3262` (`0.0700`) | `-0.6634` (`0.0010`) | `-0.0231` (`0.9040`) | `-0.5777` (`0.0010`) | `-0.3828` / `-0.6200` (33 types) |
| `S02:RI` | Pacific | 1,732 | 19 | 28 / 79 | `-0.0788` (`0.6850`) | `+0.0721` (`0.7190`) | `+0.2483` (`0.2390`) | `+0.2535` (`0.1970`) | `-0.2037` / `+0.0016` (22 types) |
| `S02:SH` | Pacific | 4,350 | 53 | 45 / 85 | `-0.0028` (`0.9860`) | `-0.1755` (`0.2540`) | `+0.4093` (`0.0110`) | `+0.2671` (`0.0860`) | `-0.1925` / `-0.1017` (42 types) |
| `S02:SI` | Pacific | 1,105 | 16 | 14 / 60 | `-0.1512` (`0.6370`) | `-0.5863` (`0.0430`) | `+0.0136` (`0.9610`) | `-0.3726` (`0.2180`) | `-0.1598` / `-0.5694` (14 types) |
| `S782M:BAL` | Mediterranean | 2,542 | 71 | 13 / 22 | `+0.1115` (`0.7660`) | `+0.1056` (`0.7600`) | `+0.2459` (`0.4730`) | `+0.1302` (`0.7140`) | `+0.1333` / `+0.1112` (13 types) |
| `S782M:HEL` | Mediterranean | 2,233 | 41 | 20 / 37 | `-0.3959` (`0.1180`) | `-0.5325` (`0.0220`) | `+0.0101` (`0.9630`) | `-0.1232` (`0.6250`) | `-0.4240` / `-0.4482` (19 types) |

## Input Hygiene & Exclusions

The pre-registered `<= 2 ms` within-`(date, cohort, nclicks)` deduplication step automatically removes exact and near-duplicate rows across all three catalogues (including the `103` dropped near/exact-duplicate rows in `S782M`, which subsumes the 19 known exact-duplicate Balearic rows).

| Source | File | SHA-256 (prefix) | Raw rows | Dropped (cohort/contam) | Dropped (type/noise) | Dropped (date/ICI) | Dropped (`<=2ms` dup) | Kept calls |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `S02` | `pacific_coda_data.csv` | `96bbf264286e...` | 24,237 | 682 | 726 | 83 | 1,060 | 21,686 |
| `S782M` | `data_MedSpermWhales_AnalysedCodas.csv` | `67148f6eed6d...` | 5,291 | 412 | 0 | 1 | 103 | 4,775 |
| `S01` | `DominicaCodas.csv` | `53dd44fbfb00...` | 8,719 | 0 | 600 | 13 | 436 | 7,670 |

## Honest Limitations, Competing Explanations & Caveats

1. **Divergence between total count (`ln_count`) and cross-day prevalence (`date_prevalence`):** Types observed across many dates accumulate cross-day, cross-unit, and contextual tempo variation (pushing `date_prevalence` vs. `tempo_mad` slightly positive in all 3 oceans, `mean r_partial = +0.0622`), whereas types with high total call count (`ln_count`) show tighter rarefied rhythm and tempo scatter even under date-balanced rarefaction (`k = 5` dates: `-0.3239` tempo, `-0.3705` rhythm).
2. **Coda-type clustering circularity caveat (strongest competing explanation):** Coda-type labels in `S02`, `S782M`, and `S01` are outputs of ICI clustering/classification pipelines. High-count canonical archetypes sit at dense cluster cores, while rare types (`n = 15–30`) can act as residual or stray bins that inflate rare-type spread without reflecting biological motor practice. Because `ln_count` is directly tied to cluster size, catalogue-defined types cannot separate motor practice from clustering geometry.
3. **Substantial per-ocean and per-clan heterogeneity:** Even within `ln_count`, individual cohorts diverge sharply — `S01:EC1` (`+0.2950` tempo) and `S782M:BAL` (`+0.1115` tempo, `+0.1056` rhythm) trend positive, while `S02:PALI`, `S02:PO`, `S02:REG`, `S02:SI`, and `S782M:HEL` drive the negative pooled average. A single universal cross-ocean law does not describe all cohorts.
4. **Reanalysis of familiar catalogues:** This study reanalyzes existing catalogues (`S02`, `S782M`, `S01`) and therefore does not provide independent biological replication or advance the translation progress bar.
5. **Next step:** Test cluster-free local acoustic-neighbourhood density (e.g., k-NN dispersion in relative-ICI space without discrete coda-type labels) and individual-caller longitudinal recordings to separate clustering-boundary artifacts from genuine within-caller motor precision.

## Reproduce & Verify

Python 3.11+, standard library only. Place the three pinned CSV files outside git under `$INPUTS_DIR` (or `~/whales2human-inputs`).

```sh
python3 -I experiments/frequency-precision-law/score.py \
  --s02 "$INPUTS_DIR/S02/pacific_coda_data.csv" \
  --s782m "$INPUTS_DIR/S782M/data_MedSpermWhales_AnalysedCodas.csv" \
  --s01 "$INPUTS_DIR/S01/DominicaCodas.csv" \
  --out experiments/frequency-precision-law/results.json

python3 -I experiments/frequency-precision-law/check.py \
  --s02 "$INPUTS_DIR/S02/pacific_coda_data.csv" \
  --s782m "$INPUTS_DIR/S782M/data_MedSpermWhales_AnalysedCodas.csv" \
  --s01 "$INPUTS_DIR/S01/DominicaCodas.csv" \
  --results experiments/frequency-precision-law/results.json
```

Expected verifier output: `CHECK PASS` (independent Gram-Schmidt verifier with zero imports from `score.py`). Regenerate this report and the concise theory note from [results.json](results.json) with `python3 -I experiments/frequency-precision-law/render_report.py`.
