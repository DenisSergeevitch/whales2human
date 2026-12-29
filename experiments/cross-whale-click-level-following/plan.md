# Pre-Registered Plan: Cross-Whale Click-Level Following (`cross-whale-click-level-following`)

- **Slug:** `cross-whale-click-level-following`
- **Branch:** `research/cross-whale-click-level-following`
- **Owner:** `@hstlx` (with Gemini)
- **Status:** Exploratory (reused `SADEON` / `S-AEON` derived tables from `T-2986`; moves no translation-progress-bar check).
- **Frozen before scoring:** This file is committed alone in Commit 1 before any outcome statistic is computed.

## 1. Scientific Question and Closest Studies

**Question.** In simultaneously hunting sperm whale pairs recorded on seafloor 4-hydrophone arrays across the Western North Atlantic (`SADEON` and `S-AEON`, via the `T-2986` tables in `experiments/whale-minutes/`), does another whale's click-level change in minute $m$ ($\Delta L_A(m) = \text{loud}_A(m) - \text{loud}_A(m-1)$, in dB above background) predict a simultaneously hunting neighbor's next-minute click-level change ($\Delta L_B(m+1) = \text{loud}_B(m+1) - \text{loud}_B(m)$) beyond the recipient's own prior click level $L_B(m)$ and prior click-level change $\Delta L_B(m)$?

**Closest studies and separation.**
- [T-4436 (`softer-when-faster`)](../../theories/current/softer-when-faster.md) examined *within-whale* click level vs. pace inside single tracks on `SADEON`/`S-AEON` (finding a small within-track slope of ~1.5 dB per halving of ICI); it did not test cross-whale click-level following.
- [T-1171](../../theories/current/side-by-side.md), [T-2930](../../theories/failed/forward-pace.md), and [T-3091](../../theories/failed/pace-change-warning.md) tested cross-whale *pace* (`interval`), not click level (`loud`).
- [T-2229](../../theories/current/unseen-turns.md), [T-4258](../../theories/failed/turn-to-hunter.md), [T-4566](../../theories/failed/resident-turn-newcomer.md), and [T-4578](../../theories/current/resident-close-newcomer.md) tested cross-whale *bearing* or *distance* changes on the same `T-2986` tables, not click level.
- [T-2814 (`heard-company`)](../../theories/failed/heard-company.md) tested beaked whale click level against companion count and left click level undecided.
- Shared encounters: This study reuses the `32` `SADEON`/`S-AEON` deployments in `experiments/whale-minutes/` (`2017–2025`), so any positive result would remain exploratory pending independent recordings or paired acoustic tags with measured source levels.

**Competing explanations.**
- **H1 (Cross-whale vocal-effort / acoustic-masking response):** When a nearby foraging whale's clicks grow louder (or softer), a listener adjusts its own click source level or vocal effort in the next minute (e.g., Lombard-like elevation or foraging arousal), reducing out-of-sample MSE on $\Delta L_B(m+1)$ beyond $B$'s own prior level and trend, and doing so more strongly for $A$'s heard past $\Delta L_A(m)$ than for $A$'s unheard future $\Delta L_A(m+2)$ or shifted/shuffled controls.
- **H0 (Strongest rival — shared environment, noise drift, and beam-turning):** Because `loud` is median received click level above background (dB), shared ambient-noise changes, propagation changes, or shared swimming course / beam orientation (`T-1976`) can move both whales' received levels together. Under H0, adding $\Delta L_A(m)$ either fails to beat $B$'s own history out-of-sample, or any apparent gain is time-symmetric (matched or beaten by $A$'s unheard future change $\Delta L_A(m+2)$) or disappears under within-date shuffles and within-track circular shifts.

## 2. Inputs, Credits, and Integrity

All inputs are local committed tables in `experiments/whale-minutes/` (`days.csv`, `recorders.csv`, `recordings/*.csv.gz`, `whales/*.csv.gz`, `minutes/*.csv.gz`, 32 deployments). Original recordings: `SADEON` (ADEON, University of New Hampshire, JASCO Applied Sciences, NOAA NCEI, `doi:10.25921/0ysj-0c90`) and `S-AEON` (AEON, UNH, JASCO, NOAA NCEI). Derived minute/whale/recording tables: `@lemonleks` (`#2986`, `tools/whale-minutes.md`) using tracking methods by `@abarsegov`. `score.py` and `check.py` compute and verify SHA-256 digests of all read input files.

## 3. Exact Eligibility and Screening Rules

Every constant and filter is fixed here before scoring:

1. **Recording screen:**
   - `fit` (from `recordings/*.csv.gz`) is finite and `fit >= 70.0`.
   - `day = recording[:8]` (UTC `YYYYMMDD`).
   - `days[(recorder, day)].kind != "other"`.
2. **Track screen (applied identically to both caller $A$ and recipient $B$, from `whales/*.csv.gz`):**
   - Exclude Virginia Canyons double-click tracks: `recorder in {"VAC2018-510", "VAC2019-510"}` AND finite `interval >= 1.4` AND finite `low >= 0.9` (per `tools/whale-minutes.md` and `#4262`).
   - Exclude uneven or machine-like tracks: if `uneven` is finite, require `0.5 <= uneven < 10.0`.
3. **Ordered pair-minute screen for $(A, B)$ at decision minute $m$ (prediction time = end of minute $m$, target = minute $m+1$):**
   - `whale_A != whale_B` in the same `(recorder, recording)`.
   - Recording covers the full target minute $m+1$: finite `seconds >= 60.0 * (m + 2)`.
   - Caller $A$ has minute rows for `m - 1` and `m`, each with integer `clicks >= 5` and finite `loud`, `bearing`, `height`.
   - Recipient $B$ has minute rows for `m - 1`, `m`, and `m + 1`, each with integer `clicks >= 5` and finite `loud`, `bearing`, `height`.
   - **3D angular separation at minute $m$:** Using the exact spherical formula from `experiments/whale-minutes/pairs.py`:
     $$\Delta\phi = ((b_B - b_A + 180) \bmod 360) - 180, \quad \theta_{AB}(m) = \arccos\!\big(\text{clip}(\sin h_A \sin h_B + \cos h_A \cos h_B \cos \Delta\phi,\,-1,\,1)\big)$$
     require $\theta_{AB}(m) \ge 15.0^\circ$ (to prevent click bleeding or track-swapping between tracks closer than $6^\circ$).
4. **Variables:**
   - Target: $y = \Delta L_B(m+1) = L_B(m+1) - L_B(m)$.
   - Own-history features (known by end of minute $m$): $L_B(m)$ and $\Delta L_B(m) = L_B(m) - L_B(m-1)$.
   - Caller cue (known by end of minute $m$): $\Delta L_A(m) = L_A(m) - L_A(m-1)$.

## 4. Models, Split, Primary Score, and Uncertainty

- **Cross-validation split:** Leave-one-calendar-date-out (LODO) grouped by UTC `day` (`YYYYMMDD`), so all recordings and overlapping deployments on the same UTC date (including `BLE2018-384` and `BLE2019-705`) stay in the same fold.
- **Models (ordinary least squares fitted strictly on training dates, evaluated on the held-out date):**
  - Baseline $M_0$: $\hat{y}^{(0)} = \alpha_0 + \beta_1 L_B(m) + \beta_2 \Delta L_B(m)$.
  - Cue model $M_1$: $\hat{y}^{(1)} = \alpha_0 + \beta_1 L_B(m) + \beta_2 \Delta L_B(m) + \beta_A \Delta L_A(m)$.
- **Primary score:**
  - For each held-out date $d$ with $n_d \ge 1$ eligible pair-minutes, compute $\text{MSE}_{0,d}$, $\text{MSE}_{1,d}$, and $G_d = \text{MSE}_{0,d} - \text{MSE}_{1,d}$ ($\text{dB}^2$).
  - Primary metric: equal-date mean MSE gain $\bar{G} = \frac{1}{D}\sum_{d=1}^D G_d$, with relative gain $\bar{G}_{\text{rel}} = 100 \times \bar{G} / \overline{\text{MSE}}_0$ (where $\overline{\text{MSE}}_0 = \frac{1}{D}\sum_{d=1}^D \text{MSE}_{0,d}$).
  - Uncertainty: 95% percentile bootstrap CI for $\bar{G}$ and $\bar{G}_{\text{rel}}$ over dates (`B = 2,000` date resamples, seed `20261229`). Also report pooled-row MSE gain, full-sample $\hat{\beta}_A$, and fraction of dates with $G_d > 0$.

## 5. Controls, Future-Cue Mirror, and Sensitivities

1. **Null 1 — Within-date shuffle (`N_PERM = 500`, seed `20261229`):** Permute $\Delta L_A(m)$ across eligible events within each calendar date (for dates with a single event, value stays unchanged), refit LODO $M_1$, and compute upper-tail $p_{\text{shuf}} = (1 + \#\{\bar{G}_{\text{perm}} \ge \bar{G}_{\text{obs}}\}) / (1 + N_{\text{PERM}})$.
2. **Null 2 — Within-track circular minute-shift (`N_PERM = 500`, seed `20261229`):** For each caller track with $\ge 3$ active minutes (`clicks >= 5`, finite `loud`), circularly shift its `loud` values by a random non-zero offset $k \in \{1, \dots, L-1\}$ (recomputing $\Delta L_A(m)$ on the shifted series), refit LODO $M_1$, and compute upper-tail $p_{\text{circ}} = (1 + \#\{\bar{G}_{\text{circ}} \ge \bar{G}_{\text{obs}}\}) / (1 + N_{\text{PERM}})$.
3. **Unheard future-cue mirror (time-reversal placebo):** On the matched subset where caller $A$ also has valid minutes $m+1$ and $m+2$ (`clicks >= 5`, finite `loud`) and `seconds >= 60.0 * (m + 3)`, compare LODO equal-date MSE gain using heard past $\Delta L_A(m)$ versus unheard future $\Delta L_A(m+2) = L_A(m+2) - L_A(m+1)$ on the exact same events.
4. **Sensitivities:**
   - **S1 (`sperm` days only):** Restrict to `days[(recorder, day)].kind == "sperm"`.
   - **S2 (No Blake Escarpment):** Exclude `BLE2017-501`, `BLE2018-384`, `BLE2018-508`, `BLE2019-705`.
   - **S3 (Drop largest date):** Exclude the single calendar date with the most scored pair-minutes.
   - **S4 (Leave-one-site-out CV):** Group folds by geographic `place` from `recorders.csv`.
   - **S5 (Angular separation strata):** Score separately for `15.0 <= angle < 45.0` vs. `angle >= 45.0`, plus the subset with measured 3D distance `metres` (both whales have finite `depth` and `range` at minute $m$).
   - **S6 (Pace + noise control):** On rows with finite recipient `interval_B(m)` and recording `noise`, include both in $M_0$ and $M_1$.

## 6. What Could This Study Detect?

Before interpreting a null result, we calibrate detection power and false-alarm rate directly on the real dataset's own covariance and date-cluster structure using `N_SIM = 100` planted-signal simulations (seed `20261229`). In each draw, we first break any real coupling by applying a random within-track circular minute-shift to caller $A$'s `loud` series (so true $\beta_A = 0$ while preserving all marginal distributions, track autocorrelations, and date clusters), then plant a known linear response:
$$\Delta L_B^{\text{sim}}(m+1) = \Delta L_B(m+1) + \beta_{\text{plant}} \cdot \Delta L_A^{\text{shift}}(m)$$
for $\beta_{\text{plant}} \in \{0.00, 0.05, 0.10, 0.15\}$ (e.g., $\beta = 0.10$ means a 10 dB surge by neighbor $A$ produces a 1.0 dB next-minute shift by $B$, which is modest relative to the ~3 dB within-track SD noted in `T-4436`). On every draw we run the full LODO fit and test whether relative equal-date MSE gain $\ge +0.50\%$ with 95% date-bootstrap CI lower bound $> 0$ (using 200 inner date-bootstrap resamples per draw). We report the exact false-alarm rate at $\beta = 0.00$, detection rates at $\beta \in \{0.05, 0.10, 0.15\}$, and any singular/failed draws (none expected).

## 7. Pre-Registered Decision Rule

- **Support floor:** `>= 100` scored pair-minutes, `>= 15` calendar dates, and `>= 4` recorders. Missing this floor yields `INCONCLUSIVE`.
- **Minimum useful effect:** Relative equal-date LODO MSE gain $\bar{G}_{\text{rel}} \ge +0.50\%$.
- **`SUPPORTED` (exploratory):** Support floor met AND $\bar{G}_{\text{rel}} \ge +0.50\%$ AND 95% date-bootstrap CI lower bound $> 0$ AND $p_{\text{shuf}} < 0.05$ AND $p_{\text{circ}} < 0.05$ AND heard past $\Delta L_A(m)$ strictly beats unheard future $\Delta L_A(m+2)$ on the matched mirror subset AND positive gain persists under S1, S2, and S3.
- **`NOT_SUPPORTED`:** Support floor met AND (primary gain fails the `SUPPORTED` criteria above) AND planted-signal power at $\beta = 0.10$ is $\ge 80\%$ (if power at $\beta = 0.10$ is $< 80\%$, label `INCONCLUSIVE`).

## 8. Repeatability and Independent Verification

Commands from repository root (Python 3.11+, standard library only):
```sh
python3 -I experiments/cross-whale-click-level-following/score.py
python3 -I experiments/cross-whale-click-level-following/check.py
```
`check.py` is a standalone stdlib-only re-implementation that reads `experiments/whale-minutes/` directly without importing `score.py`, verifies all input SHA-256 digests, recomputes all counts, LODO metrics, sensitivities, and independent-seed controls/power checks, and exits non-zero on any discrepancy exceeding `1e-10`.
