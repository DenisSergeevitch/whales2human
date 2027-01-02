# Overlap Audit and Opening-Gap / Rhythm / W01 Evaluation of Gero et al. (2016) Atlantic Sperm Whale Clans (Dryad 10.5061/dryad.53g73)

**Short answer: Dryad `10.5061/dryad.53g73` (`4,930` codas, 11 units) is a 100.00% bit-exact overlap with the 2005-2012 subset of [S01](../../SOURCES.md#s01-dominica-dialogues) (`DominicaCodas.csv`, `codaNUM2018 = 1..4930`, `max_abs_diff = 0.000000000 s`), adding zero novel codas, zero novel dates, and zero non-Dominica Atlantic regions or clans.** It cannot serve as an independent transfer test for [T-5076](../../theories/current/first-gap-duration-predictability.md), [#5649](../opening-gap-one-rhythm/README.md), or [W01](../../discoveries/closing.md), and its 9-ICI schema structurally caps all rows at 10 clicks, making a `W01` miss algebraically impossible. As a descriptive audit on those spent 2005-2012 Dominica recordings, however, two secondary findings emerge: (1) `1,140 / 4,930` identical ICI rows (`23.12%`, including `248` noise-to-noise string changes) carry different type strings between Gero et al. (2016) and `S01`, shifting pooled within-type `R^2_LODO` from `0.6048` to `0.5441` (`-0.0607`) across the full non-noise sets (`4,554` vs `4,535` scored rows, which differ in noise membership) and from `0.5874` to `0.5717` (`-0.0157`) on the exact identical `4,461`-row LODO-scored intersection; and (2) under the selection-matched `#5649` Besag-Clifford test on `EC1` five-click codas, only the `right` band (`1+1+3`-dominated) beats selection across both fixed-threshold duration halves (`R^2_excess = +0.1447`, `p_BC = 0.001`), while the pooled `left`-band excess (`+0.0899`) is driven by five `EC2` dates (`EC1` `left` alone fails selection: `r2_excess = +0.0116`, `p_BC = 0.057`), and `middle` leaves only `+0.0103` excess above its `0.8896` selection-matched null median.

2027-01-02, `@antonakulov` with Gemini Neon, [frozen plan](plan.md), [manifest](manifest.csv), [summary](summary.txt), [scorer](analyze.py), [independent recount](recount.py).

## 1. Pre-Committed Verdicts

| Module | Frozen Verdict | Basis (from `summary.txt`) |
| :--- | :--- | :--- |
| Module A (Overlap / Novelty) | **`COMPLETE_OVERLAP_WITH_S01_2005_2012`** | `DOMINICA_OVERLAP = 4,930`, `DOMINICA_NEW_OR_UNMATCHED = 0`, `NON_DOMINICA_NOVEL = 0`; `4,930 / 4,930` direct ID matches to `S01` `codaNUM2018 = 1..4930` with `max_abs_diff = 0.000000000 s` |
| Modules B & C (Clean Transfer on `NON_DOMINICA_NOVEL`) | **`NO_NOVEL_TRANSFER_SAMPLE`** | Zero novel non-Dominica or non-`S01` rows exist in the workbook; all Module B and C statistics below are descriptive controls on spent `S01` 2005-2012 recordings only |
| Module D (`W01` Applicability) | **`STRUCTURALLY_INELIGIBLE_10_CLICK_CAP`** | `max_ici_columns = 9` (`structural_max_clicks = 10`, `rows_ge12_clicks = 0`); misses (`>= 3` remaining clicks after trigger at click `>= 9`) are algebraically impossible |

## 2. Module A: Census, Overlap Audit, Anomalies, and Label Drift

### 2.1 Access and Byte-Level Provenance

The Dryad API file-download endpoint for `doi:10.5061/dryad.53g73` returns HTTP 401 without a bearer token (confirming the note in [LITERATURE.md](../../LITERATURE.md)). The official Dryad-curated CC0 1.0 Zenodo archive ([record 5009858](https://zenodo.org/records/5009858)) serves the exact same file: `596,441` bytes, MD5 `8c01265a3b281616e7adade9bab17efa` (matching Dryad API v2 `/api/v2/versions/3913/files`), SHA-256 `c7061951c06aefeb19e14c55660b0dc12a76739fb524f06d7fbbb0d51feae61c`. All four external files listed in [manifest.csv](manifest.csv) remain strictly outside Git and are verified by exact byte size and SHA-256 before parsing.

### 2.2 Exact Overlap and Residual Tolerance Checks Against `S01` and `S28V`

| Reference Table | Exact 1-to-1 Multiset (`1e-6 s`) | Set Matches | Residual `<= 1e-4 s` / `<= 2e-3 s` | Notes |
| :--- | ---: | ---: | :--- | :--- |
| `S01` `DominicaCodas.csv` (2005-2012, `codaNUM2018 = 1..4930`) | **4,930 / 4,930** | 4,930 | `0` / `0` (across all `S01_DC`) | Direct ID alignment `codaNUM == codaNUM2018`: `4,930 / 4,930` exact (`<= 1e-9 s`), `max_abs_diff = 0.000000000 s`, `0` ambiguous dates, `83` inherited dates |
| `S01` `DominicaCodas.csv` (2014-2016) | 0 | 0 | (included in `S01_DC` row above) | Zero overlap with 2014-2016 rows |
| `S01` `sperm-whale-dialogues.csv` | 0 | 0 | `0` / `149` | Zero exact or `0.1 ms` overlap; `149` coincidental `<= 2 ms` neighbors among 2014-2016 dialogues (including 2 exact-decimal `0.002 s` boundary pairs: `codaNUM 1902` / CSV row `2751` and `codaNUM 1962` / CSV row `1435`) |
| `S28V` `rsos211737_si_002.xlsx` (`FULL` + `less 25`) | **4,871 / 4,930** | 4,871 | `0` / `13` | `4,534` in `FULL` + `337` in `less 25`; `4,810` `DOM` + `61` `CAR`; years 2005 (`401`), 2007 (`40`), 2008 (`1,029`), 2009 (`285`), 2010 (`2,574`), 2011 (`116`), 2012 (`426`) |
| Union (`S01` + `S28V`) | **4,930 / 4,930** | 4,930 | `0` / `0` | Zero residual unmatched rows at any tolerance |

Every one of the 11 integer `Unit` codes (`1..11`) maps bijectively (`100.00%` per unit) to the 11 Dominica social units of 2005-2012 in `S01` and [S358G](../../SOURCES.md#s358g-unit-labels):
- `EC1` (`4,116` rows, `78` total dates): `1 -> A (273)`, `2 -> D (336)`, `3 -> F (1,207)`, `4 -> J (511)`, `5 -> N (296)`, `6 -> R (302)`, `7 -> T (382)`, `8 -> U (279)`, `9 -> V (530)`.
- `EC2` (`814` rows, `5` total dates): `10 -> P (388)`, `11 -> K (426)`.

### 2.3 Internal Schema and Anomaly Audit

- **Missing native dates:** `4,930 / 4,930` rows carry no date, year, recording ID, region, clan, or duration column natively.
- **Interval hygiene:** `0` negative ICIs, `0` interior zeros, `0` mismatches between active gap count and leading click count of `typeName`, `13` rows with a positive gap `< 15 ms`, and `115` within-unit near-copies (`< 2 ms`).
- **Internal exact duplicates:** Exactly `2` exact internal duplicate pairs exist (`codaNUM` `1112/1125` in Unit `3` and `3381/3386` in Unit `8`): both occur strictly within units, with `0` cross-unit-only duplicates (`internal_exact_dup_within_unit = 2`, `internal_exact_dup_across_units = 2`, `internal_exact_dup_cross_unit_only = 0`).
- **Low-dispersion diagnostic (`CV_pop < 5%`):** `721 / 4,930` rows (`14.62%`) have `CV_pop < 5%` (not filtered out): `583 / 814` (`71.6%`) in `EC2` vs `138 / 4,116` (`3.4%`) in `EC1`, and `631 / 721` (`87.5%`) in regular coda types (`5R3`, `5R1`, `4R1`, `4R2`, etc.) vs `90` in non-regular types. In this human-annotated dataset, low `CV_pop` is concentrated in regular coda types (especially `EC2` `5R3`) rather than being unique to automated detectors.
- **Regularity-filter guard:** `575` rows have `max(ICI) >= 2.6 * min(ICI)`; none are removed (`max_min_filter_applied = false`).

### 2.4 Coda-Type Reclassification Drift Between Gero (2016) and `S01`

Although all `4,930` ICI vectors are bit-identical between Gero (2016) and `S01` 2005-2012, case-insensitive coda type strings agree on `3,790 / 4,930` rows (`76.88%`) and differ on `1,140` rows (`23.12%`). The `1,140` string differences partition cleanly into four disjoint classes (`724 + 92 + 76 + 248 = 1,140`):
- **`724` named-to-other-named switches** (both naming-convention changes such as `4:1+3D -> 4D` (`217`), `7:7D -> 7D1` (`152`), `6:61 -> 6i` (`144`), `6:62 -> 6R` (`63`), `3:1+2 -> 3D` (`23`), and cluster-number inversions `4:1+31 -> 1+32` (`72`) and `4:1+32 -> 1+31` (`37`));
- **`92` Gero-named to `S01`-noise flips** (led by `65` rows of `5:1+1+3 -> 5-NOISE`);
- **`76` Gero-noise to `S01`-named flips** (led by `42` rows of `8:NOISE -> 8R`);
- **`248` noise-to-noise string changes** (including `5:NOISE -> 5-NOISE` (`114`), `6:699 -> 6-NOISE` (`83`), and `4:Noise -> 4-NOISE` (`17`)).

## 3. Module B: Opening-Gap Predictability (`T-5076`)

Because `NON_DOMINICA_NOVEL = 0` and `DOMINICA_NEW_OR_UNMATCHED = 0`, clean transfer is `NO_NOVEL_DATA`. The rows below are strictly **descriptive controls on spent `S01` 2005-2012 recordings** (never independent replication), computed without any `max < 2.6 * min` filter and with the explicit zero-variance LODO skip rule (`0` folds skipped on all non-empty cohorts). Cluster counts distinguish usable (contributing) clusters from total clusters in each cohort.

| Cohort (Clustering Unit) | Kept Codas (Usable / Total Clusters) | Primary `r` `[95% CI]` | `p_perm` | `R^2_LODO` `[95% CI]` | Uncond `r` (`R^2_LODO,uncond`) | `r(ln ICI_1, ln(n-1))` | Drop Largest Cluster (`r`, `R^2_LODO`) | Status |
| :--- | ---: | :--- | ---: | :--- | :--- | ---: | :--- | :--- |
| `NON_DOMINICA_NOVEL` | 0 (0 / 0) | NA | NA | NA | NA | NA | NA | `NO_NOVEL_DATA` |
| `DOMINICA_NEW_OR_UNMATCHED` | 0 (0 / 0) | NA | NA | NA | NA | NA | NA | `NO_NOVEL_DATA` |
| `DOMINICA_OVERLAP_ALL` (S01 Date) | 4,869 (82 / 83) | `+0.8577` `[+0.7988, +0.9097]` | `0.0005` | `+0.7301` `[+0.6852, +0.7802]` | `+0.6795` (`+0.5111`) | `-0.3797` | `2012-06-03` (`+0.8539`, `+0.7425`) | `DESCRIPTIVE_CONTROL_SPENT_S01_PASS` |
| `DOMINICA_OVERLAP_EC1` (S01 Date) | 4,056 (77 / 78) | `+0.8537` `[+0.7855, +0.9073]` | `0.0005` | `+0.7576` `[+0.6769, +0.8231]` | `+0.6847` (`+0.5377`) | `-0.3910` | `2010-03-04` (`+0.8515`, `+0.7555`) | `DESCRIPTIVE_CONTROL_SPENT_S01_PASS` |
| `DOMINICA_OVERLAP_EC2` (S01 Date) | 813 (5 / 5) | `+0.9141` `[+0.8808, +0.9441]` | `0.0005` | `+0.7838` `[+0.7139, +0.8635]` | `+0.6235` (`+0.3834`) | `-0.3422` | `2012-06-03` (`+0.8874`, `+0.7687`) | `DESCRIPTIVE_CONTROL_SPENT_S01_CANNOT_TELL` (`< 8` dates) |
| `DOMINICA_OVERLAP_NATIVE_UNIT` (Native Unit) | 4,869 (11 / 11) | `+0.8758` `[+0.8145, +0.9155]` | `0.0005` | `+0.7134` `[+0.6528, +0.7767]` | `+0.7008` (`+0.5176`) | `-0.3566` | `U3` (`+0.8630`, `+0.7226`) | `DESCRIPTIVE_CONTROL_SPENT_S01_PASS` |

Clustering by native `Unit` (`11 / 11` social units without `S01` date inheritance) slightly inflates within-stratum `r` (`+0.8758` vs `+0.8577`) while reducing `R^2_LODO` (`+0.7134` vs `+0.7301`), confirming that omitting calendar dates mixes across encounter days.

## 4. Module C: Within-Rhythm (`#5649`) and Within-Type Audit (Spent `S01` Controls)

### 4.1 Module C1: Five-Click Rhythm Bands with Besag-Clifford Selection-Matched Null

All rows in `NON_DOMINICA_NOVEL` are `0` (`NO_DATA`). On the spent `DOMINICA_OVERLAP` 2005-2012 recordings (`3,388` five-click codas total: `786` `left`, `865` `middle`, `789` `right`, `948` `outside`; `EC2` has only `5` usable of `5` total dates in `left` and `1` of `1` in `middle` and `right`, so `EC2` is `TOO_FEW` in all three bands). Both point excess (`R^2_obs - null_R2_med`) and its cluster-bootstrap 95% CI use the exact same median-null estimand.

| Spent Cohort & Band | Codas (Usable / Total Dates) | Observed `R^2` `[95% CI]` | Null Median `R^2` (`p95`) | Excess `R^2` `[95% CI]` | `p_BC` (`200`-sweep `p`) | Swaps Made / Offered (`Rate`) | Lower-Half Excess (`p_BC`, Usable / Total Dates) | Upper-Half Excess (`p_BC`, Usable / Total Dates) | `#5649` / Excess Bar |
| :--- | ---: | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `ALL` `left` | 786 (35 / 44) | `0.9612` `[0.9532, 0.9670]` | `0.8713` (`0.8825`) | **`+0.0899`** `[+0.0778, +0.0990]` | `0.001` (`0.002`) | `6,216,502 / 9,541,667` (`65.15%`) | `+0.0115` (`0.004`, 34 / 43) | **`+0.6273`** (`0.001`, 6 / 6) | `true` / `true` |
| `ALL` `middle` | 865 (62 / 66) | `0.9001` `[0.8710, 0.9225]` | `0.8902` (`0.8947`) | `+0.0099` `[+0.0037, +0.0167]` | `0.001` (`0.002`) | `6,016,387 / 10,413,209` (`57.78%`) | `+0.0062` (`0.416`, 44 / 48, `r = -0.304`) | `+0.0182` (`0.001`, 53 / 60) | `true` / **`false`** |
| `ALL` `right` | 789 (49 / 53) | `0.8673` `[0.7429, 0.9282]` | `0.7245` (`0.7402`) | **`+0.1428`** `[+0.0900, +0.2047]` | `0.001` (`0.002`) | `5,105,032 / 9,539,265` (`53.52%`) | **`+0.0683`** (`0.001`, 36 / 43) | **`+0.2808`** (`0.001`, 33 / 36) | `true` / `true` |
| `EC1` `left` | 232 (30 / 39) | `0.8403` `[0.7332, 0.9089]` | `0.8287` (`0.8408`) | `+0.0116` `[-0.0025, +0.0324]` | **`0.057`** (`0.070`) | `1,501,043 / 2,648,030` (`56.69%`) | `-0.0267` (`0.949`, 24 / 34) | `+0.0045` (`0.389`, 15 / 18) | **`false`** / **`false`** |
| `EC1` `middle` | 863 (61 / 65) | `0.8999` `[0.8720, 0.9230]` | `0.8896` (`0.8943`) | `+0.0103` `[+0.0040, +0.0171]` | `0.001` (`0.002`) | `5,994,076 / 10,390,747` (`57.69%`) | `+0.0127` (`0.345`, 44 / 48, `r = -0.304`) | `+0.0181` (`0.001`, 52 / 59) | `true` / **`false`** |
| `EC1` `right` | 778 (48 / 52) | `0.8668` `[0.7377, 0.9292]` | `0.7221` (`0.7372`) | **`+0.1447`** `[+0.0939, +0.2091]` | `0.001` (`0.002`) | `5,016,345 / 9,413,319` (`53.29%`) | **`+0.0748`** (`0.001`, 35 / 42) | **`+0.2800`** (`0.001`, 33 / 36) | `true` / `true` |

Key methodological observations on these spent Dominica 2005-2012 controls (mirroring [#5649](../opening-gap-one-rhythm/README.md) on Watkins):
1. **Clan-mixture composition in the `left` band:** Pooling `EC1 + EC2` makes the `left` band appear to hold strongly (`r2_excess = +0.0899`, `p_BC = 0.001`). In reality, `EC2 left` consists of `554` codas (`536` `5R3` + `18` `NOISE`) from just `5` dates, and `ALL left upper_half` (`dur > 1.081250 s`, `393` codas across `6` usable of `6` total dates, `r2_excess = +0.6273`) consists of `369` `EC2 5R3` + `14` `EC2 NOISE` + `10` `EC1 5R3`. Within `EC1` alone (`232` codas, `30` usable of `39` total dates), `left` fails selection (`r2_excess = +0.0116`, `95% CI [-0.0025, +0.0324]`, `p_BC = 0.057`; `200`-sweep `p_BC = 0.070`; both fixed-threshold duration halves null at `p_BC = 0.949` and `0.389`).
2. **Selection inflation in the `middle` band:** In `EC1 middle` (`863` codas, `61` usable of `65` total dates), the observed `R^2_LODO` is `0.8999`, while the selection-matched null median already reaches `0.8896`, leaving only `+0.0103` excess (`95% CI [+0.0040, +0.0171]`, below the pre-committed excess bar `+0.0493`). In `lower_half` (`dur <= 0.338000 s`, `432` codas, `44` usable of `48` total dates), within-date `r` turns negative (`-0.3043`, `p_BC = 0.345`).
3. **Robust excess in the `right` band (`EC1`):** Only `EC1 right` (`778` codas, `48` usable of `52` total dates) clears both `#5649` and excess bars (`r2_excess = +0.1447`, `95% CI [+0.0939, +0.2091]`, `p_BC = 0.001`; `5,016,345 / 9,413,319` admissible swaps, `53.29%`), holds under `200` sweeps (`10,009,693 / 18,808,002` swaps, `53.22%`, `r2_excess = +0.1447`, `p_BC = 0.002`), holds without the largest date (`2008-04-19`: `r2_excess = +0.1296`, `p_BC = 0.001`), holds under the `< 2 ms` near-copy screen (`r2_excess = +0.1460`, `p_BC = 0.001`), and holds across both halves of the fixed-threshold median-duration sensitivity split (`lower_half`: `dur <= 1.007250 s`, `35` usable of `42` dates, `+0.0748`, `p_BC = 0.001`; `upper_half`: `dur > 1.007250 s`, `33` usable of `36` dates, `+0.2800`, `p_BC = 0.001`). Note that the half splits are fixed-threshold sensitivity analyses (holding the observed sample median duration fixed during tail swaps), because an admissible same-date swap within the band (for example, `codaNUM` `680` and `669` on `2005-01-23`) can shift the sample median duration slightly (`1.007250 -> 1.007950 s`).
4. **Band-alone decomposition (`5`-click codas):** On `ALL` (`3,388` codas), `band_mean` reaches `R^2 = 0.3628`, `first_gap` alone reaches `0.7502`, `band_mean + first_gap` reaches `0.8295`, and `first_gap_over_band_mean` is `0.7324` (`EC1`: `0.4098`, `0.7901`, `0.8201`, `0.6951`).

### 4.2 Module C2: Within-`typeName` Conditioning and OPTICSxi Label-Drift Sensitivity

Post-plan methodological note (keeping frozen [plan.md](plan.md) unchanged): Gero et al. (2016, PMC4929901) ran OPTICSxi clustering on **absolute** ICIs rather than relative ICI vectors (correcting the wording in `plan.md` Section 5.2). Because cluster membership is still a function of the ICI vector, plain within-type permutations do not condition on type-selection constraints, so Module C1 remains the primary selection-controlled rhythm test.

On spent `DOMINICA_OVERLAP` (clustered by `S01` Date, excluding noise labels):
- **Full non-noise sets (different row sets due to noise-boundary flips):**
  - `ALL` Gero (2016) `typeName` (`4,554` rows, `4,554` LODO-scored, `82` usable of `83` total dates): `r = +0.7443` (`95% CI [+0.6850, +0.7917]`, `p_perm = 0.0005`), `R^2_LODO = +0.6048`.
  - `ALL` `S01` `CodaType` (`4,539` rows, `4,535` LODO-scored, `82` usable of `83` total dates): `r = +0.7238` (`95% CI [+0.6571, +0.7776]`, `p_perm = 0.0005`), `R^2_LODO = +0.5441` (`-0.0607` lower than Gero `typeName`, reflecting both noise-set changes and named-type relabelling; `EC1`: `0.6067` on `3,820` scored rows vs `0.5689` on `3,786` scored rows; `EC2`: `0.7726` on `702` scored rows vs `0.7428` on `713` scored rows).
- **Identical-row intersection (isolating pure named-type reclassification on the exact same codas):**
  - `ALL` common named rows: `4,463` rows (`4,463` Gero-scored vs `4,461` `S01`-scored). Restricting to the exact fixed-point intersection LODO-scorable under both schemes (**`4,461` identical rows**, excluding `codaNUM` `1474` and `1738` which lack `>= 2` training `8R` codas in their held-out folds; `82` usable of `83` total dates): Gero `r = +0.729823`, `R^2_LODO = +0.587351` vs `S01` `r = +0.727113`, `R^2_LODO = +0.571687` (`delta_r = -0.002710`, **`delta_r2 = -0.015664`**).
  - `EC1` identical LODO-scored intersection (`3,734` identical rows out of `3,743` common named, `9` excluded, `77` usable of `78` dates): Gero `R^2_LODO = +0.592833` vs `S01` `+0.587725` (`delta_r = -0.003228`, `delta_r2 = -0.005109`).
  - `EC2` identical LODO-scored intersection (`688` identical rows out of `720` common named, `32` excluded, `5` usable of `5` dates): Gero `R^2_LODO = +0.806510` vs `S01` `+0.810178` (`delta_r = +0.002849`, `delta_r2 = +0.003669`).
  - Across all `4,930` rows there are `92` Gero-named to `S01`-noise and `76` Gero-noise to `S01`-named flips; inside the filtered Module C2 sample (`>= 15 ms` gaps, `4,869` kept rows), there are `91` Gero-named to `S01`-noise and `76` Gero-noise to `S01`-named flips (`codaNUM 3354`, a `6:61 -> 6-NOISE` row with an `8.1 ms` third gap, is excluded by the `15 ms` floor). Descriptively comparing `S01` minus Gero `R^2_LODO` across the three nested row sets (without attributing fixed shares to noise flips alone): `delta_r2 = -0.060696` on the full non-noise sets (`4,554` vs `4,535` scored rows), `-0.021892` on the `4,463` common named rows (`4,463` Gero-scored vs `4,461` `S01`-scored), and `-0.015664` on the `4,461` identical LODO-scored intersection after excluding `codaNUM 1474` and `1738` (that final two-row exclusion changes `delta_r2` by `+0.006227` with no noise-boundary flips).
- **Qualifying individual Gero (2016) coda types (`>= 8` usable dates, `>= 100` usable codas):**
  - Strong positive: `5:1+1+3` (`1,503` rows, `53` usable of `58` total dates: `r = +0.8797`, `R^2_LODO = +0.8315`), `6:61` (`146` rows, `29` of `43` dates: `r = +0.8049`, `R^2_LODO = +0.7125`), `8:8i` (`125` rows, `23` of `35` dates: `r = +0.6094`, `R^2_LODO = +0.5325`), `7:7i` (`118` rows, `22` of `36` dates: `r = +0.5994`, `R^2_LODO = +0.4752`).
  - Weak or negative: `5:5r1` (`1,007` rows, `54` usable of `57` total dates: `r = +0.1700`, `R^2_LODO = +0.0396`), `5:5r2` (`133` rows, `15` usable of `18` total dates: `r = +0.2408` `[-0.0471, +0.5159]`, `R^2_LODO = -0.0446`), and **`4:1+3d`** (`217` rows, `18` usable of `22` total dates: **`r = -0.2430`** `[-0.3871, -0.1098]`, `p_perm = 0.003`, `R^2_LODO = -0.1223`).

## 5. Module D: `W01` Applicability and Power Audit

The workbook has `9` ICI columns (`ICI1..ICI9`), capping all codas at `10` clicks (`0` rows `>= 12` clicks). Because a `W01` miss requires at least `3` clicks remaining after a trigger at click `9` or later (`n_clicks >= 12`), a miss is algebraically impossible (`STRUCTURALLY_INELIGIBLE_10_CLICK_CAP`, consistent with `DominicaCodas.csv` in [the ending guide](../../theories/current/ending-guide.md)).

- `NON_DOMINICA_NOVEL`: `0` rows.
- `DOMINICA_NEW_OR_UNMATCHED`: `0` rows.
- `DOMINICA_OVERLAP` (spent `S01` 2005-2012): `194` rows with `>= 9` clicks (`190` passing `>= 15 ms` floor on first 8 gaps, `116` with `mean(ICI_1..ICI_8) <= 60 ms`), `110` passing the canonical `W01` opening screen (`30..60 ms` 6-gap median), yielding `6` triggers (`6/6` tautological hits, `0` misses) and `3` same-date matched forecasts (`3/3` hits vs `3.000000` peer expectation on `3` dates, `matched_excess = 0.000000`, `95% CI [0.000000, 0.000000]`, excess rate `0.000000` `[0.000000, 0.000000]`).

## 6. Limits and Verification

- **Scope:** Because `GERO2016` is 100% spent `S01` 2005-2012 Dominica data, none of the positive controls in Modules B or C count as new independent transfer evidence. Nothing here makes listener, semantic, or causal claims.
- **Verification:** Both `analyze.py --self-test` and `recount.py --self-test` pass under `python3 -O -I -B` with zero `assert` statements (including adversarial checks on strict 4-unique-ID manifest validation, strict `1..4930` workbook intake, 1-to-1 pair reservation and `S28V` unit/tolerance matching, `Syy == 0` and per-clan/unit novel branches, date-preserving `W01` excess/CI calculation, and symmetrical non-finite token rejection preserving `NA`); `analyze.py --no-write` reproduces `summary.txt` with `0` byte differences; and `recount.py` (`0` shared project imports with `analyze.py`; both scripts use standard-library modules only, sharing `14` Python standard-library modules excluding `__future__`, with a streaming `ET.iterparse` XML reader, direct pointwise LODO in Modules B and C2, the same collapsed cluster-cross-product LODO algebra in Module C1 across Besag-Clifford chains, and pre-parse SHA-256 verification of `plan.md`, `manifest.csv`, and all four external datasets) checks 100% of all `189` lines in `summary.txt` with `0` skipped and `0` mismatches.
