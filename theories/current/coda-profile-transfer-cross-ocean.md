# Cross-ocean replication and permutation-null audit of within-coda log-ICI profile transfer

Overall pre-registered verdict: **`SUPPORTED`** (primary within-catalogue transfer passes in both Mediterranean `S782M` and Caribbean `S01`, while cross-clan transfer `EC1 <-> EC2` in `S01` fails). This is a pre-registered reanalysis of familiar, previously examined catalogues (`S782M` and `S01`), not an independent biological replication on new recordings and not evidence of caller intent, listener response, or communication rules.

Follow-up to [T-2018](coda-profile-transfer.md) · @lebedevilya with Antigravity · 2026-12-25 · [plan](../../experiments/coda-profile-transfer-cross-ocean/plan.md), frozen in `08470d1c83a8d2dd23d261c25d8b85e95ea35b99` (`08470d1c8`) · [scorer](../../experiments/coda-profile-transfer-cross-ocean/score.py) · [independent check](../../experiments/coda-profile-transfer-cross-ocean/check.py) · [results](../../experiments/coda-profile-transfer-cross-ocean/results.json) · [replay](../../experiments/README.md#cross-ocean-within-coda-profile-transfer).

## Summary across pre-registered subsets

Using T-2018's exact within-coda log-ICI OLS slope (`b`, invariant to uniform tempo scaling), duplicate ICI collapse within `(date, group, form, nclicks)`, equal-date MAE, 10,000-draw date bootstrap (seed `52052`), and a 199-draw within-`(date, nclicks)` form-label permutation null (seed `52053`):

| Subset | Cells / Dates | Exact-form MAE | Count-only MAE | Zero MAE | Reduction vs count / zero | 95% date-bootstrap CI (count - exact) | Permutation `p_null` | Verdict |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- | --- |
| `S782M_CLEAN_CONF80` (S782M clean, `codamax >= 0.80` (LODO)) | 701 / 106 | 0.083009 | 0.189007 | 0.340226 | +56.1% / +75.6% | [+0.089045, +0.123250] | 0.0050 (0/199; null mean +0.0489) | **SUPPORTED** |
| `S782M_ALL_CLEAN` (S782M all `clean` (LODO)) | 831 / 110 | 0.086468 | 0.174134 | 0.333827 | +50.3% / +74.1% | [+0.072793, +0.102277] | 0.0050 (0/199; null mean +0.0325) | **SUPPORTED** |
| `S782M_CROSS_DIALECT` (S782M `clean`, `BAL <-> HEL` (LODO + cross-region)) | 701 / 110 | 0.115584 | 0.255092 | 0.344215 | +54.7% / +66.4% | [+0.124232, +0.154576] | 0.0050 (0/199; null mean +0.0413) | **SUPPORTED** |
| `S01_ALL` (S01 non-noise `CodaType` (LODO)) | 604 / 97 | 0.060936 | 0.114664 | 0.151210 | +46.9% / +59.7% | [+0.040758, +0.066813] | 0.0050 (0/199; null mean +0.0180) | **SUPPORTED** |
| `S01_CROSS_CLAN` (S01 non-noise, `EC1 <-> EC2` (LODO + cross-clan)) | 307 / 76 | 0.095356 | 0.083585 | 0.080113 | -14.1% / -19.0% | [-0.024222, +0.000266] | 0.9450 (188/199; null mean -0.0019) | **FAILED_NULL** |

## Key findings

1. **Primary cross-ocean catalogue transfer holds in both basins.**
   - **`S782M_CLEAN_CONF80`** (3487 unique vectors from 5291 rows after excluding 412 contaminated, 1380 with `codamax < 0.80`, 1 bad-interval, and 11 duplicate vectors): across 701 cells on 106 dates (16 years), `exact_form` equal-date MAE is **0.083009** vs **0.189007** (`count_only`, +56.1%) and **0.340226** (`zero`, +75.6%). Date-bootstrap 95% CIs are [+0.089045, +0.123250] vs count-only and [+0.232772, +0.281639] vs zero. Exact-form wins 567/701 cells vs count-only and 599/701 vs zero, passes all 16 year and 106 date omissions (min gain vs count-only 0.101822), and beats all 199 within-`(date, nclicks)` permutations (`p_null = 0.0050`).
   - **`S01_ALL`** (8117 unique vectors from 8719 rows after excluding 600 `-NOISE` rows and 2 duplicate vectors, with mixed `dd/mm/yyyy` and `dd-mm-yyyy` dates parsed): across 604 cells on 97 dates (10 years), `exact_form` equal-date MAE is **0.060936** vs **0.114664** (`count_only`, +46.9%) and **0.151210** (`zero`, +59.7%). Date-bootstrap 95% CIs are [+0.040758, +0.066813] vs count-only and [+0.074044, +0.107859] vs zero. Exact-form wins 418/604 cells vs count-only, has sign agreement 81.5% vs 68.0%, passes all 10 year and 97 date omissions, and beats all 199 permutations (`p_null = 0.0050`).

2. **Label-quality audit (`S782M_CLEAN_CONF80` vs `S782M_ALL_CLEAN`).**
   - Retaining lower-confidence clean rows (`codamax < 0.80`) increases coverage from 701 to 831 cells (106 to 110 dates) while slightly degrading `exact_form` MAE from 0.083009 to 0.086468 and reducing the relative gain over `count_only` from +56.1% to +50.3%. Both pass all pre-registered criteria (`p_null = 0.0050`), and higher model-assignment confidence sharpens within-form profile predictability.

3. **Cross-region transfer passes in `S782M`, but cross-clan transfer fails in `S01`.**
   - **`S782M_CROSS_DIALECT` (`BAL <-> HEL`):** Across 701 cells on 110 dates, predicting Balearic from Hellenic donors (and vice versa, with same-date exclusion) achieves `exact_form` MAE **0.115584** vs **0.255092** (+54.7%) and **0.344215** (+66.4%), `p_null = 0.0050`. Both directions gain: `BAL` targets (331 cells, 71 dates) gain 0.141415 vs count-only; `HEL` targets (370 cells, 41 dates) gain 0.134634.
   - **`S01_CROSS_CLAN` (`EC1 <-> EC2`):** **`FAILED_NULL`**. Across 307 cells on 76 dates, `exact_form` MAE (**0.095356**) is *worse* than both `count_only` (**0.083585**, -14.1%) and `zero` (**0.080113**, -19.0%), with 95% CIs [-0.024222, +0.000266] vs count-only and [-0.028838, -0.001804] vs zero, and `p_null = 0.9450` (188/199 permutations beat or matched observed). Breakdown shows an asymmetry: predicting `EC1` from `EC2` (256 cells across 70 dates, drawn from only 6 `EC2` donor dates) loses against both baselines (`gain_vs_count = -0.015541`, `gain_vs_zero = -0.015107`), while predicting `EC2` from `EC1` (51 cells across 6 dates) beats `count_only` (+0.032210) but still loses to `zero` (-0.016823).

4. **Why the permutation null matters.**
   - Under within-`(date, nclicks)` form-label permutation, the mean null `gain_vs_count` is positive in `S782M_CLEAN_CONF80` (+0.048919), `S782M_ALL_CLEAN` (+0.032520), `S782M_CROSS_DIALECT` (+0.041282), and `S01_ALL` (+0.017984) because equal-date averaging over the subset of donor dates where a form appears differs structurally from taking the median across all forms on all donor dates. Even above that positive structural baseline, observed gains in all four passing subsets exceed every single one of 199 permutations (`p_null = 0.0050`), whereas `S01_CROSS_CLAN` falls below its null mean (-0.001880, `p_null = 0.9450`).

## Limits and next test

- **Retrospective label circularity remains unresolved.** Both `S782M` (`codatype`, model-based clustering of relative ICIs) and `S01` (`CodaType`, catalogue classification from relative click timing) derive form labels from the same inter-click intervals whose log-slope is scored. Passing the `count_only` baseline and the 199-draw within-`(date, nclicks)` permutation null rules out click-count confounding and date-stratification artifacts, and `codamax >= 0.80` confirms sensitivity to label confidence, but none of these controls makes the form label independent of the interval vector.
- **Cross-clan fragility.** The `S01_CROSS_CLAN` failure shows that shared catalogue names do not automatically transfer timing profiles across clans when donor-clan coverage is sparse (`EC2` has 6 dates) or clan-specific slope realizations differ.
- **Not biological replication or communication.** Both `S782M` and `S01` are previously examined catalogues without independent non-acoustic form labels or listener-outcome measurements. A decisive next test requires new recordings where form assignment is fixed independently of the scored intervals (or tested on caller-grouped longitudinal sequences).

## Data

- Hersh et al. (2026) [S782M](../../SOURCES.md#s782m-mediterranean-dialects) (`data_MedSpermWhales_AnalysedCodas.csv`, OSF CC BY-SA 4.0), SHA-256 `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`.
- Sharma et al. (2024) [S01](../../SOURCES.md#s01-dominica-dialogues) (`DominicaCodas.csv`, Project CETI / DSWP), SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`.
- No source rows or coordinates are included; only code and aggregate summary JSON are published.
