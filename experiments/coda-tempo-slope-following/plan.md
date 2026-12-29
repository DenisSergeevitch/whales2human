# Pre-Registered Plan: Cross-Whale Within-Coda Tempo-Contour Slope Following

- **Track / Slug:** `[NEW]` · `coda-tempo-slope-following`
- **Owner:** `@hstlx`
- **Date frozen:** 2026-12-29 (before inspecting any cross-whale slope outcomes)
- **Status:** Pre-registered (frozen prior to scoring)

## 1. Scientific Question & Competing Explanations

**Question.** When sperm whale $B$ (the listener) has just produced a coda $P$ and another whale $A \neq B$ completes an intervening coda $O$ before $B$ begins its next coda $T$, does the **scale-invariant directional tempo-contour slope** $S(O)$ of $A$'s coda predict the direction and magnitude of $B$'s next-coda slope change $\Delta S = S(T) - S(P)$ beyond $B$'s own prior slope $S(P)$ and local baseline?

**Acoustic distinction.** For any coda $c$ with $n \ge 4$ clicks ($m = n - 1 \ge 3$ strictly positive inter-click intervals $\text{ICI}_1, \dots, \text{ICI}_m$), define normalized interval position $x_k = \frac{k - 1}{m - 1} \in [0, 1]$ ($k = 1, \dots, m$, mean $\bar{x} = 0.5$) and log-interval $y_k = \ln(\text{ICI}_k)$. The directional tempo-contour slope is the OLS slope of $y_k$ on $x_k$:

$$S(c) = \frac{\sum_{k=1}^{m} (x_k - 0.5)\, y_k}{\sum_{k=1}^{m} (x_k - 0.5)^2}$$

- $S(c) > 0$: decelerating contour (intervals lengthen from opening to closing).
- $S(c) < 0$: accelerating contour (intervals shorten from opening to closing).
- $S(c) \approx 0$: steady or symmetric contour.
- **Orthogonality to prior tests:** Multiplying all ICIs by any constant $\lambda > 0$ (overall duration / rubato) leaves $S(c)$ strictly invariant. Unlike unsigned rhythmic dispersion $V(c) = \text{sd}(\ln \text{ICI})$ tested in `#4982` (`coda-dispersion-following`), $S(c)$ is signed and directional: an accelerating coda and its exact time-reversal share identical $V(c)$ but opposite slopes $+S$ and $-S$.

**Closest prior studies & shared encounters.**
- Closest prior work: `#4982` (`coda-dispersion-following`, same `S01` and `S05` sources; tested unsigned dispersion $V(c)$), `#950` (`cross-whale-rubato`, total duration on `S19A`), `#4949`/`#4979` (`s19a-closing-decel-latency` / `onset-lead`, closing deceleration vs. reply latency on `S19A`), and `T-1887` (`rhythm-at-fixed-count`, middle-gap relative length).
- Shared encounters: `S01` (`sperm-whale-dialogues.csv`, 2014–2016 Dominica DTAG dialogues) is reused for development; `S05` (`Haifa_annotations.csv`, 2023 Dominica birth encounter) is an independent collection and annotation team with zero recording-date overlap with `S01`.
- Separating observation: Under **vocal contour following (H1)**, $S(O)$ improves out-of-sample LODO prediction of $\Delta S$ with $\beta_O > 0$, beats within-date shuffle and circular-rotation nulls, and the *heard past* intervening coda $O_{\text{past}}$ outperforms the *unheard future* other-whale coda $O_{\text{fut}}$ emitted after $T$ ends. Under **shared bout/repertoire drift (H0)**, any apparent correlation is driven by both whales independently drawing from the same local coda-type mixture and disappears under rotation/shuffle controls or is matched/exceeded by the unheard future mirror.

## 2. Inputs & Integrity Checks

| Source ID | File | Expected SHA-256 | Role |
| --- | --- | --- | --- |
| `S01` | `sperm-whale-dialogues.csv` (Sharma et al. 2024, pinned commit `7228c8ee`) | `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2` | Development (LODO by deployment date) |
| `S05` | `Haifa_annotations.csv` (Aluma et al. 2025, 2023 birth encounter) | `a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7` | Independent frozen transfer (zero refitting) |

Before freezing this plan, only file checksums, headers, row counts, and unique categorical counts were inspected; no slope values, correlations, or model scores were computed.

## 3. Exact Eligibility, Grouping & Event Rules

1. **Coda parsing:**
   - In `S01`: segment = `REC`, speaker = `Whale`, start time = `TsTo` (seconds), ICI columns = `ICI1`..`ICI28`.
   - In `S05`: segment = `Recording`, speaker = `SegmentWhale`, start time = `TfS` (seconds), ICI columns = `ICI1`..`ICI39`.
   - Extract all strictly positive finite floats (`> 0.0`) from the ICI columns in order. Let $m$ be the number of positive ICIs ($n = m + 1$ clicks), duration $D = \sum_{k=1}^{m} \text{ICI}_k$, and $t^{\text{end}} = t^{\text{start}} + D$.
   - Drop rows with missing/empty speaker label or non-finite start time. Sort rows within each segment by `(t_start, original_row_index)`.
2. **Turn-transition event $(P, O, T)$:**
   - Consider each coda $T$ by speaker $B$ with $m_T \ge 3$ ($\ge 4$ clicks).
   - Let $P$ be the **immediately preceding** coda by the same speaker $B$ in the same segment (do not skip over shorter codas by $B$). Require $m_P \ge 3$ and within-bout gap $0 < t_T^{\text{start}} - t_P^{\text{end}} \le 30.0\text{ s}$.
   - Let $O$ be the **most recent** coda by any other speaker $A \neq B$ in the same segment satisfying strict causal completion before $T$ starts:
     $$t_P^{\text{start}} < t_O^{\text{start}}, \quad t_O^{\text{end}} < t_T^{\text{start}}, \quad t_T^{\text{start}} - t_O^{\text{end}} \le 10.0\text{ s}$$
   - Require $m_O \ge 3$. (If the most recent completed other-whale coda in that window has $m < 3$, exclude the event rather than searching further back.)
   - **Prediction time:** $t_T^{\text{start}}$ (strictly after $O$ finishes).
3. **Date / Recording Grouping:**
   - In `S01`, extract the deployment-date group key `date_key` as the leading `sw\d{3}` prefix of `REC` (e.g., `sw061b001_124` $\to$ `sw061`, keeping simultaneous tags `a`/`b`/`c` on the same deployment day in one group; fallback `REC.split("_")[0]`).
   - Require a `date_key` to have $\ge 5$ qualifying events to enter LODO evaluation; report any excluded dates and their counts.
   - In `S05`, group by `Recording` (`CETI23-*`) for recording-level breakdown and within-recording shuffle.

## 4. Models, Primary Metric & Pre-Registered Decision Rule

- **Target:** $\Delta S_i = S(T_i) - S(P_i)$.
- **Baseline ($M_0$, listener-only):** OLS $\widehat{\Delta S}_0 = \alpha_0 + \gamma_0 S(P)$.
- **Full ($M_1$, + caller cue):** OLS $\widehat{\Delta S}_1 = \alpha_1 + \gamma_1 S(P) + \beta_O S(O)$.
- **Cross-validation (`S01`):** Leave-One-Date-Out (LODO). Fit $M_0$ and $M_1$ on all qualifying dates $d' \neq d$, score on held-out date $d$.
- **Primary score:** Pooled out-of-sample MSE reduction $\Delta \text{MSE} = \text{MSE}_0 - \text{MSE}_1$ and fractional gain $\text{Gain\%} = 100 \cdot \Delta \text{MSE} / \text{MSE}_0$.

**Decision rule (`SUPPORTED` requires all 4 gates):**
1. **Effect & consistency:** Pooled `S01` LODO $\text{Gain\%} \ge 1.0\%$, full-data $\beta_O > 0$, and at least $60\%$ of LODO dates have $\Delta \text{MSE}_d > 0$.
2. **Within-date shuffle null:** One-sided $p_{\text{shuf}} < 0.01$ over `1,000` within-date permutations of $S(O)$ (seed `20261229`), using exact LODO refitting on each permutation: $p = \frac{1 + \#\{\Delta \text{MSE}_{\text{null}} \ge \Delta \text{MSE}_{\text{obs}}\}}{1001}$.
3. **Within-date circular rotation null:** One-sided $p_{\text{rot}} < 0.01$ over `1,000` random non-zero circular shifts of $S(O)$ within each date (seed `20261230`), preserving local bout autocorrelation.
4. **Causal arrow check (unheard future mirror):** On the matched subset of `S01` events that also have an unheard future other-whale coda $O_{\text{fut}}$ ($A' \neq B$, $t_T^{\text{end}} < t_{O_{\text{fut}}}^{\text{start}} \le t_T^{\text{end}} + 10.0\text{ s}$, $m \ge 3$, choosing the *first* such coda), the heard-past LODO gain $\Delta \text{MSE}_{\text{past}}$ must exceed the unheard-future LODO gain $\Delta \text{MSE}_{\text{fut}}$.

If any gate fails while planted-effect power is adequate ($\ge 80\%$ at a biologically meaningful copying weight $k \le 0.35$), verdict is `NOT_SUPPORTED`; if power is inadequate across the target range, verdict is `INCONCLUSIVE`.

## 5. Sensitivity Checks & Independent Transfer

1. **Leave-largest-date-out (LLDO):** Recompute `S01` LODO excluding the single date with the most events.
2. **Acoustic travel-time margin:** Restrict to $t_T^{\text{start}} - t_O^{\text{end}} \ge 0.5\text{ s}$ ($\sim 750\text{ m}$ propagation clearance).
3. **Fixed click-count subset ($n_T = n_P$):** Restrict to transitions where $B$ does not change click count between $P$ and $T$.
4. **Independent transfer (`S05`):** Apply frozen `S01`-trained $M_0$ and $M_1$ coefficients directly to `S05` (no refitting), reporting $\Delta \text{MSE}$, $\text{Gain\%}$, fraction of recordings improved, and within-recording shuffle $p$ (`1,000` permutations, seed `20261232`).

## 6. What Could This Study Detect? (Pre-Registered Power Protocol)

Before interpreting a null result, `score.py` runs a planted-effect Monte Carlo power simulation (`500` draws per level, seed `20261231`) on the exact `S01` date structure and observed $(S(P), S(O))$ covariates. Under the null ($k = 0$), synthetic targets are generated as $S^*(T_i) = \hat{\mu}_0(S(P_i)) + \epsilon_i$ where $\epsilon_i$ is drawn with replacement from within-date $M_0$ residuals. Under copying weight $k \in \{0.0, 0.10, 0.20, 0.30, 0.40, 0.50\}$, synthetic targets shift linearly toward the caller's contour: $S^*(T_i) = (1 - k)\,\hat{\mu}_0(S(P_i)) + k\,S(O_i) + \epsilon_i$, and each draw is evaluated through the full LODO + positive-date-share + shuffle screen. We report false-alarm rate at $k = 0$, recovery rate at each $k$, and leave-largest-date-out recovery at $k = 0.30$. Missing recordings, unannotated surface periods, and single-role pooling limit any negative result to the measured contour slope, 10 s window, and Dominica clan recordings.

## 7. Repeatable Commands & Independent Verification

```sh
python3 -I experiments/coda-tempo-slope-following/score.py
python3 -I experiments/coda-tempo-slope-following/check.py
```

`check.py` is a standalone, stdlib-only clean-room implementation written directly from this plan that verifies input SHA-256 hashes, recounts every event and exclusion, recomputes every primary, control, sensitivity, and transfer metric, and asserts agreement with `results.json` within `1e-10`.
