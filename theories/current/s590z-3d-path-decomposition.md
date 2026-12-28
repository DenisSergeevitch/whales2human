# DSWP 2014–18 3-D Inter-Buzz Path, Chord, Tortuosity & Speed Decomposition (`S590Z`)

- **Status:** **All three pre-registered verdicts replicated cleanly (`3/3`)** on **`3,262` intra-dive buzz pairs across `20` individuals and `226` true dives** (`23.8×` the sample size and `4×` the whales of `CETI 2024` `C4`). Frozen plan commit: `39ca833a8c` ([plan.md](../../experiments/s590z-3d-path-decomposition/plan.md)).
- **Branch / PR:** [`research/s590z-3d-path-decomposition`](https://github.com/sliday/whales2human/tree/research/s590z-3d-path-decomposition) · [#4591](https://github.com/DenisSergeevitch/whales2human/pull/4591) (`T-4591`, owner `@sliday`, with Gemini).
- **Scope:** Single-whale foraging kinematics only — zero listener or communication claim. No discovery-table or progress-bar edit. Note on frozen count: `plan.md` checked trajectory bounds on `3,263` pairs; scoring excluded `1` row with missing `median_click_rate_hz` (`skipped_bad_pred = 1`), giving **`3,262` valid pairs** (all `20` individuals, `226` dives).

## Frozen Verdicts (Evaluated Unchanged)

| Test | Frozen Verdict | Share / Key Contrast (`dive` FE, `ind_eq`, `20`-ind cluster 95% CI, `20/20` `LOIO`) |
| --- | --- | --- |
| **P1 (`depth_mechanism`)** | **`DISTANCE_DOMINATES_REPLICATED`** | **`68.1%` shorter 3-D path** (`log_path -0.000812 [-0.001246, -0.000403]`) vs **`31.9%` faster swim speed** (`log_speed +0.000380 [+0.000248, +0.000505]`). Replicates [`CETI 2024` `C4`](https://github.com/sliday/whales2human/tree/research/ceti2024-buzz-carryover-and-ramp) (`91.1%` distance / `8.9%` speed). |
| **P2 (`spacing_vs_straightness`)** | **`CLOSER_SPACING`** | **`86.6%` of `log_path` is closer straight-line 3-D chord** (`log_chord -0.000703 [-0.001149, -0.000293]`) vs `13.4%` tortuosity (`log_tort -0.000109 [-0.000210, +0.000011]`). |
| **P3 (`plat_mechanism`)** | **`PLAT_LONGER_DISTANCE`** | **`79.2%` longer 3-D path** (`log_path +0.415717 [+0.197901, +0.717152]`) vs **`20.8%` slower swim speed** (`log_speed -0.108874 [-0.164988, -0.063203]`), plus significantly **higher tortuosity** (`log_tort +0.053095 [+0.023339, +0.092629]`). |

## Exact Additive Geometric Decomposition (`n = 3,262`, `20` ind, `226` dives)

$$\beta(\log \text{next\_search}) = \beta(\log \text{path}) - \beta(\log \text{speed}) = \beta(\log \text{chord}) + \beta(\log \text{tort}) - \beta(\log \text{speed})$$

Maximum identity error across all 6 predictors: **`3.886e-16`**.

| Predictor | `log_next_search` (`R²=0.0372`) | `log_path` (`R²=0.0232`) | `log_chord` (`R²=0.0205`) | `log_tort` (`R²=0.0091`) | `log_speed` (`R²=0.0401`) |
| --- | --- | --- | --- | --- | --- |
| **`depth_m`** | **`-0.001192`** `[-0.001645, -0.000757]` | **`-0.000812`** `[-0.001246, -0.000403]` | **`-0.000703`** `[-0.001149, -0.000293]` | `-0.000109` `[-0.000210, +0.000011]` | **`+0.000380`** `[+0.000248, +0.000505]` |
| **`log1p_plat`** | **`+0.524591`** `[+0.274739, +0.870585]` | **`+0.415717`** `[+0.197901, +0.717152]` | **`+0.362622`** `[+0.159383, +0.642240]` | **`+0.053095`** `[+0.023339, +0.092629]` | **`-0.108874`** `[-0.164988, -0.063203]` |
| **`log1p_ramp`** | **`-0.150410`** `[-0.266851, -0.058611]` | **`-0.127848`** `[-0.236063, -0.042487]` | **`-0.114703`** `[-0.217031, -0.031953]` | `-0.013146` `[-0.029265, +0.001125]` | **`+0.022562`** `[+0.008283, +0.040257]` |
| `log1p_term` | `-0.106639` `[-0.324730, +0.096653]` | `-0.109330` `[-0.329068, +0.084721]` | `-0.113626` `[-0.304334, +0.057914]` | `+0.004296` `[-0.045698, +0.056112]` | `-0.002691` `[-0.029633, +0.024371]` |

Every bolded term is unanimous across all **`20/20` `LOIO` folds** (`depth_m` `log_path` `LOIO [-0.000904, -0.000728]`; `log1p_plat` `log_path` `LOIO [+0.367037, +0.515547]`; `log1p_ramp` `log_path` `LOIO [-0.156105, -0.106443]`).

- **Horizontal vs Vertical (`P4`, descriptive, `n = 3,262`):** Every geometric shift operates primarily in the **horizontal plane**:
  - `log_horiz` (`R² = 0.0218`): `depth_m -0.000709 [-0.001156, -0.000285]`, `log1p_plat +0.4204 [+0.1940, +0.7366]`, `log1p_ramp -0.1193 [-0.2374, -0.0238]`.
  - `log_abs_dz` (`R² = 0.0020`): `depth_m -0.000306 [-0.001283, +0.000746]`, `log1p_plat +0.2217 [-0.0049, +0.4502]`, `log1p_ramp -0.0806 [-0.2124, +0.0499]` — all three span zero.
- **Physical picture:** Deeper buzzes compress search via **closer horizontal patch spacing** (`68.1%`) *plus* a modest but highly reliable **swim-speed increase** (`31.9%`, unresolved at `n = 137` in `CETI 2024`). Longer `plateau` buzzes expand post-buzz search via **farther horizontal displacement** (`79.2%`), **more tortuous tracks**, and **slower swimming** (`20.8%`). Longer `ramp` buzzes shorten search (`85.0%` shorter horizontal chord, `15.0%` faster swimming). `terminal` duration remains null on all five geometric axes (its primary Dominica effect sits in immediate post-buzz silence, see [`s590z-search-interval-transfer`](https://github.com/sliday/whales2human/tree/research/s590z-search-interval-transfer)).

## Sensitivities (`7/7` Consistent)

| Variant | `n` | `depth_m` `log_path` (share) | `depth_m` `log_speed` | `log1p_plat` `log_path` (share) | `log1p_plat` `log_speed` |
| --- | --- | --- | --- | --- | --- |
| `PRIMARY` (`dive` FE, `ind_eq`) | `3,262` | `-0.000812` (`68.1%`) | `+0.000380` | `+0.4157` (`79.2%`) | `-0.1089` |
| `IND_FE` (`ind` FE, `ind_eq`) | `3,262` | `-0.000635` (`59.7%`) | `+0.000428` | `+0.3736` (`74.7%`) | `-0.1268` |
| `S_UNWEIGHTED` | `3,262` | `-0.000853` (`68.9%`) | `+0.000385` | `+0.4172` (`78.4%`) | `-0.1152` |
| `S_DIVE_EQ` | `3,262` | `-0.000916` (`71.2%`) | `+0.000371` | `+0.4527` (`78.7%`) | `-0.1227` |
| `S_CAP_600` (`ttnb <= 600 s`) | `3,256` | `-0.000797` (`67.6%`) | `+0.000382` | `+0.4175` (`79.3%`) | `-0.1088` |
| `S_NO_COMB` (excl. comeback) | `3,071` | `-0.000764` (`66.8%`) | `+0.000380` | `+0.4504` (`81.1%`) | `-0.1050` |
| `S_MOVE_CTRL` (`+ buzz kinematics`) | `3,262` | `-0.000742` (`69.9%`) | `+0.000319` | `+0.3859` (`82.9%`) | `-0.0798` |
| `S_FULL_INTERVAL` (`[i_end, i_next]`) | `3,262` | `-0.000752` (`66.3%`) | `+0.000381` | `+0.4148` (`78.7%`) | `-0.1122` |

## Sample, Source & Distributions

- **Source:** [`S590Z`](../../SOURCES.md#s590z-dominica-feeding-buzzes) — Zaffina et al. (2026), v1.0.0 (`8ae26d84773c1748a65d23e0a3a6799161f6f79e`), CC BY 4.0, Dominica Sperm Whale Project & Project CETI (`buzz_events.csv` `69c6d1d6…`, `trajectory_index.csv` `441ccdbb…`, `data/dswp/trajectories/T001.npz..T228.npz`, `T001.npz` `327df033…`; `.npz` loaded with `allow_pickle=False`; `D001..` never deanonymized).
- **Alignment:** `z_mean` vs `avg_depth_m` across `3,488` buzzes gives `med |diff| = 0.4763 m`, `p99 = 1.9366 m`, `max = 2.7896 m`.
- **Counts:** `3,686` buzzes, `3,443` raw pairs (`180` missing trajectory, `1` missing `median_click_rate_hz`, `0` bad gaps/segments), **`3,262` valid pairs** (`20` ind, `226` dives).
- **Distributions (`3,262` pairs):** `next_search_s` med `92.357` (`5.240–719.961 s`), `path_m` med `108.388` (`5.046–705.360 m`), `chord_m` med `92.460` (`3.216–510.826 m`), `tortuosity` med `1.133` (`1.007–7.992`), `speed_mps` med `1.110` (`0.629–3.102 m/s`), `horiz_m` med `78.448` (`0.703–496.337 m`), `abs_dz_m` med `34.576` (`0.002–309.439 m`), `depth_m` med `700.389` (`341.480–1,054.259 m`).

## Reproduction & Next Decisive Test

```sh
python3 -B experiments/s590z-3d-path-decomposition/test_score.py -v
python3 -B experiments/s590z-3d-path-decomposition/score.py --buzz-csv "$BUZZ_CSV" --tidx-csv "$TIDX_CSV" --traj-dir "$TRAJ_DIR" --out results.json
python3 -B experiments/s590z-3d-path-decomposition/check.py --buzz-csv "$BUZZ_CSV" --tidx-csv "$TIDX_CSV" --traj-dir "$TRAJ_DIR" --results results.json
```

Expected: `4/4 OK`, `VALID=3262 (20i/226d) MAX_ID_ERR=3.886e-16`, verdicts `P1=DISTANCE_DOMINATES_REPLICATED`, `P2=CLOSER_SPACING`, `P3=PLAT_LONGER_DISTANCE`, and zero-import verifier `CHECK 10/10 MAX ABS DIFF: 2.304e-15`. Full outputs are in [`results.json`](../../experiments/s590z-3d-path-decomposition/results.json).

**Next decisive test:** Check whether `S590Z` `plateau` duration's **tortuosity + horizontal spacing** expansion (`+0.0531` tortuosity, `+0.4204` horizontal chord) reflects **prey-layer abandonment / missed-capture switch** vs **larger-prey handling** by comparing post-buzz turning angle, depth step, and **succeeding buzz `plateau` duration** directly in an independent dead-reckoned ocean (e.g., Norway `S101B`/`S243C` heading/pitch variance or Azores `sw17_196a` `prey` echo tracks).
