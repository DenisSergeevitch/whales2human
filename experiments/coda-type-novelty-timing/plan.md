# Frozen Pre-Registration Plan: First-Occurrence / Switch-In vs. Repeated Coda-Type Timing Across Oceans

- **Status:** Frozen before writing or running scoring code (`score.py`).
- **Framing:** Exploratory reanalysis of familiar public sperm whale coda catalogues (`S19A` and `S782M`) previously examined in multiple repository studies. Neither a positive nor a negative outcome changes any discovery claim, discovery review verdict, or stage/progress bar.

## 1. Scientific Question

In human speech and birdsong, newly introduced or switched-in vocal units are often produced more slowly or with higher timing variability than immediately repeated tokens ("repetition priming" / "phonetic reduction"). We test whether sperm whale codas exhibit a cross-ocean **repetition-priming / novelty timing effect** when comparing newly switched-in tokens (`type_t != type_{t-1}`, and separately first-in-bout / first-in-file tokens) against immediately repeated tokens (`type_t == type_{t-1}`) of the **exact same `(Date, Tag/File, CodaType)`** stratum, so that coda-type composition, individual tag/recording effects, and date shifts cannot confound the comparison.

We test two pre-registered timing outcomes:
1. **Tempo (`ln Dur`):**
   $$\Delta_{\text{tempo}} = \overline{\ln \text{Dur}}_{\text{switch-in}} - \overline{\ln \text{Dur}}_{\text{repeat}}$$
   where $\text{Dur}_i = \sum_{j=1}^{k_i - 1} \text{ICI}_{i,j} > 0$ is total inter-click duration. Positive $\Delta_{\text{tempo}}$ means newly switched-in codas are slower (longer) than repeated codas of the exact same type in the same recording/date.
2. **Rhythm deviation from stratum centroid (`||r_i - r_bar||_2`):**
   $$\Delta_{\text{rhythm}} = \overline{\|r_i - \bar{r}_s\|_2}_{\text{switch-in}} - \overline{\|r_i - \bar{r}_s\|_2}_{\text{repeat}}$$
   where $r_i = (\text{ICI}_{i,1}, \dots, \text{ICI}_{i,k_i-1}) / \text{Dur}_i$ is the normalized relative-ICI vector for codas with $k_i \ge 3$ clicks, and $\bar{r}_s$ is the unweighted mean relative-ICI vector over all tokens in stratum $s = (\text{Date}, \text{Tag/File}, \text{CodaType}, \text{nClicks})$. Positive $\Delta_{\text{rhythm}}$ means newly switched-in codas are rhythmically noisier (farther from the stratum prototype) than repeated tokens. Under the within-stratum exchangeability null, every token in a stratum has identical expected distance to the pooled unweighted centroid $\bar{r}_s$ regardless of $n_{1s}$ vs. $n_{0s}$.

## 2. Frozen Inputs, Hashes, and Deduplication Rules

No raw data are committed to the repository. Scripts resolve external inputs via CLI flags (`--data-dir`, `--s19a`, `--s782m`) or environment variable `WHALES2HUMAN_INPUTS` and verify exact SHA-256 digests before scoring:

1. **Primary 1 — Dominica DTAG (`S19A`):**
   - File: `dswp-2014-2016-retagged-maor-2025.csv`
   - SHA-256: `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`
   - **Date normalization (`T-2793`):** Parse both `DD-MM-YYYY` and Hebrew month strings (`מרץ` → `03`, `מאי` → `05`) to ISO `YYYY-MM-DD` before grouping so no date is split across two names.
   - **Row filtering:** Retain rows with `Focal == 1` (`float(Focal) == 1.0`), finite `TsTo`, `nClicks >= 3`, all `nClicks - 1` inter-click intervals `ICI1..ICI_{nClicks-1}` finite and `> 0`, `Dur = sum(ICIs) > 0`, and non-empty `guy_coda_type` (excluding `NA`, `N/A`, `#N/A`, `UNK`, `UNKNOWN`, `NOISE`, `UNCLASSIFIED`).
   - **Multi-tag deduplication (`T-3074`):** Exclude second-tag duplicate rows listed in `tools/coda-pairs.csv` (`table == "S19A"`), dropping `other_line` unless `click_twice` flags the first row (in which case drop `line`), matching `tools/coda_pairs.second("S19A")`.
   - **Single-tag duplicate check:** Within each `(Date_ISO, Tag)` sorted by `(TsTo, original_line)`, drop any subsequent row with identical `nClicks` whose onset is within `1.0 s` of an earlier kept row on the same tag and all `nClicks - 1` ICIs match within `0.002 s`.
   - **Bout segmentation:** Within each `(Date_ISO, Tag)` sorted by `(TsTo, original_line)`, start a new bout whenever `TsTo_t - TsTo_{t-1} > 10.0 s` (so consecutive codas within a bout satisfy `TsTo` gap `<= 10.0 s`). Assign `pos_in_bout = 0, 1, 2, ...` within each bout.

2. **Primary 2 — Mediterranean Survey Recordings (`S782M`):**
   - File: `data_MedSpermWhales_AnalysedCodas.csv`
   - SHA-256: `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`
   - **Date normalization:** ISO `YYYY-MM-DD` from `(year, month, day)`.
   - **Row filtering:** Retain `codacontam == "clean"`, valid ISO date, `loc in {"BAL", "HEL"}`, `nclicks >= 3`, all `nclicks - 1` inter-click intervals `ICI1..ICI_{nclicks-1}` finite and `> 0`, `Dur = sum(ICIs) > 0`, and non-empty `codatype` (excluding `NA`, `N/A`, `#N/A`, `UNK`, `UNKNOWN`).
   - **Primary deduplication:** Within each `(Date_ISO, file)` in ascending `codanum` order, drop exact-duplicate subsequent rows sharing identical `(nclicks, ICI1..ICI_{nclicks-1})` rounded to `1e-6 s` (removing the 19 exact-duplicate Balearic rows).
   - **Sensitivity deduplication (`T-3340`):** Re-score after excluding all 33 `T-3340` second-row `codanum` values (`135–148, 278, 279, 1029, 1030, 1032–1038, 2976, 3090–3092, 3095, 3096, 5917, 6101`).
   - **Recording-file sequence:** Within each `(Date_ISO, file)` sorted by `(codanum, original_line)`, assign `pos_in_file = 0, 1, 2, ...`.
   - **Sub-basin and confidence splits:** Report pooled Mediterranean (`S782M_ALL`), Balearic (`BAL`), Hellenic (`HEL`), and high-confidence classification sensitivity (`codamax >= 0.80`).

## 3. Token Contrasts, Strata, and Estimators

Within each bout (`S19A`) or recording file (`S782M`), classify every token $t$ at position $p_t \in \{0, 1, 2, \dots\}$:
- `first`: $p_t = 0$ (first token in bout/file).
- `switch_in_within`: $p_t \ge 1$ and $\text{type}_t \ne \text{type}_{t-1}$ (pure mid-bout/mid-file switch-in).
- `novel_all`: $p_t = 0$ or $\text{type}_t \ne \text{type}_{t-1}$ (all novel / switch-in tokens).
- `repeat`: $p_t \ge 1$ and $\text{type}_t = \text{type}_{t-1}$ (immediate repeat).

We evaluate three pre-registered contrasts:
- **Primary Contrast `A1` (`switch_in_within` vs. `repeat`):** Excludes $p_t = 0$ so bout/file-onset effects cannot confound type switching.
- **Secondary Contrast `A2` (`novel_all` vs. `repeat`):** All novel/switch-in tokens vs. immediate repeats.
- **Secondary Contrast `A3` (`first` vs. `repeat`):** First-in-bout / first-in-file tokens vs. immediate repeats.

For each contrast and outcome:
1. **Strata:**
   - Tempo: $s = (\text{Date\_ISO}, \text{Tag\_or\_File}, \text{CodaType})$ requiring $n_{1s} \ge 1$ and $n_{0s} \ge 1$.
   - Rhythm deviation: $s = (\text{Date\_ISO}, \text{Tag\_or\_File}, \text{CodaType}, \text{nClicks})$ requiring $n_{1s} \ge 1$, $n_{0s} \ge 1$, and $n_{1s} + n_{0s} \ge 3$ (excluding degenerate 2-token strata where both tokens have identical distance to their midpoint).
2. **CMH / Inverse-Variance Weighted Estimator (Primary):**
   $$w_s = \frac{n_{1s} n_{0s}}{n_{1s} + n_{0s}}, \qquad d_s = \bar{y}_{1s} - \bar{y}_{0s}, \qquad \hat{\Delta}_{\text{CMH}} = \frac{\sum_s w_s d_s}{\sum_s w_s}$$
3. **Equal-Date Weighted Estimator (Sensitivity):**
   Compute date-level CMH estimate $\hat{\Delta}_D = \frac{\sum_{s \in D} w_s d_s}{\sum_{s \in D} w_s}$ for each contributing date $D$, then $\hat{\Delta}_{\text{eq-date}} = \frac{1}{|D|}\sum_D \hat{\Delta}_D$.
4. **Bout/File-Position Guard (Within-Stratum Demeaned OLS):**
   Absorb exact stratum fixed effects and control for $g(p_{si}) = \ln(1 + p_{si})$:
   $$y_{si} - \bar{y}_s = \beta_{\text{novel}}(I_{si} - \bar{I}_s) + \beta_{\text{pos}}(g(p_{si}) - \overline{g(p)}_s) + \varepsilon_{si}$$
   Note that for `A3` (`first` vs. `repeat`), $p_{si} = 0$ iff $I_{si} = 1$, so `pos` is collinear with `first` at $p=0$; the position guard is therefore specifically diagnostic for `A1` and `A2` (and also reported with linear $p_{si}$ as a diagnostic).

## 4. Inference, Sensitivity, and Heterogeneity

All resampling uses deterministic seed `20261228` (Python stdlib `random.Random`):
1. **Date-cluster bootstrap 95% CIs (`B = 2000`):** Resample contributing dates with replacement, keeping all strata and tokens within each sampled date intact, and refit $\hat{\Delta}_{\text{CMH}}$, $\hat{\Delta}_{\text{eq-date}}$, and $\hat{\beta}_{\text{novel,pos-adj}}$ on every draw. Report percentile 95% CI `[q_0.025, q_0.975]`.
2. **Within-stratum permutation p-values (`P = 2000`):** Permute the binary indicator $I_{si}$ within each stratum $s$ (preserving $n_{1s}, n_{0s}$, outcomes $y_{si}$, and positions $p_{si}$), recompute $\hat{\Delta}_{\text{CMH}}$ and $\hat{\beta}_{\text{novel,pos-adj}}$, and compute two-sided $p = (1 + \#\{|\hat{\theta}^{(b)}| \ge |\hat{\theta}_{\text{obs}}|\}) / (P + 1)$.
3. **Leave-One-Date-Out (LODO) sensitivity:** Drop each contributing date in turn, recompute $\hat{\Delta}_{\text{CMH}}$ and $\hat{\beta}_{\text{novel,pos-adj}}$, and report `[min, max]` and whether any single date flips the sign.
4. **Per-type heterogeneity:** Compute stratum-pooled CMH estimates separately for each `CodaType` with `>= 2` contributing dates and `>= 10` matched tokens; report per-type estimates and the share of types matching the overall sign.

## 5. Pre-Registered Decision Rules and Destination

The verdict is determined strictly by **Primary Contrast `A1` (`switch_in_within` vs. `repeat`)** across `S19A` and `S782M`:

- **`SUPPORTED_CROSS_OCEAN`** → destination `theories/current/coda-type-novelty-timing.md` — if and only if for **at least one** outcome (Tempo OR Rhythm deviation), ALL five conditions hold on `A1`:
  1. Same sign of $\hat{\Delta}_{\text{CMH}}$ in both `S19A` and `S782M` (pooled);
  2. Date-cluster bootstrap 95% CI for $\hat{\Delta}_{\text{CMH}}$ excludes 0 AND within-stratum permutation two-sided $p < 0.01$ in both `S19A` and `S782M`;
  3. Bout/file-position-controlled OLS $\hat{\beta}_{\text{novel,pos-adj}}$ has the same sign with date-cluster bootstrap 95% CI excluding 0 in both `S19A` and `S782M`;
  4. LODO range for $\hat{\Delta}_{\text{CMH}}$ does not cross 0 in either `S19A` or `S782M`;
  5. In `S782M`, the `codamax >= 0.80` sensitivity retains the same sign with 95% CI excluding 0, and neither `BAL` nor `HEL` shows a 95% CI strictly in the opposite direction.
- **`HETEROGENEOUS_OR_NULL`** → destination `theories/failed/coda-type-novelty-timing.md` — otherwise.

Secondary contrasts (`A2`, `A3`) and the `T-3340` 33-row sensitivity are reported in full alongside `A1` but cannot rescue a failed primary verdict.
