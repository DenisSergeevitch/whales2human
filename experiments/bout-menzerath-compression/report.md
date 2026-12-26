# Bout-Level Menzerath-Altmann Compression: Full Report

**Pre-registered plan:** [`plan.md`](plan.md) (frozen at commit `c25ccc132`)  
**Verdict:** `HETEROGENEOUS_OR_NULL` -> [`theories/failed/bout-menzerath-compression.md`](../../theories/failed/bout-menzerath-compression.md)  
**Framing:** Exploratory reanalysis of familiar public catalogues (`S19A`, `S01`, `S782M`, `S03`). Not an independent biological replication; no discovery-table or progress-bar changes.

## 1. Input Integrity and Schema Eligibility

| Source | Pinned SHA-256 | Raw Rows | Eligible Rows | Notes |
| :--- | :--- | ---: | ---: | :--- |
| `S19A` | `17b37605e56a21fb...` | 3,933 | 1,410 focal (1,301 dedup; 3,871 all) | Primary timestamped cohort (`TsTo`, `guy_coda_type`, 14 canonical ISO dates; 62 ICI-floor drops; 109 cross-tag dup rows flagged for dedup sensitivity) |
| `S01` | `1856c8bf915cc5ae...` | 3,840 | 1,387 focal (`Whale == 1`) | Overlapping Dominica check (~96% overlap with `S19A`, 13 dates, `nClicks` strata only; not an independent ocean) |
| `S782M` | `67148f6eed6d8373...` | 5,291 | 4,861 clean dedup (4,878 clean) | Non-timestamped coarse proxy (`file` coda count `L_file`); 412 contaminated rows dropped; 19 exact-duplicate Balearic rows in raw (17 inside clean) removed |
| `S03` | `7836c5e6c051927f...` | 687 | 676 valid (23 dates) | **Structurally ineligible** (`INELIGIBLE_NO_TIMESTAMPS_OR_RECORDING_ID`): no timestamps and no recording/file/bout ID |

## 2. Primary and Sensitivity Results (`ln Duration` on `ln L_bout`)

All models demean `ln(Duration)` (or `ln(mean_ICI)`) and `ln(L)` within `(Date, Type)` strata with `L >= 2` (except the `L >= 1` sensitivity). Inference uses date-cluster bootstrap (`B = 4,000`, seed `20261226`, refitting OLS on every draw) and within-date bout-label permutation (`P = 4,000`, seed `20261227`, preserving bout clusters).

### 2.1 Primary Timestamped Cohort (`S19A`, Dominica DTAG)

| Specification | Codas | Bouts | Dates | `beta_pooled` | Boot 95% CI (pooled) | Perm `p` (pooled) | `beta_eq_date` | Perm `p` (eq-date) | Dates `< 0` | LODO range (pooled) |
| :--- | ---: | ---: | ---: | ---: | :---: | ---: | ---: | ---: | :---: | :---: |
| **Primary (`Focal == 1`, `T = 10 s`, `guy_coda_type`, `ln Dur`)** | 1,290 | 201 | 14 | `-0.046220` | `[-0.056218, -0.037147]` | `0.0262` | `-0.028826` | `0.3569` | `13/14` | `[-0.048235, -0.043953]` |
| Primary outcome `ln mean_ICI` (`T = 10 s`) | 1,290 | 201 | 14 | `-0.045450` | `[-0.056127, -0.035543]` | `0.0315` | `-0.027932` | `0.3732` | `13/14` | `[-0.047411, -0.043064]` |
| Threshold `T_bout = 5 s` | 1,181 | 240 | 14 | `-0.063365` | `[-0.090210, -0.035330]` | `0.0055` | `-0.043964` | `0.1730` | `12/14` | `[-0.069202, -0.055180]` |
| Threshold `T_bout = 20 s` | 1,294 | 148 | 13 | `-0.021378` | `[-0.062455, +0.015007]` | `0.3017` | `-0.011373` | `0.7756` | `10/13` | `[-0.035235, -0.009831]` |
| Onset-to-onset gap `T = 10 s` | 1,294 | 212 | 14 | `-0.056298` | `[-0.072102, -0.041748]` | `0.0095` | `-0.035046` | `0.2677` | `13/14` | `[-0.062927, -0.048541]` |
| Include singletons (`L >= 1`, `T = 10 s`) | 1,313 | 223 | 14 | `-0.036286` | `[-0.050188, -0.024399]` | `0.0325` | `-0.019814` | `0.5226` | `13/14` | `[-0.044241, -0.032565]` |
| Native `Bout` column (`(Tag, Bout)`) | 1,300 | 162 | 13 | `-0.006980` | `[-0.049400, +0.070606]` | `0.7588` | `+0.005957` | `0.8703` | `10/13` | `[-0.030221, +0.006372]` |
| Cross-tag dedup (`S19A_DEDUP`, `T = 10 s`) | 1,215 | 187 | 14 | `-0.044973` | `[-0.053914, -0.033856]` | `0.0417` | `-0.023785` | `0.4826` | `13/14` | `[-0.046703, -0.042468]` |
| Stratum `decision_tree_coda_type` | 1,285 | 201 | 14 | `-0.050283` | `[-0.060524, -0.039547]` | `0.0035` | `-0.024849` | `0.4089` | `13/14` | `[-0.053297, -0.048136]` |
| Stratum `nClicks` only | 1,332 | 205 | 14 | `+0.026582` | `[-0.137103, +0.113348]` | `0.6258` | `+0.005899` | `0.9523` | `6/14` | `[-0.006061, +0.071388]` |
| All whales (`Focal` 0+1+empty, `T = 10 s`) | 3,712 | 259 | 14 | `-0.020546` | `[-0.053599, +0.017899]` | `0.0872` | `-0.024910` | `0.2034` | `9/14` | `[-0.028035, -0.015003]` |

**Within-bout position control (`S19A` primary):** Adding within-`(Date, Type)` demeaned normalized bout position `pos_norm = idx/(L-1) - 0.5` yields `beta_len_given_pos = -0.046304` (vs unadjusted `-0.046220`) and `beta_pos_given_len = -0.016675`. The Dominica short-threshold slope is therefore not an artifact of within-bout sequential tempo drift.

### 2.2 Overlapping Dominica Check (`S01`, `Whale == 1`, `nClicks` Strata Only)

| Specification | Codas | Bouts | Dates | `beta_pooled` | Boot 95% CI (pooled) | Perm `p` (pooled) | `beta_eq_date` | Perm `p` (eq-date) | Dates `< 0` | LODO range (pooled) |
| :--- | ---: | ---: | ---: | ---: | :---: | ---: | ---: | ---: | :---: | :---: |
| `S01` within-`Tag` (`T = 10 s`, `nClicks`) | 1,322 | 194 | 13 | `+0.027947` | `[-0.129742, +0.119081]` | `0.6276` | `+0.019023` | `0.8345` | `6/13` | `[-0.005155, +0.071582]` |
| `S01` within-`Tag` (`T = 5 s`, `nClicks`) | 1,216 | 229 | 13 | `+0.010194` | `[-0.156857, +0.115997]` | `0.8600` | `+0.017622` | `0.8405` | `6/13` | `[-0.033217, +0.057225]` |
| `S01` within-`Tag` (`T = 20 s`, `nClicks`) | 1,329 | 143 | 12 | `+0.037142` | `[-0.088562, +0.152954]` | `0.4981` | `+0.042689` | `0.6813` | `3/12` | `[+0.012774, +0.074457]` |
| `S01` within-`REC` (`T = 10 s`, `nClicks`) | 1,322 | 194 | 13 | `+0.027947` | `[-0.129742, +0.119081]` | `0.6266` | `+0.019023` | `0.8408` | `6/13` | `[-0.005155, +0.071582]` |

Crucially, `S01` lacks a `CodaType` column, and when `S19A` is likewise stratified only by `nClicks`, both catalogues agree on a null/slightly positive slope (`S19A` `nClicks`: `+0.026582`, `p = 0.6258`; `S01` `nClicks`: `+0.027947`, `p = 0.6276`). Pooling distinct same-click-count types (such as `1+1+3` and `5R1`) masks the within-type slope.

### 2.3 Secondary Non-Timestamped Coarse Proxy (`S782M`, Mediterranean `file` Count)

| Specification | Codas | Files | Dates | `beta_pooled` | Boot 95% CI (pooled) | Perm `p` (pooled) | `beta_eq_date` | Perm `p` (eq-date) | Dates `< 0` | LODO range (pooled) |
| :--- | ---: | ---: | ---: | ---: | :---: | ---: | ---: | ---: | :---: | :---: |
| **`S782M` clean dedup (`codatype`, `ln Dur`)** | 3,346 | 268 | 64 | `-0.004919` | `[-0.020848, +0.006580]` | `0.5601` | `+0.005742` | `0.8150` | `32/64` | `[-0.008826, -0.002151]` |
| `S782M` clean dedup (`codatype`, `ln mean_ICI`) | 3,346 | 268 | 64 | `-0.004919` | `[-0.020848, +0.006580]` | `0.5601` | `+0.005742` | `0.8150` | `32/64` | `[-0.008826, -0.002151]` |
| `S782M` clean dedup (`nClicks`) | 3,932 | 289 | 70 | `-0.045388` | `[-0.105251, +0.003660]` | `0.1180` | `-0.044674` | `0.2909` | `35/70` | `[-0.057590, -0.032358]` |
| `S782M` `codamax >= 0.80` (`codatype`) | 2,220 | 231 | 59 | `-0.001508` | `[-0.019932, +0.011516]` | `0.8993` | `-0.048765` | `0.5106` | `31/59` | `[-0.006079, +0.001632]` |
| `S782M` without exact dedup (`codatype`) | 3,360 | 268 | 64 | `-0.005285` | `[-0.021412, +0.006090]` | `0.5296` | `+0.005542` | `0.8228` | `33/64` | `[-0.009207, -0.002533]` |
| `S782M` Balearic `BAL` (`codatype`) | 2,031 | 165 | 37 | `-0.000463` | `[-0.023950, +0.012107]` | `0.9673` | `-0.004032` | `0.8858` | `17/37` | `[-0.005749, +0.003144]` |
| `S782M` Hellenic `HEL` (`codatype`) | 1,300 | 103 | 29 | `-0.014342` | `[-0.032842, +0.004294]` | `0.2067` | `+0.016910` | `0.7188` | `15/29` | `[-0.016247, -0.006452]` |

## 3. Per-Type and Per-Unit Heterogeneity (`S19A` Primary, `T = 10 s`)

### 3.1 By `guy_coda_type` (`>= 20` eligible codas and `>= 3` dates)

| Coda Type | Codas | Bouts | Dates | Median `L` | `beta_pooled` | `beta_eq_date` | Dates `< 0` |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| `1+1+3` | 809 | 120 | 11 | 6.0 | `-0.072343` | `-0.046036` | `10/11` |
| `10i` | 46 | 16 | 4 | 8.5 | `-0.011831` | `-0.029018` | `3/4` |
| `4R2` | 35 | 11 | 3 | 5.0 | `-0.043355` | `-0.045422` | `2/3` |
| `5R1` | 208 | 44 | 8 | 5.0 | `-0.001270` | `+0.002866` | `6/8` |
| `6i` | 45 | 33 | 7 | 7.0 | `+0.264320` | `+0.441207` | `3/7` |
| `8R` | 20 | 13 | 5 | 4.0 | `-0.022238` | `-0.845691` | `2/5` |

### 3.2 By Social `Unit` (`>= 20` eligible codas and `>= 2` dates)

| Unit | Codas | Bouts | Dates | Median `L` | `beta_pooled` | `beta_eq_date` | Dates `< 0` |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| `A` | 475 | 65 | 3 | 5.0 | `-0.044788` | `-0.059891` | `3/3` |
| `F` | 151 | 28 | 2 | 5.0 | `+0.031716` | `+0.046078` | `0/2` |
| `J` | 136 | 20 | 4 | 5.5 | `-0.058353` | `+0.038280` | `3/4` |
| `S` | 185 | 30 | 3 | 6.0 | `-0.053713` | `-0.052535` | `3/3` |
| `U` | 286 | 43 | 3 | 4.0 | `-0.074618` | `-0.119506` | `3/3` |

## 4. Decision Rule Evaluation and Interpretation

- `s19a_neg_clear`: `True`
- `s19a_pos_clear`: `False`
- `s782m_neg_clear`: `False`
- **Pre-registered verdict:** `HETEROGENEOUS_OR_NULL` -> `theories/failed/bout-menzerath-compression.md`.

Cross-ocean bout-level Menzerath-Altmann compression is **not established**. Among the four audited public catalogues, only Dominica (`S19A` and overlapping `S01`) has within-recording timestamps; `S782M` lacks timestamps and shows a clean null under its coarse recording-file proxy (`beta_pooled = -0.004919`, 95% CI `[-0.020848, +0.006580]`, `p = 0.5601`), and `S03` is structurally ineligible. Within Dominica `S19A` focal wearers, a LODO-stable within-type compression slope appears at short gap thresholds (`T = 10 s`: `-0.046220`, 95% CI `[-0.056218, -0.037147]`, `p = 0.0262`, `13/14` dates negative; `T = 5 s`: `-0.063365`, `p = 0.0055`), surviving cross-tag deduplication (`-0.044973`) and within-bout position control (`-0.046304`), but it weakens to null at `T = 20 s` (`-0.021378`, `p = 0.3017`), under the native `Bout` column (`-0.006980`, `p = 0.7588`), under equal-date weighting (`-0.028826`, `p = 0.3569`), and under `nClicks`-only stratification (`+0.026582`), and is concentrated heavily in `1+1+3` (`-0.072343`, 809 of 1,290 codas) while `5R1` is flat (`-0.001270`).

## 5. Reproduction

```sh
python3 -I experiments/bout-menzerath-compression/score.py
python3 -I experiments/bout-menzerath-compression/check.py
```
