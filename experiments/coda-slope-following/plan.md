# Pre-registered Plan: Cross-Whale Within-Coda Tempo-Slope Following (`coda-slope-following`)

- **Track / Finding ID:** `[NEW]` (`coda-slope-following`)
- **Accountable owner:** `@hstlx`
- **Status:** Pre-registered before inspecting outcomes on `S01` or `S05`
- **Closest prior results & shared encounters:**
  - PR `#950` (`cross-whale-rubato`, `@hstlx`) tested overall coda duration / rubato following on `S19A` (reused 2014–2016 Dominica dates).
  - PR `#4949` (`s19a-closing-decel-latency`, `@hstlx`) and PR `#4979` (`s19a-closing-decel-onset-lead`, `@hstlx`) tested whether caller closing deceleration (`rho_end_A`) predicts listener response latency on `S19A`.
  - PR `#4982` (`coda-dispersion-following`, `@hstlx`) tested whether caller unsigned within-coda rhythmic dispersion `V(c) = sd(ln ICI)` predicts listener next-coda dispersion change `V(T) - V(P)` on `S01` (7 development dates) and `S05` (birth encounter).
  - This study shares the `S01` (7 development dates, plus 6 retrospective spent dates) and `S05` (`2023-07-08` birth encounter) recordings documented in `tools/encounters.csv`. Because all `S01` and `S05` dates are reused, this study cannot advance the translation progress bar (`held`/`transferred` require untouched encounters); it tests a mathematically orthogonal acoustic dimension—**signed, scale-invariant internal tempo slope** (accelerando vs. ritardando)—that neither duration/rubato (`#950`) nor unsigned dispersion (`#4982`) captures.

## 1. Scientific Question & Acoustic Distinction

Does another sperm whale's **signed within-coda tempo slope** $S(A)$—measuring whether its clicks accelerate ($S < 0$) or decelerate ($S > 0$) across the coda—predict the direction and magnitude of a listener's next-coda tempo-slope change $\Delta S_B = S(T) - S(P)$, beyond the listener's own prior slope $S(P)$ and shared bout state?

For any coda $c$ with $n \ge 4$ clicks ($m = n - 1 \ge 3$ strictly positive inter-click intervals $\text{ICI}_1, \dots, \text{ICI}_m > 0$), define the normalized interval index $u_k = \frac{2(k - 1)}{m - 1} - 1 \in [-1, +1]$ for $k = 1, \dots, m$, and the **scale-invariant log-ICI linear slope**:

$$S(c) = \frac{\sum_{k=1}^{m} u_k \, \ln(\text{ICI}_k)}{\sum_{k=1}^{m} u_k^2}.$$

- **Exact scale invariance:** Multiplying all $\text{ICI}_k$ by any $\alpha > 0$ shifts every $\ln(\text{ICI}_k)$ by $\ln \alpha$. Because $\sum_{k=1}^m u_k = 0$, $S(c)$ is identically unchanged, making it strictly orthogonal to overall tempo/rubato.
- **Directional sign:** Unlike unsigned dispersion $\text{sd}(\ln \text{ICI})$, $S(c)$ separates accelerating codas ($S(c) < 0$, e.g. `1+1+3`) from decelerating codas ($S(c) > 0$, e.g. `4+1` or closing-deceleration codas).

## 2. Inputs, Scope, Eligibility & Exact Rules

All input files are verified by SHA-256 against `experiments/inputs.sha256` before scoring:
1. **`S01/sperm-whale-dialogues.csv`** (Sharma et al. 2024 / DSWP; SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`):
   - **Primary LODO development split (7 dates, exact `experiments/closing.py` mapping):**
     - `2014-04-16`: `sw106a`, `sw106b`
     - `2014-04-24`: `sw114a`, `sw114b`
     - `2014-04-29`: `sw119a`, `sw119b`
     - `2015-03-02`: `sw061b`
     - `2015-03-19`: `sw078a`, `sw078b`, `sw078c`
     - `2015-03-26`: `sw085a`
     - `2015-03-31`: `sw090a`, `sw090b`
   - **Retrospective spent `S01` transfer split (6 later dates from `tools/encounters.csv`):**
     - `2015-04-01`: `sw091a`, `sw091b`
     - `2015-04-07`: `sw097a`
     - `2015-04-10`: `sw100a`, `sw100b`
     - `2016-04-24`: `sw115b`
     - `2016-05-12`: `sw133a`, `sw133b`
     - `2016-05-13`: `sw134a`
   - Columns used: `REC` (tag = `REC[:6]`), `Whale` (caller label), `TsTo` (onset in seconds), `nClicks`, `ICI1`..`ICI{nClicks-1}`.
   - Row validity: `nClicks >= 2` and all `ICI1..ICI{nClicks-1} > 0`.
   - Cross-tag duplicate screen (copied from `experiments/closing.py`): within each `(date, nClicks)`, in CSV row order, drop a coda if a different tag on the same date already logged a coda with `max_k |ICI_k - ICI'_k| < 0.002` s.
2. **`S05/Haifa_annotations.csv`** (Gubnitsky et al. / CETI 2023 birth encounter; SHA-256 `a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7`):
   - **Retrospective independent-encounter transfer split:** 17 recordings on `2023-07-08`.
   - Columns used: `Recording`, `SegmentWhale`, `TfS`, `ICI1`..`ICI39` (strip trailing zeros; keep rows with `len(gaps) >= 1` and all remaining `gaps > 0`).
   - **Label caveat:** Per `#159`, `S05` `SegmentWhale` is reproducible from overlap order alone and does not establish persistent caller identity; `S05` is therefore an auxiliary cross-encounter check, not proof of identified-listener following.

### Event Selection & Prediction Time

Within each recording (`REC` in `S01`, `Recording` in `S05`), sort surviving codas by `(onset, csv_row_index)` with `end = onset + sum(gaps)`. For each target coda $T$ with $n(T) \ge 4$ clicks (label $B$):
- **Prior own coda $P$:** most recent earlier coda in the same recording with `label == B`, `end(P) < start(T)`, `start(T) - end(P) <= 30.0` s, and `n(P) >= 4`. If none exists, abstain.
- **Strictly-prior other-label cue $A$:** most recent coda in the same recording with `label != B`, `start(A) > start(P)`, `end(A) < start(T)` (all clicks of $A$ complete before $T$ starts), `start(T) - end(A) <= 10.0` s, and `n(A) >= 4`. If none exists, abstain.
- **Prediction time:** $\text{start}(T)$, using only $S(P)$ and $S(A)$ (both completed strictly before $\text{start}(T)$).
- **Target outcome:** $y = S(T) - S(P)$.
- **Predictor:** $d = S(A) - S(P)$.

## 3. Models, Controls & Strongest Competing Explanations

- **Baseline model (own history / mean reversion only):** $\hat{y}_0 = \alpha_0 + \beta_0 S(P)$.
- **Full model (own history + caller slope contrast):** $\hat{y}_1 = \alpha_1 + \beta_1 S(P) + \gamma (S(A) - S(P))$, fitted by OLS on training dates only (leave-one-date-out, LODO, across the 7 `S01` development dates).
- **Primary score:** Out-of-sample LODO MSE reduction $\Delta\text{MSE} = \text{MSE}_{\text{base}} - \text{MSE}_{\text{full}}$ and relative gain $\text{RelGain} = 100 \times \Delta\text{MSE} / \text{MSE}_{\text{base}}\%$.
- **Strongest competing explanations & controls:**
  1. **Mean reversion:** Controlled directly by $S(P)$ in both models.
  2. **Within-recording cue shuffle null (`2,000` draws, `seed = 20261229`):** Permute $S(A)$ across eligible events within each `REC` (preserving exact recording-level slope distribution) and re-run full LODO OLS. One-sided $p = (1 + \#\{\Delta\text{MSE}_{\text{null}} \ge \Delta\text{MSE}_{\text{obs}}\}) / (2000 + 1)$.
  3. **Within-recording circular rotation null (`2,000` draws, `seed = 20261230`):** Apply random non-zero circular shift to $S(A)$ within each `REC` having $\ge 2$ eligible events (preserving local temporal autocorrelation) and re-run full LODO OLS.
  4. **Unheard future-cue mirror placebo:** On the subset of eligible events that also have an earliest strictly-later other-label coda $A_{\text{next}}$ in the same `REC` with `start(A_next) > end(T)`, `start(A_next) - end(T) <= 10.0` s, and `n(A_next) >= 4`, compare LODO $\Delta\text{MSE}$ using heard past $S(A)$ vs. unheard future $S(A_{\text{next}})$. Shared bout state predicts symmetric gain; causal listening requires heard past $>$ unheard future.
  5. **Click-count confounding controls:** (a) Add $\ln(n(P))$ and $\ln(n(A))$ to both Baseline and Full models in LODO; (b) restrict to same-click-count returns $n(T) = n(P)$.
  6. **Dominant-date sensitivity:** Report per-date $\Delta\text{MSE}$ and re-score LODO after removing the single largest date (`2015-03-02`).
  7. **Frozen transfer:** Fit $(\hat{\alpha}_0, \hat{\beta}_0)$ and $(\hat{\alpha}_1, \hat{\beta}_1, \hat{\gamma})$ once on all 7 `S01` development dates, then evaluate unchanged on (a) the 6 later spent `S01` dates and (b) `S05` (17 recordings).

## 4. Decision Rule

Support (`SUPPORTED_DEV_TRANSFER`) requires **all five** gates simultaneously:
1. `S01` 7-date LODO $\text{RelGain} \ge +2.0\%$ with mean LODO $\bar{\gamma} > 0$;
2. Positive $\Delta\text{MSE} > 0$ on at least `5/7` development dates AND positive LODO $\text{RelGain} > 0$ without the largest date (`2015-03-02`);
3. Both within-recording shuffle $p < 0.05$ and circular-rotation $p < 0.05$;
4. On the paired past/future mirror subset, $\Delta\text{MSE}_{\text{past}} > \Delta\text{MSE}_{\text{future}}$;
5. Frozen `S01`-trained rule achieves $\text{RelGain} > 0$ on both transfer sets (`S01` 6 later spent dates and `S05`).

If any gate fails while planted-signal calibration shows $\ge 80\%$ detection power at $k = 0.30$ (or explicitly quantifies the minimum detectable $k$), the verdict is `NOT_SUPPORTED` (or `INCONCLUSIVE` if underpowered across all tested $k \le 0.40$).

## 5. What Could This Study Detect?

Before interpreting a null result, we calibrate detection power directly on the exact `S01` 7-date eligible event table (`500` Monte Carlo draws, `seed = 20261231`, no held-out outcomes touched). In each draw, we shuffle real $S(A)$ within `REC` to form a null cue $S^*(A)$ and generate synthetic outcomes $y_{\text{syn}} = \hat{y}_0 + e^* + k (S^*(A) - S(P))$ where $e^*$ are within-date resampled baseline residuals and $k \in \{0.00, 0.10, 0.20, 0.30, 0.40\}$ is the planted listener following weight. Every draw runs the full LODO OLS, date-majority check, dominant-date exclusion, and gate check. We report the empirical false-alarm rate at $k = 0.00$, detection power at each $k$, and power after dropping the dominant date (`2015-03-02`). This bounds the smallest following strength $k$ that a null result on these 7 dates can reliably exclude.

## 6. Verification Command

```sh
python3 -I experiments/coda-slope-following/score.py \
  --s01 /path/to/S01/sperm-whale-dialogues.csv \
  --s05 /path/to/S05/Haifa_annotations.csv
python3 -I experiments/coda-slope-following/check.py \
  --s01 /path/to/S01/sperm-whale-dialogues.csv \
  --s05 /path/to/S05/Haifa_annotations.csv \
  --results experiments/coda-slope-following/results.json
```
