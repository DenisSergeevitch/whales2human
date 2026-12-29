# Pre-registered Plan: Usage Frequency vs. Within-Type Timing Precision Across Three Oceans (`S02`, `S782M`, `S01`)

- **Status:** Pre-registered reanalysis of familiar coda catalogues (`S02`, `S782M`, `S01`) — frozen before any scoring code is written or executed. Because this reanalyzes familiar catalogues rather than independent new recordings, it does not advance the translation progress bar.
- **Date frozen:** 2026-12-26
- **Owner:** `@lebedevilya` with Antigravity
- **Branch:** `research/frequency-precision-law`

## Scientific Question

In human speech and animal vocalizations, two opposing frequency–variability laws are proposed:

1. **Motor-practice law (negative correlation):** Frequently produced vocal types are rehearsed more often and should show *higher timing precision* (smaller within-type variability).
2. **Phonetic-reduction / articulatory-broadening law (positive correlation):** Frequently produced vocal types undergo reduction across diverse contexts and callers, yielding *broader within-type timing spread*.

Across **11 sperm whale cohorts spanning 3 oceans** — 7 Pacific clans (`S02`: `FP`, `PALI`, `PO`, `REG`, `RI`, `SH`, `SI`), 2 Mediterranean regions (`S782M`: `BAL`, `HEL`), and 2 Eastern Caribbean clans (`S01`: `EC1`, `EC2`) — does coda-type usage frequency (`ln_count` primary; `date_prevalence` secondary) negatively or positively correlate with **equal-sample rarefied** within-type timing variability:

- **(a) Tempo spread:** rarefied `MAD(ln Duration)`
- **(b) Rhythm-shape spread:** rarefied mean pairwise Euclidean (L2) distance of relative ICI vectors

after controlling for click count (`nclicks`) and mean log-duration (`mean_ln_dur`)?

Close repository context: [worn-words](../../theories/failed/worn-words.md) tested whether shared types are *shorter* in clans where they are more common; [weber-all-clans](../../theories/failed/weber-all-clans.md) and [weber-mediterranean](../../theories/current/weber-mediterranean.md) tested fixed-ms vs. fixed-% within-group click scatter. None tested whether within-type tempo and rhythm-shape precision scale with type usage frequency across all three oceans under equal-sample rarefaction.

## Pinned Inputs (never redistributed)

| Source ID | File (outside git) | SHA-256 | Cohorts |
| --- | --- | --- | --- |
| [S02](../../SOURCES.md#s02-pacific-codas) | `pacific_coda_data.csv` | `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf` | 7 Pacific clans: `FP`, `PALI`, `PO`, `REG`, `RI`, `SH`, `SI` |
| [S782M](../../SOURCES.md#s782m-mediterranean-dialects) | `data_MedSpermWhales_AnalysedCodas.csv` | `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71` | 2 Mediterranean regions: `BAL`, `HEL` |
| [S01](../../SOURCES.md#s01-dominica-dialogues) | `DominicaCodas.csv` | `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45` | 2 Caribbean clans: `EC1`, `EC2` |

Metadata checked prior to freezing: file SHA-256 digests, column headers, corpus-hygiene row counts (`tools/check_corpus_hygiene.py`), distinct cohort labels, and click-count ranges. No timing spreads, frequencies per type, or correlations were computed prior to this commit.

## Eligibility & Hygiene Filters (fixed before scoring)

Applied uniformly across all three catalogues (matching repository hygiene standards in `tools/check_corpus_hygiene.py`):

1. **Valid calendar date:**
   - `S02`: strict `YYYY-MM-DD` parsed via `datetime.date`.
   - `S782M`: constructed from integer `(year, month, day)` via `datetime.date(y, m, d).isoformat()`.
   - `S01`: parse both `dd/mm/yyyy` and `dd-mm-yyyy` mixed formats strictly via `datetime.date(y, m, d).isoformat()`.
2. **Cohort membership:**
   - `S02`: `clan_name` in `{"FP", "PALI", "PO", "REG", "RI", "SH", "SI"}` (excludes `#N/A` and empty).
   - `S782M`: `loc` in `{"BAL", "HEL"}` AND `codacontam.strip().lower() == "clean"`.
   - `S01`: `Clan` in `{"EC1", "EC2"}`.
3. **Valid coda type:** non-empty `coda_type` / `codatype` / `CodaType`, excluding `NA`, `#N/A`, `UNK`, `NOISE`, and any label ending with `-NOISE` (case-insensitive).
4. **Click count & ICIs:** integer `nclicks >= 3` (`m = nclicks - 1 >= 2` gaps, required so relative ICI vectors have at least 2 coordinates and non-trivial shape variance). All `m` values `ICI1..ICI_m` must be finite floats `>= 0.015 s` (`15 ms`). Call duration is defined directly as $D_i = \sum_{k=1}^{m} \text{ICI}_{i,k}$ (seconds) so tempo and relative ICIs are strictly consistent.
5. **Exact / near-duplicate removal:** Within each `(date, cohort, nclicks)` bucket in file order, retain a call only if its maximum absolute ICI difference to every previously retained call in that bucket exceeds `0.002 s` (`2 ms`).
6. **Coda-type unit:** Within each cohort, a coda type is keyed by `(coda_type, nclicks)` so every call in a unit shares the same vector dimension $m$. A type is **eligible** if it has `n >= 15` kept calls. A cohort is **eligible for partial correlation** if it has at least `5` eligible types ($T_c \ge 5$, leaving $\text{df} = T_c - 4 \ge 1$ after 2 covariates).

## Predictors, Covariates & Rarefied Variability Measures

For each eligible type $t = (\text{coda\_type}, \text{nclicks})$ in cohort $c$ with $n_t \ge 15$ kept calls:

- **Primary predictor (`ln_count`):** $X_1(t) = \ln(n_t)$.
- **Secondary predictor (`date_prevalence`):** $X_2(t) = d_t / D_c$, where $d_t$ is the number of unique kept recording dates on which type $t$ appears and $D_c$ is the total number of unique kept recording dates in cohort $c$.
- **Covariates:** click count $N_t = \text{nclicks}$ and mean log-duration $\bar{\ell}_t = \frac{1}{n_t} \sum_{i=1}^{n_t} \ln(D_i)$.
- **Equal-sample rarefaction (`k = 10`, `R = 200`, seed `20261226`):**
  - Eliminates finite-sample variance/order-statistic bias between rare ($n = 15$) and common ($n > 1000$) types.
  - Initialize one `random.Random(20261226)` per cohort; iterate over eligible types in sorted `(coda_type, nclicks)` order and draw `R = 200` without-replacement subsamples of exact size `k = 10` (`rng.sample(indices, 10)`).
  - In each subsample $S_r$ ($|S_r| = 10$):
    - **Tempo spread (`tempo_mad`):**
      $$\text{MAD}_r = 1.4826 \times \text{median}_{i \in S_r}\big(|\ln D_i - \text{median}_{j \in S_r}(\ln D_j)|\big)$$
    - **Rhythm-shape spread (`rhythm_l2`):**
      With relative ICI vector $u_i = (\text{ICI}_{i,1}/D_i, \dots, \text{ICI}_{i,m}/D_i)$,
      $$\text{L2}_r = \frac{2}{k(k-1)} \sum_{1 \le i < j \le k} \|u_i - u_j\|_2$$
  - Average across the `200` draws to obtain $Y_{\text{tempo}}(t)$ and $Y_{\text{rhythm}}(t)$.

## Statistical Analysis & Controls

1. **Within-cohort partial correlation:** For each eligible cohort $c$, residualize $X$ and $Y$ via ordinary least squares on `[1, nclicks, mean_ln_dur]` and compute the Pearson correlation $r_{\text{partial}}(c)$ of the residuals. Also report unadjusted Pearson $r$ and Spearman $\rho$ for transparency.
2. **Within-cohort frequency permutation (`B = 999` draws):** Using `random.Random(20261226)` per cohort, generate `999` independent permutations of the type-frequency vector $X$ across the $T_c$ eligible types (holding $Y$, `nclicks`, and `mean_ln_dur` fixed) and recompute $r_{\text{partial}}^{(b)}(c)$. Two-sided permutation $p$-value:
   $$p_{\text{perm}}(c) = \frac{1 + \#\{b : |r_{\text{partial}}^{(b)}(c)| \ge |r_{\text{partial}}(c)|\}}{1000}$$
3. **Cross-cohort synthesis (across all eligible cohorts):**
   - **Sign-consistency test:** Exact two-sided binomial test on the count of cohorts with $r_{\text{partial}}(c) > 0$ vs. $< 0$ under $p_0 = 0.5$.
   - **Cross-cohort mean $r_{\text{partial}}$ and permutation $p$-value:** Mean of $r_{\text{partial}}(c)$ across eligible cohorts, tested against the `999` draw-matched cross-cohort means $\bar{r}^{(b)} = \frac{1}{C} \sum_c r_{\text{partial}}^{(b)}(c)$ (two-sided $p_{\text{meta}}$). Also report ocean-level means (Pacific 7 clans, Mediterranean 2 regions, Caribbean 2 clans).
4. **Date-balanced rarefaction sensitivity check (pre-registered secondary control):** To test whether single-recording/bout autocorrelation drives within-type spread, restrict to types observed on at least `5` distinct dates, draw `R = 200` subsamples of `k = 5` calls (1 random call per date from `5` randomly chosen dates, seed `20261226`), and recompute $r_{\text{partial}}$ for `ln_count` vs. `tempo_mad` and `rhythm_l2` in cohorts with $\ge 5$ qualifying types.

## Pre-registered Decision Rule

Evaluated separately for **(a) Tempo spread (`tempo_mad`)** and **(b) Rhythm-shape spread (`rhythm_l2`)** on primary predictor `ln_count`:

- **`MOTOR_PRACTICE` (negative law):** Cross-cohort mean $r_{\text{partial}} < -0.15$, two-sided cross-cohort permutation $p_{\text{meta}} < 0.05$, exact two-sided sign test $p_{\text{sign}} < 0.05$ (at least 9/11 negative when all 11 cohorts are eligible), all 3 ocean means $< 0$, AND secondary predictor `date_prevalence` shows the same negative cross-cohort direction ($p_{\text{meta}} < 0.05$).
- **`PHONETIC_REDUCTION` (positive law):** Symmetric positive criteria: cross-cohort mean $r_{\text{partial}} > +0.15$, $p_{\text{meta}} < 0.05$, $p_{\text{sign}} < 0.05$ (at least 9/11 positive), all 3 ocean means $> 0$, AND `date_prevalence` shows the same positive cross-cohort direction ($p_{\text{meta}} < 0.05$).
- **`NULL_OR_MIXED`:** Otherwise.

If both outcomes fail to meet either directional law (or split without a consistent mechanism), the report is placed in `theories/failed/frequency-precision-law.md`. If at least one outcome meets a directional law across all 3 oceans, we still explicitly note the clustering circularity caveat and evaluate whether placement belongs in `theories/current/` (with explicit caveat) or `theories/failed/`.

## Strongest Competing Explanation: Coda-Type Clustering Circularity Caveat

Even if a strong cross-ocean correlation is observed, **coda types in `S02`, `S782M`, and `S01` are outputs of clustering/classification pipelines on ICI vectors** (e.g., OPTICS, k-means, hierarchical clustering, or supervised/manual assignment):

- **Artificial positive correlation (broad common types):** Density-based or centroid clusters naturally grow wider in ICI space when they contain hundreds or thousands of calls (capturing peripheral variants or merging adjacent sub-modes), whereas rare types with $n = 15$–$30$ only pass cluster-formation thresholds if their calls are tightly packed.
- **Artificial negative correlation (tight common types):** Conversely, rare/residual labels can act as catch-all bins for stray or noisy calls, inflating rare-type spread relative to well-defined common archetypes.

Therefore, any correlation found in these catalogues measures **as-classified within-type timing spread vs. catalogue frequency**, not unconfounded biological motor practice or phonetic reduction, unless replicated on cluster-free acoustic neighbourhoods or individually tracked callers.

## Independent Verification

A standalone stdlib-only `experiments/frequency-precision-law/check.py` (with **zero imports from `score.py`**) will independently parse all three pinned CSVs, verify SHA-256 digests, recompute all cohort counts, rarefied spreads, partial correlations, permutation $p$-values, sign-test $p$-values, and date-balanced sensitivity checks, and assert agreement with `experiments/frequency-precision-law/results.json` (`CHECK PASS`).
