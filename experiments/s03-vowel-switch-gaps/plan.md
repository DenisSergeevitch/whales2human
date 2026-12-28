# Pre-registered Plan: Within-Coda Vowel-Switch Localization Across Rhythm Gaps in 2023 Galápagos Codas (`S03`)

- **Status:** Exploratory reanalysis of a familiar public catalogue ([S03](../../SOURCES.md#s03-galapagos-codas), Gašper Beguš 2026, previously analyzed in [T-560](../../theories/failed/prefix-mix.md), [T-639](../../theories/current/spectral-step.md), and [T-769](../../theories/current/dayvoice.md)). Describes within-caller acoustic/timing co-occurrence, not receiver behavior.
- **Label caveat:** Per-click labels (`a`, `i`) in `autovpkcodastr` are **auto-classified spectral vowel labels** from the deposited table, not ground-truth vocal-tract or anatomical articulatory measurements. Any gap-duration or edge-localization pattern could reflect acoustic/spectral estimation artifacts (e.g., overlapping reverberation at short ICIs, signal-to-noise shifts at coda boundaries, or classifier sensitivity to click spacing) as well as biological production structure.
- **Date frozen:** 2026-12-26 (committed in its own standalone commit before any scoring script is written or executed).
- **Owner:** @lebedevilya with Antigravity.

## Question

In mixed-vowel sperm whale codas from the 2023 Galápagos catalogue `S03`, do click-to-click spectral vowel switches (`s[k] != s[k+1]`) occur:

1. Across **longer inter-click intervals** (`mean(ln ICI_switch) - mean(ln ICI_nonswitch)`), and/or
2. Preferentially at **coda edges** (first gap `ICI_1` or last gap `ICI_m` vs interior gaps `ICI_2 .. ICI_{m-1}`),

compared to exact within-coda vowel-string permutations that preserve every coda's exact click count, `a`/`i` composition, and `ICI` vector?

**Strongest competing explanations:**
- **Terminal lengthening (`T-1762`):** Sperm whale codas frequently have a lengthened final gap (`ICI_m`). If vowel switches occur disproportionately at the final click (e.g., terminal acoustic decay or classifier mismatch on the last click), raw pooled `mean(ln ICI_switch) - mean(ln ICI_nonswitch)` and edge switch rates would both inflate without any general rhythm-gap coupling. We guard against this explicitly by dropping `ICI_m` in our **terminal-gap exclusion guard**.
- **Length/composition Simpson's paradox:** Shorter codas and more balanced `a`/`i` codas have higher marginal switch probabilities `2 * n_a * n_i / (n * (n - 1))`. If they also differ in mean tempo, raw pooled `mean(ln ICI_switch) - mean(ln ICI_nonswitch)` can be non-zero even when switch positions are uniformly random within each coda. We guard against this via (i) exact within-coda vowel-string permutations (measuring excess over the permutation null mean $\mu_{\text{perm}}$) and (ii) within-coda centered log-ICI residuals ($z_{i,k} = \ln \text{ICI}_{i,k} - \overline{\ln \text{ICI}}_i$).
- **Recording-date clustering & acoustic artifacts:** Busy recording dates or repeated near-duplicate detections could dominate pooled statistics. We apply a `<= 2 ms` within-`(date, nClicks)` deduplication filter and use equal-date weighting with date-cluster bootstrap 95% CIs.

## Pinned Input (never redistributed)

- **`S03`:** `codasp.galapagos.20260423.csv` (Gašper Beguš, OSF `xbaur`) — SHA-256 `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d`.
- Columns read: `codanum`, `autovpkcodastr`, `autovbycoda`, `mismatchN`, `date`, `ICI1..ICI25`.

## Eligibility, Hygiene & Deduplication Rules (fixed before scoring)

Every row in `codasp.galapagos.20260423.csv` (1-indexed CSV data rows) is screened in order:

1. **Date:** `date` (stripped) must be an 8-digit string `YYYYMMDD` representing a valid calendar date via `datetime.date(y, m, d)`, normalized to ISO `YYYY-MM-DD`. Invalid/missing dates are dropped.
2. **ICIs (`ICI1..ICI25`):** Read `ICI1` through `ICI25` sequentially. Require a contiguous prefix of $m \ge 2$ non-empty, finite floating-point values followed only by empty cells (any internal blank or non-numeric value drops the row). Every gap must satisfy `0.015 <= ICI_j <= 5.0` seconds. Define `nClicks = m + 1` (so `nClicks >= 3`).
3. **Vowel string (`autovpkcodastr`):** Strip whitespace and lowercase. Require `len(autovpkcodastr) == nClicks` and all characters in `{'a', 'i'}`. Rows failing length or alphabet checks are dropped.
4. **Within-`(date, nClicks)` `<= 2 ms` deduplication:** Applied to all rows passing steps 1–3, in original CSV row order. Within each `(iso_date, nClicks)` bucket, a row is dropped as a duplicate if any previously kept row in the same bucket satisfies $\max_{j=1..m} |\text{ICI}_j - \text{ICI}^{\text{kept}}_j| \le 0.002\text{ s}$. First occurrence in CSV order is kept.
5. **Mixed-vowel filter:** Keep deduplicated codas containing **both** `'a'` and `'i'` (`'a' in s and 'i' in s`). (Pure `'a'` and pure `'i'` codas have zero switches under all permutations and are excluded from scoring; their counts are reported in the hygiene accounting.)
6. **Deterministic ordering:** Sort qualifying mixed-vowel codas by `(iso_date, csv_row_index)` before running permutations and bootstraps.

We also log diagnostic cross-tabulations of `autovbycoda` and `mismatchN` on the qualifying mixed-vowel set.

## Primary & Secondary Metrics

For each qualifying mixed-vowel coda $i$ with `nClicks` $= n_i \ge 3$, $m_i = n_i - 1 \ge 2$ gaps $g_{i,0}, \dots, g_{i,m_i-1}$ (`ICI1..ICI_m`), and vowel string $s_i[0..n_i-1]$:
- Gap $k \in \{0, \dots, m_i - 1\}$ is a **switch gap** if `s_i[k] != s_i[k+1]` ($\text{sw}_{i,k} = 1$), else a **non-switch gap** ($\text{sw}_{i,k} = 0$).
- Within-coda centered log-ICI: $z_{i,k} = \ln(g_{i,k}) - \frac{1}{m_i}\sum_{j=0}^{m_i-1}\ln(g_{i,j})$.

### 1. Switch vs Non-Switch Log-ICI Gap Difference (Primary Hypothesis A)

- **Raw pooled gap difference:**
  $$\Delta_{\text{lnICI}}^{\text{pool}} = \text{mean}\{\ln g_{i,k} : \text{sw}_{i,k}=1\} - \text{mean}\{\ln g_{i,k} : \text{sw}_{i,k}=0\}$$
- **Equal-date mean (primary summary):** For each qualifying date $d$ having at least 1 switch gap and at least 1 non-switch gap, compute $\Delta_{\text{lnICI}, d} = \text{mean}_{d}(\ln g_{\text{switch}}) - \text{mean}_{d}(\ln g_{\text{nonswitch}})$, then average equally across all qualifying dates $d = 1 \dots D$:
  $$\bar{\Delta}_{\text{lnICI}}^{\text{date}} = \frac{1}{D}\sum_{d=1}^{D} \Delta_{\text{lnICI}, d}$$
- **Within-coda centered log-ICI difference (secondary composition-free control):** Identical pooled and equal-date formulas computed on $z_{i,k}$ ($\Delta_{\text{lnICI,centered}}^{\text{pool}}$, $\bar{\Delta}_{\text{lnICI,centered}}^{\text{date}}$).

### 2. Coda-Edge vs Interior Switch Localization (Primary Hypothesis B)

Restricted to qualifying mixed-vowel codas with `nClicks >= 4` ($m_i \ge 3$ gaps, so every coda has both edge gaps $\{0, m_i - 1\}$ and at least one interior gap $\{1, \dots, m_i - 2\}$):
- **Edge switch-rate excess:** $\Delta_{\text{edge}} = p_{\text{edge}} - p_{\text{int}}$, where $p_{\text{edge}}$ is the switch fraction over gaps $k \in \{0, m_i - 1\}$ and $p_{\text{int}}$ is the switch fraction over gaps $k \in \{1, \dots, m_i - 2\}$.
- **Decomposed edges:** opening-edge excess $\Delta_{\text{first}} = p_{\text{first}} - p_{\text{int}}$ (`k = 0` vs interior) and closing-edge excess $\Delta_{\text{last}} = p_{\text{last}} - p_{\text{int}}$ (`k = m_i - 1` vs interior).
- Computed both **pooled** and **equal-date** (averaged equally across all dates containing at least one `nClicks >= 4` mixed coda).

### 3. Terminal-Gap Exclusion Guard (Mandatory Control b)

Drop the final gap `ICI_m` ($k = m_i - 1$) from every coda to prevent `T-1762` terminal lengthening from confounding either metric:
- **Non-terminal log-ICI gap difference ($\Delta_{\text{lnICI,no-last}}$):** Recompute pooled and equal-date $\Delta_{\text{lnICI}}$ (and within-coda centered $\Delta_{\text{lnICI,centered,no-last}}$, centered over non-terminal gaps $0 \dots m_i - 2$ for `nClicks >= 4` codas) using only gaps $k \in \{0, \dots, m_i - 2\}$.
- **Non-terminal opening-edge excess ($\Delta_{\text{first,no-last}}$):** Identical to $\Delta_{\text{first}} = p_{\text{first}} - p_{\text{int}}$ on `nClicks >= 4` codas (which uses zero information from `ICI_m`).

### 4. Secondary Diagnostics

- Transition-direction breakdown: mean $\ln \text{ICI}$ for `a->i`, `i->a`, `a->a`, and `i->i` gaps (full and non-terminal).
- Length strata: `nClicks == 3`, `4 <= nClicks <= 5`, and `nClicks >= 6`.
- Leave-one-date-out (LODO) sensitivity range for equal-date primary metrics, and per-date table.

## Inference Controls (fixed before scoring)

1. **Exact within-coda vowel-string permutation (`B = 999`, seed `20261226`):**
   - In each draw $b = 1 \dots 999$, independently apply Fisher–Yates shuffle (`rng.shuffle`) to the character list of `autovpkcodastr` within each qualifying coda (iterated in `(iso_date, csv_row_index)` order). This preserves exact `nClicks`, exact `a`/`i` counts, exact `ICI` vector, and exact date membership of every coda.
   - Recompute all pooled, equal-date, non-terminal, centered, and edge metrics on each permuted draw.
   - For every metric $T$, compute permutation null mean $\mu_{\text{perm}}$, permutation-adjusted excess $T_{\text{adj}} = T_{\text{obs}} - \mu_{\text{perm}}$, and two-sided $p$-value:
     $$p_{\text{perm}} = \frac{1 + \#\{b : |T_b - \mu_{\text{perm}}| \ge |T_{\text{obs}} - \mu_{\text{perm}}|\}}{B + 1}$$
   - Note: for date-level metrics where a permuted draw leaves a date with 0 non-switch gaps (possible only on dates with exclusively `aia`-like 3-click codas), that date is skipped in that draw and the equal-date mean is taken over remaining defined dates.
2. **Equal-date cluster bootstrap (`B = 999`, seed `20261226`):**
   - Resample the $D$ qualifying dates with replacement (`B = 999` draws, `rng.choices(dates, k=D)`).
   - For each draw, compute the equal-date mean of the pre-computed date-level metrics (including both raw $\Delta_{\text{lnICI}, d}$ and date-level permutation-adjusted $\Delta_{\text{lnICI}, d} - \mu_{\text{perm}, d}$, where $\mu_{\text{perm}, d}$ is the mean of date $d$'s metric across the 999 within-coda permutations).
   - Compute 95% percentile CIs using linear interpolation at `q = 0.025` and `q = 0.975` on the sorted `B = 999` bootstrap draws (`pos = q * (B - 1)`).

## Pre-registered Decision Rule & Report Routing

- **Hypothesis A (Switch Gap Duration):**
  - `LONGER_SWITCH_GAPS`: equal-date permutation-adjusted $\bar{\Delta}_{\text{lnICI}}^{\text{date}} - \mu_{\text{perm}} > 0$ with $p_{\text{perm}} < 0.01$ and 95% date-bootstrap CI excluding `0` above, **AND** terminal-gap exclusion guard $\bar{\Delta}_{\text{lnICI,no-last}}^{\text{date}} - \mu_{\text{perm}} > 0$ with $p_{\text{perm}} < 0.05$ and 95% date-bootstrap CI excluding `0` above.
  - `SHORTER_SWITCH_GAPS`: symmetric negative criteria (`< 0`, same $p$ and CI gates).
  - `TERMINAL_CONFOUNDED`: full-coda equal-date metric passes $p_{\text{perm}} < 0.01$ and 95% CI excluding `0`, but terminal-gap exclusion guard fails.
  - `NULL`: otherwise.
- **Hypothesis B (Edge Localization, `nClicks >= 4`):**
  - `EDGE_LOCALIZED`: equal-date $\bar{\Delta}_{\text{edge}}^{\text{date}}$ has $p_{\text{perm}} < 0.01$ and 95% date-bootstrap CI excluding `0`, **AND** opening-edge $\bar{\Delta}_{\text{first}}^{\text{date}}$ has the same sign with $p_{\text{perm}} < 0.05$ and 95% CI excluding `0`.
  - `CLOSING_EDGE_ONLY`: full-coda $\bar{\Delta}_{\text{edge}}^{\text{date}}$ passes $p_{\text{perm}} < 0.01$ and 95% CI excluding `0`, but opening-edge $\bar{\Delta}_{\text{first}}^{\text{date}}$ fails (showing localization is restricted to the closing gap `ICI_m`).
  - `NULL`: otherwise.
- **Report destination:**
  - `theories/current/s03-vowel-switch-gaps.md` if either Hypothesis A or Hypothesis B is non-`NULL` (`LONGER_SWITCH_GAPS`, `SHORTER_SWITCH_GAPS`, `TERMINAL_CONFOUNDED`, `EDGE_LOCALIZED`, or `CLOSING_EDGE_ONLY`).
  - `theories/failed/s03-vowel-switch-gaps.md` if **both** Hypothesis A and Hypothesis B are `NULL`.

## Independent Verification

A standalone stdlib-only `experiments/s03-vowel-switch-gaps/check.py` (with **zero** imports from `score.py`) will independently verify the input SHA-256, all row/hygiene/dedup counts, every primary/secondary/terminal-excluded metric, permutation $p$-values, equal-date cluster bootstrap 95% CIs, LODO ranges, and verdict logic, printing `CHECK PASS`.
