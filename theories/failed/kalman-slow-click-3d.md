# Do hunting sperm whales change 3D elevation or turn within 30 s after a male slow click? Tested with disposable causal micro-Kalman filters on `S-AEONL` (`2022+2024`)

**Short answer: `NOT_HELD` on both co-primary hypotheses.** Across `895/895` (`0` failed) frozen `125 s` 4-channel slices of `S-AEONL` (`2022` `AMAR511` + `2024` `AMAR370`, `647` strictly causal pre-onset listener streams, `265` active, `259` prompt across `44` ISO weeks), neither vertical elevation velocity (**`Q1`**: `+0.1114°/min`, `97.5%` Bonferroni CI `[-0.5365, +0.6563]`, `p = 0.6588`) nor prompt 30-second horizontal turning toward the caller (**`Q2`**: `+0.1632`, `97.5%` Bonferroni CI `[-0.0119, +0.3745]`, `p = 0.0410`, **`2022: +0.3091`** vs **`2024: -0.0341`**) met the pre-registered hold gates.

- **Track / PR:** `T-5054` · @kirill-developer · [#5054](https://github.com/DenisSergeevitch/whales2human/pull/5054) (scripted execution and independent verification with Antigravity).
- **Frozen Commit 1 (before reading any `2022`/`2024` audio):** [plan.md](../../experiments/kalman-slow-click-3d/plan.md) (`4d378c0ab3`) · [manifest.csv](../../experiments/kalman-slow-click-3d/manifest.csv) (`SHA-256 = b2f546e3...`, `493 BOUT + 402 CTRL`, `55` ISO weeks, zero `listeners.csv` peeking).
- **Artifacts & replay:** [experiments/kalman-slow-click-3d/README.md](../../experiments/kalman-slow-click-3d/README.md) · [results.txt](../../experiments/kalman-slow-click-3d/results.txt) · [summary.json](../../experiments/kalman-slow-click-3d/summary.json) · [tracks.csv](../../experiments/kalman-slow-click-3d/tracks.csv) · [recount.py](../../experiments/kalman-slow-click-3d/recount.py) · [recount.txt](../../experiments/kalman-slow-click-3d/recount.txt).
- **Sources:** [S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks) & [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings) (University of New Hampshire, JASCO Applied Sciences, NOAA NCEI, pinned tables from [T-2038](../../discoveries/slow-click-listeners.md)).
- **Progress bar:** No change (`assets/progress.json` and `README.md` untouched). `LISTENER` remains `0/4`.

## Closest results & why this test differed

- **[T-2038](../../discoveries/slow-click-listeners.md)** (`@abarsegov`) found no activity drop (`-1.0 pp`), no second slow-clicker reply (`-1.2 pp`), and no whole-track azimuth drift (`0.00`, `[-0.13, +0.13]`) on `S-AEONL`, explicitly leaving post-click turns open and omitting 3D elevation.
- **[T-3626](../current/steering-onset.md)** (`@Serouce`) and open **#2570** (`@karasunokami`) relied on coarse 60-second binned azimuth windows, losing ~90% of listeners to onset straddling (`31` / `73` strict before/after pairs).
- **What this test added (`TRIZ P26 + P27 + P34`):**
  1. **First 3D elevation (`[el, v_el]`) test on `S-AEONL`** — free vertical-motion copy from the existing 4-ch click TDOAs (`array.json`), `3.2×` quieter than azimuth in quarantined `2023` DEV (`SD(v_el) = 1.64°/min` vs `SD(v_az) = 5.21°/min`).
  2. **Disposable, strictly causal micro-Kalman trackers** discovered from raw pre-onset 3D clicks only (`[t_anchor - 55.0, t_anchor - 0.5]`, `0.15 s` multipath collapse, modal elevation anchoring, auto self-destruct on gaps `> 20.0 s`, zero backward smoothing, zero `listeners.csv` peeking).
  3. **Quadratic dive-curvature cancellation:** comparing `BOUT` against strictly disjoint within-recording bout-free `CTRL` windows cancels concave dive-bottom curvature identically (`test_known.py` Test 2: naive 1-sample `+1.301°/m` → `BOUT − CTRL` bias `+0.0001°/m`).

## Pre-registered co-primary verdicts (Bonferroni `α = 0.025` each, `4,000` ISO-week bootstrap resamples)

| Gate | Hypothesis | `BOUT` (`n`, mean) | `CTRL` (`n`, mean) | Diff (`BOUT − CTRL`) | `97.5%` Bonf. CI | Two-sided `p` | `2022` / `2024` | Verdict |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| **`Q1`** | 3D elevation shift `Δv_el_kf` (`°/min`) | `136` (`+0.2796`) | `129` (`+0.1683`) | **`+0.1114`** | `[-0.5365, +0.6563]` | `0.6588` | `-0.1272` / `+0.4150` | **`NOT_HELD`** |
| **`Q2`** | Prompt 30-s az innovation `Z_pr30` | `133` (`+0.1092`) | `126` (`-0.0541`) | **`+0.1632`** | `[-0.0119, +0.3745]` | `0.0410` | `+0.3091` / `-0.0341` | **`NOT_HELD`** |

Both supply gates passed (`>= 120` `BOUT`, `>= 100` `CTRL`, `>= 25` ISO weeks; `44` / `43` weeks achieved).

### Why `BOUT − CTRL` mattered on `Q1`
A naive 1-sample test of `BOUT` elevation shift (`+0.2796°/min`) against `0` would have cleared our `0.25°/min` magnitude floor — **but the bout-free `CTRL` windows show `+0.1683°/min`** (`2022: +0.2096`, `2024: +0.1072`) purely from natural foraging dive-bottom curvature. Subtracting `CTRL` leaves `+0.1114°/min` (equal-week `+0.0258°/min`), with opposite signs across seasons (`2022: -0.1272`, `2024: +0.4150`).

### Why `Q2` is an honest near-miss (`NOT_HELD`, NOT a discovery)
Although `Q2` reached `p = 0.0410` (independent stdlib recount `p = 0.0395`), it fails **all three** robustness checks:
1. **Bonferroni gate:** `97.5%` CI `[-0.0119, +0.3745]` includes `0` (`p = 0.0410 > 0.025`).
2. **Cross-season failure:** Entirely carried by `2022` (`+0.3091`, where `CTRL = -0.1321` accounts for nearly half the gap); **`2024` is flat/negative (`-0.0341`, `nB=60`, `nC=51`)**.
3. **Proximity failure (`S3`):** Close listeners (`15°–60°`) — where any acoustic steering cue should be strongest — give **`-0.0132` (`p = 0.8486`)**.
4. **Week leverage (post-hoc):** Dropping just `2022-W28` (`+1.534`, `5` `BOUT` / `6` `CTRL`) cuts the contrast by a third (`+0.1632 → +0.1046`).

## Secondary exploratory metrics (no hold vote)

| Metric | Contrast (`BOUT − CTRL`) | `p` | Note |
| --- | ---: | ---: | --- |
| `S1` `dV_el_ol` (open-loop, `°/min`) | `+0.4024` | `0.3038` | Noisier than `dV_el_kf` |
| `S1` `dV_az_ol` (open-loop, `°/min`) | `+1.0528` | — | High natural azimuth variance |
| `S1` `dV_az_kf` (closed-loop, `°/min`) | `+0.5883` | — | Inconclusive |
| `S2` post-onset silence rate | `+0.0458` | `0.2249` | `BOUT 61.1%` (`214/350`) vs `CTRL 56.6%` (`168/297`) |
| `S2` P34 self-destruct rate | `+0.0326` | `0.3988` | `BOUT 44.0%` (`154/350`) vs `CTRL 40.7%` (`121/297`) |
| `S3` `Q1` clear bouts (`scatter < 0.05, n >= 7`) | `+0.3336` | `0.4648` | Wide CI |
| `S3` `Q2` close listeners (`15°–60°`) | `-0.0132` | `0.8486` | Null near caller |

## Post-hoc diagnostics & held-out vs `2023` DEV calibration

- **Baseline balance:** `BOUT` `v_pre_el = -0.200°/min`, `v_pre_az = -0.237°/min` vs `CTRL` `v_pre_el = -0.120°/min`, `v_pre_az = -0.294°/min`; `med_npost = 33` (`BOUT`) vs `40` (`CTRL`); `114` `BOUT` and `110` `CTRL` active recordings (`51` recordings contribute both).
- **Equal-week means:** `Q1 = +0.0258°/min`, `Q2 = +0.1422`.
- **Leave-one-week-out range:** `Q1` `[+0.0283 (drop 2024-W24), +0.2165 (drop 2022-W38)]`; `Q2` `[+0.1046 (drop 2022-W28), +0.1897 (drop 2024-W33)]`.
- **Empirical spread higher than `2023` DEV:** Held-out `dV_el_kf` SD was `2.55°/min` (`BOUT`) / `2.24°/min` (`CTRL`) vs `1.59°/min` in the `25`-date `2023` DEV pilot; `Z_pr30` SD matched (`0.56` / `0.51` vs `0.59`).
- **What is excluded:** Sustained net vertical climb or dive reactions outside **`[-0.54, +0.66]°/min`** (`97.5%` CI) across foraging neighbors within `55 s` of slow-click onset, and large prompt 30-s horizontal turns toward the caller (`> +0.37` innovation units).

## Limits & what would move this forward

1. **No range or hearing confirmation:** As in `T-2038`, single-site seafloor landers measure angular bearing and elevation only — not whale range, 3D heading, or whether the neighbor heard the bout.
2. **High silence/self-destruct rate (~59%):** Consistent with `2023` DEV, roughly half of causal pre-onset streams drop silent or hit a `> 20 s` gap within `55 s` of `t_anchor`, trimming `647` pre-onset streams to `265` active tracks.
3. **One population & reused archive:** `2022` and `2024` Northeast Channel recordings are reused from `T-2038` (though `listeners.csv` and raw audio were untouched for `Q1`/`Q2` prior to `4d378c0ab3`). Resolving subtler (`< 0.5°/min`) vertical or prompt horizontal reactions requires **synchronized multi-tag or multi-array deployments** with known range, heading, and caller identity.

## Verification

- `python3 experiments/kalman-slow-click-3d/score.py --verify-pins`: **`ALL PINS VERIFIED`**
- `python3 experiments/kalman-slow-click-3d/test_known.py`: **`ALL 5 SYNTHETIC TESTS PASS in 24.60s`**
- `python3 -I experiments/kalman-slow-click-3d/recount.py`: **`ALL CHECKS PASS (122 independent checks verified)`**
  - `Q1_dv_el_kf`: `diff = +0.111361`, recount `97.5%` CI `[-0.5527, +0.6575]` (`p = 0.6868`) vs summary `[-0.5365, +0.6563]` (`p = 0.6588`).
  - `Q2_z_pr30`: `diff = +0.163227`, recount `97.5%` CI `[-0.0093, +0.3828]` (`p = 0.0395`) vs summary `[-0.0119, +0.3745]` (`p = 0.0410`).
