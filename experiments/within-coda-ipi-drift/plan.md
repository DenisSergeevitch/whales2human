# Pre-registered Plan: Within-coda per-click IPI drift and speed–stability / focal / overlap precision in S19A

- **Track:** W2-4 (exploratory reanalysis of familiar catalogue `S19A`)
- **Owner:** @lebedevilya with Antigravity
- **Date frozen:** 2026-12-26
- **Status:** Pre-registered before writing or executing any scoring code; all 14 dates in `S19A` have been examined in earlier repository studies, so this analysis is **exploratory** (within-catalogue reproducibility / pattern discovery, not a held-out transfer or receiver-behavior claim).

## 1. Scientific Question & Competing Explanations

### Question
In Dominica sperm whale codas recorded on DTAGs (`S19A`), where per-click inter-pulse intervals (`IPI1..IPI40`, in milliseconds) are reported alongside per-gap inter-click intervals (`ICI1..ICI40`, in seconds):

1. **Test 1 (Within-coda per-click IPI drift):** Does per-click IPI systematically drift upward or downward across click position $k = 1, \dots, n$ within a single coda (quantified by the per-coda OLS slope $\beta_i$ in `ms/click`)?
2. **Test 2 (Speed–stability and focal / overlap precision):**
   - **2a (Speed–stability):** Within the same `(Name, Date, nClicks)` cell, does faster click production (smaller `mean(ln ICI)`) co-vary with higher or lower within-coda IPI dispersion (`MAD(IPI)` and `CV(IPI)`)?
   - **2b (Focal vs non-focal precision):** Matched within `(Tag, Date, nClicks)`, do tag-wearer codas (`Focal == 1`) have lower within-coda IPI dispersion (`MAD(IPI)`, `CV(IPI)`) than non-wearer codas (`Focal == 0`)?
   - **2c (Overlap vs non-overlap precision):** Matched within `(Tag, Date, Focal, nClicks)`, do overlapping codas (`overlap_pair`) have higher within-coda IPI dispersion than non-overlapping codas (`non_overlap_pair`)?

### Scope, Units, and Prior-Work Framing
- **Not a receiver forecast:** This study characterizes **within-coda acoustic/production structure** and measurement precision on a single familiar catalogue (`S19A`). It makes no claim about listener behavior, identity signaling, or translation, and does not advance the translation progress bar.
- **Prior work on `S19A` IPI:** [T-71 (`voice-marker.md`)](../../theories/current/voice-marker.md), [T-1671](https://github.com/DenisSergeevitch/whales2human/pull/1671), [`caller-audio.md`](../../theories/current/caller-audio.md), and [T-2641 (`ipi-mirror.md`)](../../theories/current/ipi-mirror.md) examined between-coda IPI stability and caller attribution in `S19A`, but none tested per-click IPI slope across click index $k$ within a coda or within-cell tempo-vs-dispersion scaling.

### Strongest Competing Explanations & Interpretation Limits
- **Measurement / acoustic-path artifact vs biomechanical pressure drift:**
  - A non-zero within-coda IPI slope (`ms/click`) could reflect biomechanical or pneumatic drift across click production (e.g., air-sac/spermaceti pressure depletion or phonic-lip tension shift across a ~0.5–1.5 s coda), **or** it could arise from off-axis head/body rotation during the coda shifting relative multipulse (`p0`–`p1`) amplitudes and biasing automated cepstral/autocorrelation IPI peak picking, systematic click-level SNR decline toward coda end, or coda-edge clipping/reverberation.
  - Because `S19A` provides table-level automated IPI estimates without raw tag waveforms or 3D orientation here, **Test 1 alone cannot distinguish biomechanical pressure drift from orientation/SNR-driven IPI estimation drift**. Comparing `Focal == 1` (close-field, near-constant tag-to-head geometry on the caller) against `Focal == 0` (far-field, variable aspect and SNR) and testing interior-only clicks (dropping click 1 and click $n$) provides diagnostic leverage, but does not completely rule out near-field tag-recording artifacts.
- **SNR / multi-caller interference vs motor-stability tradeoff (Test 2):**
  - Higher `MAD(IPI)` in `Focal == 0` or `overlap_pair` codas is expected under **measurement noise / signal-to-noise degradation and acoustic interference** from concurrent clicks, rather than degraded vocal-motor control.
  - In Test 2a (speed–stability), faster codas (shorter ICIs) may have either (i) genuine pneumatic/motor instability at rapid click rates, or (ii) reverberation/pulse-tail bleed from click $k$ into click $k+1$ degrading automated IPI estimation. Conditioning on `(Name, Date, nClicks)` removes whale-size, deployment-day, and click-count confounds, but cannot separate pneumatic instability from short-ICI reverberation bleed.

## 2. Source Data & Exact Hygiene Rules

- **Source:** Assayag, Gero, Paradise & Diamant / DSWP [`S19A`](../../SOURCES.md#s19a-retagged-deployment), `dswp-2014-2016-retagged-maor-2025.csv`, pinned SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` (`3,933` data rows, `109` columns).
- **Schema verified prior to freezing (no outcomes inspected):**
  - `Date`: 18 raw strings containing Hebrew month names (`מרץ` = March, `מאי` = May) alongside numeric `DD-MM-YYYY`.
  - `Tag`: 23 tags across 14 tag-day prefixes `Tag[:-1]`; 8 tag-days have 2–3 simultaneous tags (`sw078`, `sw090`, `sw091`, `sw100`, `sw106`, `sw114`, `sw119`, `sw133`).
  - `Name`: 16 distinct tag-wearer names (`15` named whales plus `UNID` on `sw103a`). Note that `Name` is the **tag wearer's name** (matching `Tag` 1-to-1); when `Focal == 1.0`, `Name` identifies the caller, whereas when `Focal == 0.0`, `Name` identifies the listening tag wearer (and `IDN == 0`).
  - `IPI1..IPI40`: values in milliseconds (`1.033–10.0 ms`), plus `342` entries equal to `65535.0` (`uint16` missing-value sentinel).
  - `nClicks`: integers `3..54` (one row has `nClicks = 54`, truncated to 40 IPI columns; 16 rows have trailing non-zero IPIs beyond `nClicks`).

### Deterministic Parsing & Exclusion Rules
1. **ISO Date normalization:** Parse `Date` as `DD-MM-YYYY` after replacing Hebrew month tokens `מרץ` -> `03` and `מאי` -> `05` (and if any other Hebrew month ever appears, fail loudly). Format as `YYYY-MM-DD`. This maps all 18 raw date strings to **14** unique calendar dates matching the 14 `Tag[:-1]` tag-days.
2. **Focal status:** Parse `Focal` string: `"1"` or `"1.0"` -> `1`; `"0"` or `"0.0"` -> `0`; empty/other -> `None` (excluded from focal-stratified tests, counted in exclusion funnel).
3. **Click-level valid IPI extraction:**
   - Parse `nClicks` as integer $N = \text{int}(\text{float}(\text{nClicks}))$.
   - Scan $k = 1, \dots, \min(N, 40)$ in columns `IPI{k}` (strictly ignoring any trailing values at index $> N$).
   - Keep click $(k, y_k)$ iff `IPI{k}` parses as a finite float with $0.5 \le y_k \le 15.0\text{ ms}$ (this removes empty, `0.0`, NaN, and the `65535.0` sentinel).
   - Preserve the **original 1-based click index $k$** for regression.
   - **Coda eligibility (all tests):** Require $N \ge 3$ and $n_{\text{valid}} \ge 3$ valid IPI clicks.
4. **Coda-level valid ICI extraction (Test 2a):**
   - Scan $j = 1, \dots, \min(N - 1, 40)$ in columns `ICI{j}`.
   - Keep finite floats with $0.005 \le \text{ICI}_j \le 5.0\text{ s}$.
   - Require $m_{\text{valid}} \ge 2$ valid ICIs to compute `mean(ln ICI)`.
5. **Cross-tag duplicate flagging (`Tag[:-1]` tag-day dedup):**
   - Two rows $a, b$ are flagged as a cross-tag duplicate pair iff:
     1. Same tag-day prefix: `Tag_a[:-1] == Tag_b[:-1]`;
     2. Different tags: `Tag_a != Tag_b`;
     3. Same click count: `nClicks_a == nClicks_b`;
     4. Valid `ICI1` and `ICI2` present on both rows with `|ICI1_a - ICI1_b| <= 0.005` s AND `|ICI2_a - ICI2_b| <= 0.005` s;
     5. If both rows have finite `Duration`, `|Duration_a - Duration_b| <= 0.020` s.
   - **Drop-both-cross-tag-dups sensitivity:** Exclude *every* row that participates in at least one cross-tag duplicate pair (regardless of whether the matched partner is `Focal == 1`, `Focal == 0`, or missing).

## 3. Pre-registered Analyses & Statistical Inference

All computations use Python 3.11+ standard library only, with deterministic seeds derived from `20261226`.

### Test 1: Within-coda per-click IPI drift
- **Per-coda OLS slope:** For coda $i$ with valid click pairs $\{(k_j, y_j)\}_{j=1}^{n_i}$ ($n_i \ge 3$):
  $$\beta_i = \frac{\sum_{j=1}^{n_i} (k_j - \bar{k}_i)(y_j - \bar{y}_i)}{\sum_{j=1}^{n_i} (k_j - \bar{k}_i)^2} \quad [\text{ms/click}]$$
  Also record relative slope $\beta_{i,\text{rel}} = 100 \cdot \beta_i / \text{median}(y_i)$ (`%/click`) and endpoint shift $y_{\text{last}} - y_{\text{first}}$ (`ms`).
- **Strata:**
  - **Primary:** `Focal == 1`.
  - **Secondary:** `Focal == 0`.
  - **Sensitivities:**
    1. `Focal == 1` with **drop-both-cross-tag-dups**;
    2. `Focal == 0` with **drop-both-cross-tag-dups**;
    3. `Focal == 1` excluding `UNID` (`sw103a`);
    4. `Focal == 1` restricted to `nClicks == 5` (dominant click count) and `nClicks >= 6`;
    5. `Focal == 1` **interior clicks only** (dropping clicks $k=1$ and $k=N$, requiring $\ge 3$ remaining valid interior clicks, i.e., $N \ge 5$) to check whether edge clicks drive any slope.
- **Summaries:**
  - Coda-weighted mean slope $\bar{\beta}_{\text{coda}}$ and median slope;
  - Equal-date mean slope $\bar{\beta}_{\text{date}}$ (unweighted mean of per-date mean slopes across dates with $\ge 1$ eligible coda);
  - Equal-whale mean slope $\bar{\beta}_{\text{whale}}$ (unweighted mean of per-`Name` mean slopes across whales with $\ge 1$ eligible coda);
  - Fraction of codas with $\beta_i > 0$ (excluding exact ties $\beta_i = 0$);
  - Per-date and per-whale breakdowns, plus leave-one-date-out (LODO) and leave-one-whale-out (LOWO) min/max ranges.
- **Inference:**
  - **Exact within-coda click-order permutation (`999` draws, seed `20261226`):** On each draw, independently shuffle $\{y_j\}$ across $\{k_j\}$ inside each coda $i$, recompute $\beta_i^*$, and compute two-sided $p_{\text{perm}} = (1 + \#\{|\bar{\beta}^*| \ge |\bar{\beta}_{\text{obs}}|\}) / 1000$ for $\bar{\beta}_{\text{coda}}$, $\bar{\beta}_{\text{date}}$, and $\bar{\beta}_{\text{whale}}$.
  - **Equal-date cluster bootstrap (`1,999` resamples, seed `20261227`):** Resample normalized dates with replacement; report percentile 95% CI `[q2.5, q97.5]` for $\bar{\beta}_{\text{date}}$ and $\bar{\beta}_{\text{coda}}$.
  - **Equal-whale cluster bootstrap (`1,999` resamples, seed `20261228`):** Resample `Name` clusters with replacement; report percentile 95% CI `[q2.5, q97.5]` for $\bar{\beta}_{\text{whale}}$ and $\bar{\beta}_{\text{coda}}$.

### Test 2: Speed–stability and focal / overlap precision
- **Per-coda dispersion metrics** (on valid IPIs $y_1, \dots, y_{n_i}$, $n_i \ge 3$):
  - $\text{MAD}(\text{IPI})_i = \text{median}_j |y_j - \text{median}(y_i)|$ (ms);
  - $\text{CV}(\text{IPI})_i = s(y_i) / \bar{y}_i$, where $s(y_i)$ is the sample standard deviation ($n_i - 1$ denominator).
- **Test 2a (Speed–stability within `(Name, Date, nClicks)`):**
  - Pace metric: $x_i = \text{mean}(\ln \text{ICI}_i)$ (smaller = faster).
  - Primary stratum: `Focal == 1` (secondary: `Focal == 0`).
  - Keep `(Name, Date, nClicks)` cells with $\ge 5$ eligible codas and non-zero sample variance in both $x$ and the dispersion metric (`MAD(IPI)` or `CV(IPI)`).
  - Compute: (i) **pooled within-cell demeaned Pearson $r$** (subtracting each cell's mean of $x$ and $y$, then computing Pearson $r$ across all cell-demeaned pairs); (ii) **equal-cell mean Pearson $r$** and **equal-cell mean Spearman $\rho$**; (iii) **equal-date mean Pearson $r$** (averaging cell $r$ within each date, then across dates).
  - **Inference:** Within-cell permutation (`999` draws, seed `20261229`) permuting dispersion values across codas inside each `(Name, Date, nClicks)` cell; equal-date cluster bootstrap 95% CI (`1,999` draws, seed `20261230`); LODO range.
- **Test 2b (Matched `Focal == 1` vs `Focal == 0` contrast on `MAD(IPI)` and `CV(IPI)`):**
  - Match within `(Tag, Date, nClicks)` strata having $\ge 2$ `Focal == 1` codas and $\ge 2$ `Focal == 0` codas.
  - Stratum effect: $\Delta_s = \overline{D}_{s,\text{Focal}=1} - \overline{D}_{s,\text{Focal}=0}$ for $D \in \{\text{MAD}(\text{IPI}), \text{CV}(\text{IPI})\}$.
  - Summaries: harmonic-mean-weighted $\Delta_{\text{wt}}$ ($w_s = \frac{2 n_{1s} n_{0s}}{n_{1s} + n_{0s}}$), equal-stratum $\Delta_{\text{stratum}}$, and equal-date $\Delta_{\text{date}}$.
  - **Inference:** Within-stratum `Focal`-label permutation (`999` draws, seed `20261231`); equal-date cluster bootstrap 95% CI (`1,999` draws, seed `20261232`); LODO range; plus **drop-both-cross-tag-dups** sensitivity.
- **Test 2c (Matched `overlap_pair` vs `non_overlap_pair` contrast on `MAD(IPI)` and `CV(IPI)`):**
  - Primary contrast: `pair_category == "overlap_pair"` vs `pair_category == "non_overlap_pair"`.
  - Secondary contrast: `{"overlap_pair", "reverse_overlap_pair"}` vs `{"non_overlap_pair", "reverse_non_overlap_pair"}`.
  - Match within `(Tag, Date, Focal, nClicks)` strata having $\ge 2$ codas in each group (also report `Focal == 1` and `Focal == 0` subsets separately).
  - Stratum effect: $\Delta_s = \overline{D}_{s,\text{overlap}} - \overline{D}_{s,\text{non\_overlap}}$ for $D \in \{\text{MAD}(\text{IPI}), \text{CV}(\text{IPI})\}$.
  - Summaries: harmonic-mean-weighted $\Delta_{\text{wt}}$, equal-stratum $\Delta_{\text{stratum}}$, and equal-date $\Delta_{\text{date}}$.
  - **Inference:** Within-stratum label permutation (`999` draws, seed `20261233`); equal-date cluster bootstrap 95% CI (`1,999` draws, seed `20261234`); LODO range.

## 4. Pre-registered Verdict & Failure Criteria

- **Test 1 (`Focal == 1` within-coda IPI drift):**
  - **SUPPORTED (`DRIFT_PRESENT`):** (1) $p_{\text{perm}} < 0.01$ for both $\bar{\beta}_{\text{coda}}$ and $\bar{\beta}_{\text{date}}$; (2) both equal-date bootstrap 95% CI for $\bar{\beta}_{\text{date}}$ and equal-whale bootstrap 95% CI for $\bar{\beta}_{\text{whale}}$ exclude `0` with matching sign; (3) $|\bar{\beta}_{\text{date}}| \ge 0.002\text{ ms/click}$; (4) sign holds under LODO, LOWO, and drop-both-cross-tag-dups.
  - **NULL (`NO_SYSTEMATIC_DRIFT`):** $p_{\text{perm}} \ge 0.05$ OR both cluster bootstrap 95% CIs straddle `0` (with $|\bar{\beta}_{\text{date}}| < 0.002\text{ ms/click}$).
  - **MIXED / BORDERLINE:** Otherwise (e.g., click-level permutation significant but cluster bootstrap straddles zero or magnitude $< 0.002\text{ ms/click}$).
- **Test 2 (each of 2a, 2b, 2c on primary `MAD(IPI)`):**
  - **SUPPORTED:** Within-stratum $p_{\text{perm}} < 0.01$ AND equal-date cluster bootstrap 95% CI excludes `0` AND sign holds under LODO.
  - **NULL:** $p_{\text{perm}} \ge 0.05$ OR equal-date cluster bootstrap 95% CI straddles `0`.
  - **MIXED:** Otherwise.
- **Report placement:**
  - `theories/current/within-coda-ipi-drift.md` if Test 1 or at least one primary Test 2 contrast is **SUPPORTED**.
  - `theories/failed/within-coda-ipi-drift.md` if all primary tests (Test 1, 2a, 2b, 2c) are **NULL**.
