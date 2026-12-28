# Pre-registered Plan — DSWP 2014–18 3-D Inter-Buzz Path, Chord, Tortuosity & Speed Decomposition (`S590Z`)

- **Status:** Frozen before writing or running scoring code (`2026-12-28`).
- **Branch:** `research/s590z-3d-path-decomposition` (owner `@sliday`, with Gemini).
- **Closest prior results & shared encounters:** Direct **`23.8×`-larger** replication and extension of the descriptive `C4` 3-D path decomposition discovered in [`research/ceti2024-buzz-carryover-and-ramp`](https://github.com/sliday/whales2human/tree/research/ceti2024-buzz-carryover-and-ramp) (`CETI 2024`, `n = 137`, `5` units: `depth_mean_m` acted `91.1%` via shorter `log_path` `-0.00285` vs `8.9%` `log_implied_speed` `+0.00028`; `log1p_post_ramp` acted `86.0%` via longer `log_path` `+0.3849`). Uses the **independent 2014–2018 DSWP `S590Z` cohort** (`0/336` overlap with `CETI 2024`): **`3,263` intra-dive pairs across `20` individuals and `226` true dives**, with separate **`ramp`**, **`plateau`**, and **`terminal`** durations plus full `25 Hz` 3-D trajectories (`trajectories/T001.npz..T228.npz`). Extends [`research/s590z-search-interval-transfer`](https://github.com/sliday/whales2human/tree/research/s590z-search-interval-transfer) on the same DSWP individuals (different outcomes: 3-D geometry rather than timing only).

## 1. Exact Additive Decomposition

For every consecutive intra-dive buzz pair `(k, k+1)` inside dive trajectory `T*.npz` (`fs = 25 Hz`, `i_reg = round((buzz_end_s + post_buzz_pause_s) * fs)`, `i_next = round(next_buzz_start_s * fs)`):
- `next_search_s = next_buzz_start_s - (buzz_end_s + post_buzz_pause_s)` (strictly `> 0`)
- `path_m = sum_t ||xyz_m[t+1] - xyz_m[t]||_2` over `t in [i_reg, i_next - 1]` (actual 3-D arc length swum)
- `chord_m = ||xyz_m[i_next] - xyz_m[i_reg]||_2` (straight-line 3-D displacement between resumption and next buzz)
- `tortuosity = path_m / chord_m` (`>= 1.0`; `log_tort = log_path - log_chord`)
- `implied_speed_mps = path_m / next_search_s` (`log_speed = log_path - log_next_search`)

Exact additive identity for any linear OLS/FE regression slope `β`:
$$\beta(\log \text{next\_search}) = \beta(\log \text{path}) - \beta(\log \text{speed}) = \beta(\log \text{chord}) + \beta(\log \text{tort}) - \beta(\log \text{speed})$$

(Also decomposed descriptively on the **full `pause + search`** interval from `i_end = round(buzz_end_s * fs)` to `i_next` as sensitivity `S_FULL_INTERVAL`.)

## 2. Discriminating Hypotheses

| Test | Prediction under Patch-Spacing (`H_DISTANCE`) | Rival / Failure |
| --- | --- | --- |
| **P1 (`DEPTH_MECHANISM`, PRIMARY):** Replicate `CETI 2024` `C4` on `depth_m` (`dive` FE, `ind_eq`, `20`-ind cluster bootstrap). Compare `β(log_path)` vs `-β(log_speed)` relative to `β(log_next_search)`. | `β(log_path)` CI upper `< 0` AND distance share `β(log_path) / β(log_next_search) > 0.50` (`DISTANCE_DOMINATES_REPLICATED`). | `-β(log_speed)` CI upper `< 0` with speed share `> 0.50` (`SPEED_DOMINATES`); else `MIXED_OR_NULL`. |
| **P2 (`SPACING_VS_STRAIGHTNESS`):** Split `β(depth_m → log_path)` into `log_chord` (closer patch spacing) vs `log_tort` (straighter swimming). | `β(log_chord)` CI upper `< 0` and `|log_chord| > |log_tort|` (`CLOSER_SPACING`). | `β(log_tort)` CI upper `< 0` and `|log_tort| > |log_chord|` (`STRAIGHTER_PATH`); else `SPACING_MIXED_OR_NULL`. |
| **P3 (`PLAT_MECHANISM`):** Explain why `log1p_plat` strongly lengthens `log_next_search` (`+0.4927` in `s590z-search-interval-transfer`). | `β(log1p_plat → log_path)` CI lower `> 0` and share `> 0.50` (`PLAT_LONGER_DISTANCE`). | Driven by slower speed (`-β(log_speed)` share `> 0.50`, `PLAT_SLOWER_SPEED`); else `PLAT_MIXED_OR_NULL`. |
| **P4 (`RAMP_TERM_GEOMETRY`, descriptive):** Report `log1p_ramp` and `log1p_term` across all five targets (`log_next_search`, `log_path`, `log_chord`, `log_tort`, `log_speed`) plus **horizontal vs vertical displacement** (`log_horiz`, `log_abs_dz`). | Descriptive check of whether `ramp` (`-0.1335` on search) compresses horizontal/3-D distance or speeds swimming. | Descriptive only. |

**Hard boundaries:** Never deanonymize `S590Z` `D001..` deployment IDs. Always load `.npz` with `allow_pickle=False`. Never load `.RData`. Single-whale foraging kinematics only; zero listener/communication claim; no discovery-table or progress-bar edit.

## 3. Pinned Data Sources (Zero Outcomes Examined)

- [`S590Z`](../../SOURCES.md#s590z-dominica-feeding-buzzes) — Zaffina et al. (2026), v1.0.0 (`8ae26d84773c1748a65d23e0a3a6799161f6f79e`), CC BY 4.0, Dominica Sperm Whale Project & Project CETI:
  - `buzz_events.csv` — SHA-256 `69c6d1d6d615d947f16f199446d461ea818a8e12ec5cb0d04243f8f450e9bf2a` (`3,686` rows, `20` individuals, `243` dives).
  - `trajectory_index.csv` — SHA-256 `441ccdbbab0d4a366d9880d16ede9486b8e693c8eaf6204dc189c78e42bb81c6` (`228` dives, `15,836,951` samples at `25 Hz`).
  - `data/dswp/trajectories/T001.npz..T228.npz` (pinned commit `8ae26d84773c1748a65d23e0a3a6799161f6f79e`, `T001.npz` SHA-256 `327df03345db029cf11ace7fdbbb745056be128f96613ee158380bb6630eb75e`).
- Non-outcome alignment verified before freezing:
  - `z_mean` (`xyz_m[s0:e0, 2]`) vs `buzz_events.csv` `avg_depth_m`: `n = 3,488`, `med |diff| = 0.4763 m`, `p99 = 1.9366 m`, `max = 2.7896 m`.
  - **`3,263 / 3,263` valid pairs** across **`20` individuals** and **`226` true dives** (`0` NaN segments, `0` zero path lengths, `0` zero chords).

## 4. Exact Specification, Weighting & Uncertainty

- **Design matrix (`X_COLS` — identical to `s590z-search-interval-transfer`):**
  `[log1p_ramp, log1p_plat, log1p_term, depth_m, log_mrate, log_xrate]`.
- **Primary model:** Within-`dive_id` fixed effects (`226` dives, `3,263` pairs), **equal weight per `individual_id` (`ind_eq`)**.
- **Uncertainty:** `2,000`-draw **`individual_id`-cluster bootstrap** (seed `20261228`, keeping each `(draw_copy, dive_id)` as a distinct synthetic FE group!) plus `20`-fold leave-one-individual-out (`LOIO`).

## 5. Sensitivities

- `IND_FE`: within-`individual_id` FE (`20` groups, `ind_eq`).
- `S_UNWEIGHTED`: `dive` FE, unweighted (`w = 1`).
- `S_DIVE_EQ`: `dive` FE, equal weight per `dive_id`.
- `S_CAP_600`: restrict to `next_search_s + pause_s <= 600 s`.
- `S_NO_COMB`: exclude `comeback_buzz == True` and `reference_comeback == True`.
- `S_FULL_INTERVAL`: compute `path_m`, `chord_m`, `tort`, `speed` over `[i_end, i_next]` (including post-buzz pause).
- `S_MOVE_CTRL`: add `[avg_speed_3d_m_s, avg_vertical_speed_m_s, avg_roll_speed_deg_s]` (buzz-window kinematics).

## 6. Verification

- `test_score.py`: 4 synthetic unit tests (exact 3-D arc length, chord, tortuosity, speed & additive identities; `P1` `DISTANCE_DOMINATES_REPLICATED` verdict; `P2` `CLOSER_SPACING` & `P3` `PLAT_LONGER_DISTANCE` verdicts; `S_FULL_INTERVAL` vs `search` index handling).
- `check.py`: zero-import verifier independently loading `buzz_events.csv`, `trajectory_index.csv`, and all `226` `.npz` files (`allow_pickle=False`) and verifying `10` headline quantities to `MAX ABS DIFF < 1e-12`.
