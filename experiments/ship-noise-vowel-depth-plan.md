# Plan: Exploratory audit of S82R ship-noise labels (URN), S58B coda vowels (a/i), and S06 hydrostatic depth confounding

- **Accountable owner:** `@antonakulov`
- **Status:** **Exploratory measurement, confounding, and data-integrity audit** (reanalysis of existing 2014-2016 Dominica deployments; no discovery in `README.md` changed).
- **Related tracks:** Directly informs [T-58](../theories/current/spectral-entry.md), [T-82](../theories/failed/later-repertoire.md), [T-244](https://github.com/DenisSergeevitch/whales2human/pull/244), [T-293](https://github.com/DenisSergeevitch/whales2human/pull/293), and builds on the paired-tag clock/sensor audit in [T-295](https://github.com/DenisSergeevitch/whales2human/pull/295).

## 1. Inputs and verified digests

1. **`S82R` (`Results.xlsx`):** Project CETI `Database-for-ship-noise` (`3c0fe9dc49c08c315995ae92e4de9045e07f2b82`), SHA-256 `eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29`. Supplies `Tag`, `Date`, `Bout`, `Whale`, `Focal`, `TsTo`, `TagOnTime`, `Tag on + TsTo`, `Duration`, `nClicks`, and `URN` labels across `3,948` tagged Dominica codas (`1,429` focal).
2. **`S82R` (`codasp_w_urn.csv`):** Same repository and revision (`3c0fe9dc...`), SHA-256 `7da160c79c1ce76984fddc12e499163bdbf60920612a7372ff4cb4943219f55a`. Supplies `1,375` focal codas matching `1,375/1,375` `codanum` identifiers in `S58B` (`codamd.csv`), with manual (`handv`) and automatic (`autovbycoda`) vowel categories (`a`/`i`), `codatype`, `Duration`, `URN`, and `AIS_Data`.
3. **`S06` v2 (Jacobs et al. 2024, Mendeley v2, CC BY 4.0):** 27 DTAG `prh10`/`prh13.mat` files. Exact sampling rate `fs` is read directly from each `.mat` file (respecting the two `12.5 Hz` files `sw16_133bprh13.mat` and `sw16_134aprh13.mat` documented in `#295`).

## 2. Checks and falsification criteria

1. **Check 1 (Hydrostatic depth vs `a`/`i` coda vowels, `S58B` + `S06`):**
   - Measure vowel probability `P(a)` across fine depth bins (`0-10`, `10-20`, `20-40`, `40-80`, `80-150`, `150-400 m`) for both `handv` and `autovbycoda`.
   - Test within-whale transitions (`< 20 m` vs `>= 40 m`) across all tags with `>= 5` codas in each bin, both overall and strictly within quiet codas (`URN = 0`).
   - Test **descent vs ascent vs level symmetry** (`dp/dt > +0.3`, `< -0.3`, `|dp/dt| <= 0.3 m/s`) to distinguish hydrostatic depth/pressure from dive-start behavioral context.
2. **Check 2 (Depth/speed confounding and Simpson's paradox in `S82R` `URN` labels):**
   - Compare depth `p` and vertical speed `|dp/dt|` between `URN = 0` and `URN = 1` focal codas.
   - Re-evaluate `URN -> vowel (a/i)` across depth strata (`< 25`, `25-100`, `>= 100 m`), speed strata (`< 0.4`, `>= 0.8 m/s`), independent pure bouts (`n = 126`), within-tag shallow strata, and multivariable logistic models (Model 1: `URN`; Model 2: `URN + log(1 + p/10) + |dp/dt|`; Model 3: adding `p/100`, signed `dp/dt`, and tag fixed effects), reporting **date-cluster** and **bout-cluster** bootstrap 95% CIs (`1,000` replicates) alongside naive coda-level Wald tests so autocorrelation effects remain transparent.
   - Check coda duration stratified by exact `codatype` (`1+1+3`, `5R1`, `5R3`) and depth, plus dialogue reply probability and reply latency (partner coda within `5 s`) stratified by depth.
3. **Check 3 (Simultaneous two-tag positive control for `URN`):**
   - On the four synchronized Dominica tag pairs with `URN` labels (`sw119a/b`, `sw078a/c`, `sw090a/b`, `sw091a/b`), align tags by acoustic shared-coda offsets from `#295` and measure cross-tag `URN` agreement and Cohen's kappa within `5 s`, `15 s`, and `60 s` windows.
4. **Check 4 (Clock-integrity and `AIS_Data` audit in `S82R`):**
   - Compare wall-clock `TagOnTime` differences against acoustic offsets for all simultaneous pairs, count `#NUM!` formula errors in `Tag on + TsTo`, and audit `AIS_Data` coverage (`URN = 0` vs `URN = 1`) and its depth-stratified association with vowels.

## 3. Claim limits

- Reanalysis of existing 2014-2016 Dominica deployments (no new field recordings or hydrophone spectrogram re-scoring).
- Demonstrates strong hydrostatic depth confounding and low cross-tag label reliability in `S82R`, not that ship noise has zero biological effect under properly calibrated, depth-matched, multi-sensor noise measurements.
- Does not claim that hydrostatic compression accounts for 100% of vocal spectral variation (for example, individual deep `i`-codas occur in `sw091a` bout 13 and are reported explicitly).

---

## Post-Outcome Revisions

The original plan committed in `b33f420` is preserved word for word above. Subsequent changes made after inspecting results and receiving review feedback are listed by date below.

### 2026-12-20 (after initial runs and recount audit)

1. **Retrospective thresholds and expected direction made explicit:** Documented that depth cutoffs (`< 20 m` vs `>= 40 m`, `< 25 m`, `100 m`, fine bins), vertical-speed threshold (`abs(dp/dt) > 0.3 m/s`), and cross-tag window (`<= 15 s`, keeping `5 s` and `60 s` in the script) were chosen exploratorily rather than frozen before opening the files, and stated the three competing mechanisms for a depth-vowel transition (hydrostatic air-sac compression, shallow surface-reflection / multipath acoustics near `< 20 m`, and behavioral dive state as in `#244`).
2. **Direct `S58B` parity check added:** Added optional `--s58b` verification of `S58B` `codamd.csv` (SHA-256 `e3fc6b40...`) confirming `1,375/1,375` exact `codanum`, `handv`, `codatype`, and `Duration` parity with `S82R` `codasp_w_urn.csv`.
3. **Within-type `1+1+3` analysis and `5R1` boundary:** Added strictly within-`1+1+3` shallow-vs-deep transitions (`< 20 m` vs `>= 40 m`) to separate depth from coda-type mix (`5R1` has only `n = 1` shallow observation and is untestable on its own).
4. **Cross-validation and sensitivity additions:** Added leave-one-date-out (LODO) depth-only logistic accuracy, `BOTH_1` dual-focal exclusion, `1-tag-per-date` `M3` bootstrap sensitivity, strictly post-offset `5 s` next-non-focal checks, `sw091a/b` bout 13 two-whale duet counterexample, `codaswithouturn` `AIS_Data` sheet design audit (including `sw061b`-excluded sensitivity), `#NUM!` 16-bit Excel `TIME` overflow diagnosis (`TsTo > 32,767 s`), and cross-reference to `#293` cross-tag vowel disagreement.
5. **Check 3 headline narrowed and split by `BOTH_1` vs distinct calls:** While the script retains all four paired tags across `5 s`, `15 s`, and `60 s` windows, the main report table focuses on the `<= 15 s` window across the `3` dates with qualifying focal pairs (`sw119`, `sw090`, `sw091`) and splits identical shared calls (`BOTH_1`, `51` pairs) from distinct near-simultaneous focal calls (`50` pairs).

### 2026-12-21 (after maintainer review)

1. **Restored original `b33f420` plan text verbatim** above (correcting the earlier in-place rewrite).
2. **Separated development dates from already-scored later dates and dropped "out-of-sample generalization" for LODO:** Five of the 12 dates (`2015-04-01` onward) were already scored in earlier repository work and are not fresh out-of-sample evidence. Described LODO accurately as leave-one-date-out cross-validation across the 12 already-examined dates (plus development-only LODO across the 7 dates `< 2015-04-01`), and added explicit `1+1+3` breakdowns for development dates (`169/446` shallow vs `164/171` deep), later dates (`0/30` vs `24/26`), and excluding `sw061b` (`166/352` vs `65/71`; development excluding `sw061b`: `166/322` vs `41/45`).
3. **Stated the scientific verdict directly** in `LOG.md` and `experiments/README.md` (removing references to multi-model reruns as independent verification) and added a concise summary of what `T-345` adds to Beguš et al. (2025) *Open Mind* ([S182C](../SOURCES.md#s182c-click-spectra)).
