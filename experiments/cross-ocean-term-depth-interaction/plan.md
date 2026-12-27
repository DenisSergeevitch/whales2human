# Pre-registered Plan — Cross-Ocean `log1p_term × depth_km` Interaction & Matched Depth Strata (Dominica `S590Z` vs Norway `S243C`)

- **Status:** Frozen before writing or running scoring code (`2026-12-27`).
- **Branch:** `research/cross-ocean-term-depth-interaction` (owner `@sliday`, with Gemini).
- **Closest prior results & shared encounters:** Direct capstone test following [`research/norway-s243c-terminal-mechanism`](https://github.com/sliday/whales2human/tree/research/norway-s243c-terminal-mechanism) (where Norway `deep` buzzes gave `log1p_term → log_next_ibi = -0.1125`, matching Dominica [`research/s590z-search-interval-transfer`](https://github.com/sliday/whales2human/tree/research/s590z-search-interval-transfer) `-0.1185`, while Norway `shallow-sparse` gave `-0.6874` and `mid-active` gave `-0.7688`). Reuses **Dominica `S590Z`** (`20` individuals, `243` true dives; `D001..` never deanonymized) and **Norway `S101B`/`S243C`** (`28` deployments, `23` dates); **zero shared encounters** between the two oceans.

## 1. Discriminating Hypothesis (`H_DEPTH_LAW`)

Does the strength of `log1p_term → log_next_search` shift smoothly from strongly negative at shallow depths toward zero at deep depths in **both** oceans — with zero arbitrary cutoffs?

| Test | Prediction under `H_DEPTH_LAW` | Failure / Rival |
| --- | --- | --- |
| **D1 (`S590Z` continuous `log1p_term × depth_c`):** Center `depth_c = depth_m / 1000.0 - 0.55`. Fit on `log_next_search` (`ind` FE & TRUE `dive` FE). | `β(log1p_term × depth_c) > 0` (shallower buzzes more negative, deeper buzzes closer to zero). | `<= 0` or 95% ind CI spans `0`. |
| **D2 (`S243C` continuous `log1p_term × depth_c`):** Identical centered term on Norway `log_next_ibi` (`ind` FE & `gap > 600 s` pseudo-dive FE, with and without `plat_pp`). | `β(log1p_term × depth_c) > 0` (`LOIO_min > 0`). | `<= 0` or 95% dep CI spans `0`. |
| **D3 (Matched depth strata `<550 m`, `550–750 m`, `>=750 m` in BOTH oceans):** Compare `log1p_term → log_next_search` across identical physical depth bins. | Both oceans agree inside `550–750 m` and `>=750 m`, and shallowest bin (`<550 m`) is most negative. | Non-monotonic or opposite ocean divergence inside matched depth bins. |
| **D4 (`log1p_term × depth_c` on `log_pause_pos`):** Does Dominica's `-0.7521` pause compression also weaken with depth, or remain depth-invariant? | Clear sign vs null across `S590Z` (`dive` FE) and `S243C` (`ind` FE). | CI spans `0` in both oceans (`PAUSE_DEPTH_INVARIANT`). |

**Hard boundaries:** Never deanonymize `S590Z` `D001..` deployment IDs. Never load `S101B` `.Rd`. Single-whale kinematics only; zero listener claim; no discovery-table or progress-bar edit.

## 2. Pinned Data Sources (Zero Outcomes Examined for Depth Interaction)

- [`S590Z`](../../SOURCES.md#s590z-dominica-feeding-buzzes) — Zaffina et al. (2026), CC BY 4.0, `buzz_events.csv`, SHA-256 `69c6d1d6d615d947f16f199446d461ea818a8e12ec5cb0d04243f8f450e9bf2a`. Verified depth counts across `3,686` buzzes: `<550 m`: `502` (`19` ind), `550–750 m`: `2,088` (`20` ind), `>=750 m`: `1,096` (`19` ind); `p10/p25/med/p75/p90 = 528.7 / 593.2 / 685.9 / 765.3 / 821.6 m`.
- [`S101B`](../../SOURCES.md#s101b-buzz-tables) — `Data_Sheet_1.ZIP`, SHA-256 `2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5` (`IsojunnoMiller_2018_btab.csv` ONLY).
- [`S243C`](../../SOURCES.md#s243c-individual-buzz-clicks) — `data_sheet_2.zip` (`8570ec455897b00bd1295b0309d14320a253b2d0811f3d9b9708a76877c5a476`) + `data_sheet_3.zip` (`dd62b9ca0150e62d8506d0577e5868fa3eeacadb4135265ca11557a28b17b9c4`).
- Credit Isojunno & Miller (2018), Mark Johnson, Peter Madsen, 3S crews/teams, and Zaffina et al. (2026) / DSWP / Project CETI.

## 3. Harmonized Specifications & Frozen Verdict Rules

- **Centered depth:** `depth_c = depth_m / 1000.0 - 0.55` (km relative to `550 m`, so main effect `log1p_term` evaluates at exactly `550 m`). Interaction term: `term_x_dc = log1p_term * depth_c`.
- **Harmonized covariate matrix (`H_COLS` — identical physical predictors across both oceans):**
  `[log1p_ramp, log1p_plat, log1p_term, depth_c, term_x_dc, log_mrate, log_xrate]`.
  - **Norway-rich sensitivity (`NO_RICH`):** `H_COLS + [log_odba, abs_vs, log_pv, log_hv]` (and `NO_RICH_PP`: `+ [plat_pp]`).
  - **Dominica `S590Z` sample:** exact `3,442` intra-dive pairs from `s590z-search-interval-transfer` (`ind` FE & TRUE `dive` FE, equal weight per `individual_id`, `2,000`-draw ind-cluster bootstrap seed `20261227`, `20`-fold `LOIO`).
  - **Norway `S243C` sample:** exact `3,044` pairs from `norway-s243c-click-subphases` (`dt > 1e-6`, `>= 10` intervals, 5-interval rolling median, `theta = 0.70 * p90`, `0 < ttnb <= 600 s`; `ind` FE & `gap > 600 s` pseudo-dive FE, equal weight per deployment, `2,000`-draw dep-cluster bootstrap seed `20261227`, `28`-fold `LOIO`).
- **Frozen verdicts:**
  - **D1 (`S590Z` `dive` FE `term_x_dc → log_next_search`):** `S590Z_DEPTH_INTERACTION_POS` if 95% ind CI lower `> 0` and `LOIO_min > 0`; `S590Z_DEPTH_INTERACTION_NEG` if CI upper `< 0` and `LOIO_max < 0`; else `S590Z_DEPTH_INTERACTION_NULL`.
  - **D2 (`S243C` `ind` FE `term_x_dc → log_next_ibi`, `H_COLS`):** `NORWAY_DEPTH_INTERACTION_POS` if 95% dep CI lower `> 0` and `LOIO_min > 0`; `NORWAY_DEPTH_INTERACTION_NEG` if CI upper `< 0` and `LOIO_max < 0`; else `NORWAY_DEPTH_INTERACTION_NULL`.
  - **D3 (Matched depth strata `<550`, `550-750`, `>=750 m` using `STRATA_COLS = [log1p_ramp, log1p_plat, log1p_term, depth_c, log_mrate, log_xrate]`):** `CROSS_OCEAN_DEPTH_LAW` if both `D1` and `D2` are `*_POS`; `NORWAY_ONLY_DEPTH_LAW` if only `D2` is `*_POS`; `DOMINICA_ONLY_DEPTH_LAW` if only `D1` is `*_POS`; else `DEPTH_LAW_NULL_OR_OPPOSITE`.
  - **D4 (`term_x_dc → log_pause_pos`):** `BOTH_PAUSE_POS`, `BOTH_PAUSE_NEG`, `SINGLE_OCEAN_PAUSE_MOD`, or `PAUSE_DEPTH_INVARIANT`.

## 4. Sensitivities

- `S590Z`: `S_CAP_600` (`ttnb <= 600 s`), `S_UNWEIGHTED`, `S_DIVE_EQ`, `S_NO_COMB`.
- `S243C`: `NO_RICH` (`+ movement controls`), `NO_RICH_PP` (`+ plat_pp`), `S_FILT_TRUE`, `S_UNWEIGHTED`, `S_DAY_EQ`.
- Descriptive Norway `<300 m` shallowest bin (`S243C` only, since Dominica starts at `324 m`).

## 5. Verification

- `test_score.py`: 4 synthetic unit tests (exact `depth_c` & `term_x_dc` centering recovery; `D1`/`D2` planted positive interaction verdict; `D3` `CROSS_OCEAN_DEPTH_LAW` verdict; `D4` `PAUSE_DEPTH_INVARIANT` verdict).
- `check.py`: zero-import verifier independently reading all 4 inputs (`buzz_events.csv`, `Data_Sheet_1.ZIP`, `data_sheet_2.zip`, `data_sheet_3.zip`) and checking `10` headline quantities to `MAX ABS DIFF < 1e-12`.
