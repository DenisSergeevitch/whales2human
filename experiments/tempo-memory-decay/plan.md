# Pre-Registered Plan: Within-Type Tempo Autocorrelation Decay & Memory Timescale Across Oceans

- **Branch:** `research/tempo-memory-decay`
- **Status:** Frozen pre-registration (committed prior to writing or executing `score.py`).
- **Stage & scope:** Stage 2 (within-sequence vocal tempo dynamics). Reuses existing Dominica (`S19A`, `S01`) and Mediterranean (`S782M`) coda corpora; any positive finding is strictly **exploratory on reused data**, not an independent confirmation. Zero listener, recipient, or next-move forecast claim. As documented in `T-748`, `Focal == 1` in `S19A` behaves like a loudness label on the four tags with public audio; we therefore interpret `S19A` results as within-sequence acoustic tempo dynamics rather than verified caller identity.

## 1. Scientific Question

Within contiguous same-type coda runs — after removing each run's mean log-duration so session-, date-, tag/file-, bout-, and coda-type-level tempo shifts cannot inflate serial correlation — how strongly does a coda's `ln(Duration)` residual predict subsequent same-type codas at lags $k = 1, 2, 3, 4, 5$?

Specifically, we distinguish three mutually exclusive cross-ocean regimes:
1. **Short-memory Markov / AR(1) decay (`AR1_SHORT_MEMORY`):** Strong positive lag-1 autocorrelation $r_{\text{adj}}(1) > 0$ that decays monotonically across lags ($r_{\text{adj}}(1) > r_{\text{adj}}(3) > r_{\text{adj}}(5)$, $\Delta_{\text{decay}} = r_{\text{adj}}(1) - r_{\text{adj}}(5) > 0$), while partial lag-2 autocorrelation $r_{2|1}$ collapses near zero (lag-2 dependence is largely mediated through lag-1).
2. **Flat within-session drift (`PERSISTENT_DRIFT`):** Positive autocorrelation at both lag 1 and lag 5 ($r_{\text{adj}}(1) > 0$, $r_{\text{adj}}(5) > 0$) that does not decay significantly across $k = 1 \dots 5$, with positive partial lag-2 autocorrelation $r_{2|1} > 0$.
3. **Immediate reset / null or cross-ocean disagreement (`HETEROGENEOUS_OR_NULL`):** Lag-1 autocorrelation is indistinguishable from zero in at least one primary ocean, or the two oceans disagree on regime / fail the monotonicity, decay, or partial-lag-2 criteria.

## 2. Inputs, SHA-256 Hashes, and Deduplication Rules

External CSVs live outside the repository (passed via `--data-dir "$D"` or default relative input layout; no hardcoded user paths). Every file's SHA-256 is verified at runtime:

| Role | Source ID | Filename | SHA-256 |
| --- | --- | --- | --- |
| Primary 1 (Caribbean / Dominica) | `S19A` | `dswp-2014-2016-retagged-maor-2025.csv` | `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` |
| Primary 2 (Mediterranean) | `S782M` | `data_MedSpermWhales_AnalysedCodas.csv` | `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71` |
| Overlap check (~96% Dominica overlap with `S19A`; **not** an independent ocean) | `S01` | `sperm-whale-dialogues.csv` | `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2` |
| Cross-tag duplicate manifest (in-repo) | `T-3074` | `tools/coda-pairs.csv` | `61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b` |

### 2.1 Primary 1 (`S19A` — Dominica DTAG)
- **Filter:** `Focal == 1` (parsed as `float(Focal) == 1.0`, excluding non-focal rows and empty `sw16_133b`), `Duration > 0`, finite `TsTo`, non-empty `Tag`, non-empty `Date`, non-empty `guy_coda_type` (excluding `""`, `"NA"`, `"NaN"`).
- **Date normalization (`T-2793`):** Canonicalize every `Date` string to `YYYY-MM-DD`, mapping Hebrew month names (`מרץ` → `03`, `מאי` → `05`) and normalizing `/` and `-` separators so split-format dates (`2, 19, 31 March 2015`, `12 May 2016`) are never double-counted as separate dates.
- **Cross-tag deduplication (`T-3074`):** Drop all 1-indexed CSV line numbers identified as secondary rows by `tools/coda-pairs.csv` for `table == "S19A"` (same logic as `tools/coda_pairs.py:second("S19A")`, which also resolves the 51 `coda-two-wearers` dual-focal pairs).
- **Single-tag duplicate check:** Within each `(norm_date, Tag)`, drop any subsequent row with identical `(TsTo, Duration, nClicks)` (keeping first occurrence).
- **Chronological ordering & bout segmentation:** Sort rows within `(norm_date, Tag)` by `(TsTo, csv_line)`. Start a new bout whenever `TsTo[i] - TsTo[i-1] > 10.0` seconds.
- **Contiguous same-type runs:** Within each `(norm_date, Tag, Bout)`, partition the ordered sequence into maximal contiguous runs of identical `guy_coda_type`.
- **Cluster unit:** `norm_date`.

### 2.2 Primary 2 (`S782M` — Mediterranean Recording-File Order)
- **Filter:** `codacontam == "clean"`, `duration > 0`, non-empty `date`, non-empty `file`, non-empty `codatype` (excluding `""`, `"NA"`, `"NaN"`).
- **Date normalization:** Canonicalize `(year, month, day)` / `date` to `YYYY-MM-DD`.
- **Exact-duplicate deduplication (primary):** Drop exact duplicate rows sharing `(loc, norm_date, file, nclicks, duration, ICI1..ICI9)`, keeping the first occurrence in file order (removes the 19 exact-duplicate Balearic rows).
- **Ordering & contiguous same-type runs:** Within each `(norm_date, file)`, order rows by `(int(codanum), csv_line)` and partition into maximal contiguous runs of identical `codatype`.
- **Cluster unit:** `norm_date`.
- **Pre-registered `S782M` sensitivity specifications:**
  1. `S782M_BAL`: Balearic sub-basin only (`loc == "BAL"`).
  2. `S782M_HEL`: Hellenic sub-basin only (`loc == "HEL"`).
  3. `S782M_CODAMAX80`: High-confidence type assignments only (`float(codamax) >= 0.80`).
  4. `S782M_T3340`: Excluding all 33 `T-3340` duplicate `codanum` rows (`135–148, 278, 279, 1029, 1030, 1032–1038, 2976, 3090–3092, 3095, 3096, 5917, 6101`).

### 2.3 Overlap Check (`S01` — `sperm-whale-dialogues.csv`)
- Explicitly labeled as ~96% Dominica overlap with `S19A` (not an independent ocean).
- **Filter:** `Whale == 1`, `Duration > 0`, finite `TsTo`, non-empty `REC`, `nClicks > 0`.
- **Cross-tag deduplication (`T-3074`):** Drop all 1-indexed CSV line numbers identified as secondary rows by `tools/coda-pairs.csv` for `table == "dialogues"`.
- **Single-tag duplicate check:** Within `Tag = REC[:6]`, drop exact duplicates on `(TsTo, Duration, nClicks)` keeping first occurrence.
- **Ordering, bouts, and runs:** Sort within `Tag = REC[:6]` by `(TsTo, csv_line)`; split bouts at `TsTo[i] - TsTo[i-1] > 10.0` s; partition each `(Tag, Bout)` into maximal contiguous runs of identical `nClicks` (since `sperm-whale-dialogues.csv` has no `CodaType` column).
- **Cluster unit:** `DayTag = REC[:5]` (groups paired tags recorded on the same day, e.g. `sw090a`/`sw090b` → `sw090`).

## 3. Estimator, Nickell-Bias Guard, and Inference

### 3.1 Within-Run Demeaning & Pooled Lag-$k$ Autocorrelation
- Let $y_{g,t} = \ln(\text{Duration}_{g,t})$ for coda $t \in \{1, \dots, L_g\}$ in contiguous same-type run $g$.
- Primary run-length threshold: $L_g \ge 6$ so that **every** included run contributes at least one pair to all five lags $k \in \{1, 2, 3, 4, 5\}$ (eliminating run-composition shifts between lag 1 and lag 5).
- Sensitivity run-length threshold (both primary oceans): all eligible runs per lag ($L_g \ge k + 2$, i.e. $L_g \ge 3$ at lag 1 through $L_g \ge 7$ at lag 5).
- Demean within each run:
  $$e_{g,t} = y_{g,t} - \frac{1}{L_g}\sum_{j=1}^{L_g} y_{g,j}$$
  Because every contiguous run lies strictly inside a single `(Date, Tag/File, [Bout], CodaType)` cell, within-run demeaning eliminates all session-level and type-level mean tempo shifts.
- Raw pooled lag-$k$ autocorrelation ($k = 1, 2, 3, 4, 5$):
  $$r_{\text{obs}}(k) = \frac{\sum_{g} \sum_{t=1}^{L_g - k} e_{g,t} e_{g,t+k}}{\sqrt{\left(\sum_{g} \sum_{t=1}^{L_g - k} e_{g,t}^2\right)\left(\sum_{g} \sum_{t=1}^{L_g - k} e_{g,t+k}^2\right)}}$$

### 3.2 Nickell-Bias Guard (Exact Within-Run Permutation Null)
Finite-sample within-run demeaning induces negative Nickell bias ($\approx -1/(L_g - 1)$) even when residuals are serially independent. To subtract this bias cleanly:
- Generate $B_{\text{perm}} = 1000$ deterministic within-run permutations (seed `20261228`), shuffling $(e_{g,1}, \dots, e_{g,L_g})$ independently inside every run $g$ while preserving all run lengths and variances.
- Compute $r_{\text{perm}}^{(b)}(k)$ for $b = 1 \dots B_{\text{perm}}$, its mean $\bar{r}_{\text{perm}}(k)$, and the exact analytical permutation expectation:
  $$r_{\text{null\_exact}}(k) = \frac{-\sum_g (L_g - k)\frac{\text{SS}_g}{L_g(L_g - 1)}}{\sum_g (L_g - k)\frac{\text{SS}_g}{L_g}}, \quad \text{SS}_g = \sum_{t=1}^{L_g} e_{g,t}^2$$
- Bias-adjusted lag-$k$ autocorrelation:
  $$r_{\text{adj}}(k) = r_{\text{obs}}(k) - \bar{r}_{\text{perm}}(k)$$
- Lag-1 to lag-5 decay:
  $$\Delta_{\text{decay}} = r_{\text{adj}}(1) - r_{\text{adj}}(5)$$
- Partial lag-2 autocorrelation (Yule-Walker on bias-adjusted correlations):
  $$r_{2|1} = \frac{r_{\text{adj}}(2) - r_{\text{adj}}(1)^2}{1 - r_{\text{adj}}(1)^2}$$
- Descriptive AR(1) memory half-life (reported when $0 < r_{\text{adj}}(1) < 1$): $\tau_{1/2} = -\ln(2) / \ln(r_{\text{adj}}(1))$ codas.

### 3.3 Uncertainty, Permutation p-values, and LODO Sensitivity
- **Date-cluster bootstrap:** $B_{\text{boot}} = 2000$ resamples of date clusters with replacement (deterministic seed `20261228`). On each bootstrap draw $b$, refit $r_{\text{obs}}^{(b)}(k)$ and its exact within-run permutation bias $r_{\text{null\_exact}}^{(b)}(k)$ on the resampled runs, forming $r_{\text{adj}}^{(b)}(k) = r_{\text{obs}}^{(b)}(k) - r_{\text{null\_exact}}^{(b)}(k)$, $\Delta_{\text{decay}}^{(b)}$, and $r_{2|1}^{(b)}$. Report percentile 95% CIs (`[2.5%, 97.5%]`).
- **Within-run permutation p-values:** Two-sided $p_{\text{perm}} = \frac{1 + \#\{|T^{(b)}| \ge |T_{\text{obs}}|\}}{1 + B_{\text{perm}}}$ using $B_{\text{perm}} = 1000$ permutations for $r_{\text{adj}}(1..5)$, $\Delta_{\text{decay}}$, and $r_{2|1}$ (centering each permutation draw at $\bar{r}_{\text{perm}}(k)$).
- **Leave-One-Date-Out (LODO):** Drop each date cluster one at a time, refit all statistics, and report `[min, max]` across all LODO folds.

## 4. Pre-Registered Verdict Rules

Evaluated on the two independent primary oceans (`S19A` and `S782M`, primary $L_g \ge 6$ specification):

- **`AR1_SHORT_MEMORY`** (exploratory on reused corpora) if **both** `S19A` and `S782M` satisfy all four criteria:
  1. $r_{\text{adj}}(1) > 0$, date-cluster bootstrap 95% CI strictly $> 0$, and LODO $\min r_{\text{adj}}(1) > 0$.
  2. Monotonic decay: $r_{\text{adj}}(1) > r_{\text{adj}}(3) > r_{\text{adj}}(5)$.
  3. Positive decay $\Delta_{\text{decay}} = r_{\text{adj}}(1) - r_{\text{adj}}(5) > 0$ with date-cluster bootstrap 95% CI strictly $> 0$.
  4. Partial lag-2 collapse: $|r_{2|1}| < 0.5 \cdot r_{\text{adj}}(1)$ **or** date-cluster bootstrap 95% CI of $r_{2|1}$ includes $0$.
- **`PERSISTENT_DRIFT`** (exploratory on reused corpora) if **both** `S19A` and `S782M` satisfy:
  1. $r_{\text{adj}}(1) > 0$ and $r_{\text{adj}}(5) > 0$, both with date-cluster bootstrap 95% CIs strictly $> 0$.
  2. Date-cluster bootstrap 95% CI of $\Delta_{\text{decay}}$ includes $0$ (or $\Delta_{\text{decay}} \le 0$), and date-cluster bootstrap 95% CI of $r_{2|1}$ is strictly $> 0$.
- **`HETEROGENEOUS_OR_NULL`** otherwise (reporting per-ocean classifications and every sensitivity check transparently).

## 5. Verification Plan

1. Commit this `plan.md` in its own standalone commit before writing or running `score.py`.
2. Implement stdlib-only deterministic `experiments/tempo-memory-decay/score.py` producing `experiments/tempo-memory-decay/results.json`.
3. Implement independent stdlib-only `experiments/tempo-memory-decay/check.py` (zero imports from `score.py`) verifying all SHA-256 hashes, row/run counts, $r_{\text{adj}}(1..5)$, $\Delta_{\text{decay}}$, $r_{2|1}$, bootstrap CIs, permutation p-values, LODO ranges, sensitivity splits, and the final verdict.
4. Generate `experiments/tempo-memory-decay/report.md` and the concise theory summary note programmatically from `results.json`.
