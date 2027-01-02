# Post-coda recovery pause vs. preceding coda duration and click count (`S19A` & `S01`)

@lebedevilya · 2027-01-02 · [Frozen plan](../../experiments/post-coda-recovery-pause/plan.md) (`c7031ea9fc`) · [Full report](../../experiments/post-coda-recovery-pause/report.md) · [Results](../../experiments/post-coda-recovery-pause/results.json)

**Verdict: `NULL_OR_CONFOUNDED`.** Within same-annotation-role Dominica sperm whale coda bouts (`0 < gap_after <= 20 s`), neither preceding coda duration (`ln(Duration_t)`) nor click count (`nClicks_t`) predicts a **longer** subsequent silence (`ln(gap_after_t)`) after controlling for `(Date, Tag)` fixed effects, local bout tempo (`ln(gap_before_t)`), and `CodaType_t`. Instead, raw within-`(Date, Tag)` slopes are **negative** (`beta_dur = -0.111811`, `beta_clk = -0.012033`) and vanish or fail out-of-sample LODO once `CodaType_t` is controlled (`M2_DUR_TYPE`: `beta = -0.050083`, `p_perm_two = 0.5402`, LODO `Delta_MSE = -0.000938`). This Stage 2 within-voice timing reanalysis changes no discovery-table entry (`README.md`) or progress-bar stage (`assets/progress.json`).

## Why the prediction failed

| Model / Check | `n` | `beta` | Date-cluster 95% CI | `p_perm_pos` | `p_perm_two` | LODO `Delta_MSE` |
| --- | ---: | ---: | --- | ---: | ---: | ---: |
| `S19A` `M1_DUR` (`FE(Date, Tag)`) | 1,003 | `-0.111811` | `[-0.203750, +0.023896]` | `1.0000` | `0.0005` | `+0.000481` |
| `S19A` `M1_CLK` (`FE(Date, Tag)`) | 1,003 | `-0.012033` | `[-0.016929, -0.004017]` | `0.9975` | `0.0145` | `+0.001190` |
| `S19A` `M2_DUR_TYPE` (`FE(Date, Tag, CodaType_t)`) | 979 | `-0.050083` | `[-0.241417, +0.206357]` | `0.7351` | `0.5402` | `-0.000938` |
| `S19A` `M2_CLK_TYPE` (`FE(Date, Tag, CodaType_t)`) | 979 | `+0.010606` | `[-0.014056, +0.299070]` | `0.1059` | `0.1979` | `+0.000175` |
| `S19A` `no_intervening_partner` (`ln(Dur)`) | 398 | `-0.178107` | `[-0.279050, -0.084385]` | `1.0000` | `0.0005` | `+0.005077` |
| `S19A` `no_intervening_partner` within-type (`ln(Dur)`) | 370 | `-0.159767` | `[-0.325482, +0.079578]` | `0.9190` | `0.1659` | `-0.000236` |
| `S19A` `drop_both` (`51` dual-focal pairs, `ln(Dur)`) | 968 | `-0.116919` | `[-0.218736, +0.035555]` | `1.0000` | `0.0005` | `+0.000204` |
| `S19A` `drop_all_second_tag` (`ln(Dur)`) | 953 | `-0.111449` | `[-0.205857, +0.026044]` | `1.0000` | `0.0005` | `+0.000367` |
| `S19A` `clean_rows` (`ln(Dur)`) | 951 | `-0.124331` | `[-0.203174, -0.017811]` | `1.0000` | `0.0005` | `+0.001595` |
| `S01_WHALE1` (`ln(Duration_t)`) | 1,007 | `-0.096049` | `[-0.213636, +0.065433]` | `0.9995` | `0.0015` | `-0.001431` |
| `S01_WHALE1` (`nClicks_t`) | 1,007 | `-0.023785` | `[-0.025502, -0.008782]` | `1.0000` | `0.0010` | `+0.003010` |
| `S01_ALL_WHALES` (`ln(Duration_t)`, `FE(REC, Whale)`) | 2,496 | `-0.000427` | `[-0.072889, +0.233961]` | `0.5087` | `0.9935` | `-0.001154` |
| `S01_ALL_WHALES` (`nClicks_t`, `FE(REC, Whale)`) | 2,496 | `-0.019667` | `[-0.026177, +0.000933]` | `0.9995` | `0.0015` | `+0.001194` |

## What to preserve

1. **No post-coda refractory/recovery pause scaling:** Contrary to a biomechanical or breath-recovery model, longer codas do not force longer post-coda pauses in Dominica focal-role bouts (`0/6` pre-registered gates passed for both `ln(Duration_t)` and `nClicks_t`), complementing [T-3593 (`pre-post-pause-asymmetry`)](pre-post-pause-asymmetry.md).
2. **Coda-type mixture explains the raw negative association:** Within `(Date, Tag)`, longer codas coincide with slightly shorter subsequent silences (`beta_dur = -0.111811`), even when excluding gaps with intervening `Focal == 0` partner codas (`beta_dur = -0.178107`), consistent with bout regimes where multi-click/long codas occur in rapid exchanges. Controlling for `CodaType_t` eliminates the duration slope (`beta_dur_type = -0.050083`, `p_perm_two = 0.5402`, negative LODO `Delta_MSE`).
3. **Strong local bout-tempo persistence:** Across all models, `ln(gap_before_t)` strongly predicts `ln(gap_after_t)` (`beta_prev = +0.2446` in `M1_DUR`, `+0.2026` in `M2_DUR_TYPE`).
4. **Methodological caveats & attribution:** `S19A` (Maor Assayag, Shane Gero, Orr Paradise & Roee Diamant, 2026; [S19A](../../SOURCES.md#s19a-retagged-deployment)) and `S01` (Sharma et al., 2024 / Project CETI / DSWP; [S01](../../SOURCES.md#s01-dominica-dialogues)) share ~96% of Dominica 2014–2016 codas. `Focal == 1` and `Whale` labels are table-level annotation roles (`coda-loudness-label`, `coda-two-wearers`, `coda-numbers-restart`), not verified biological caller identities, and surface bouts (< 2 m) can omit calls (`coda-surface-gap`).
