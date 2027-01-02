# Pre-Registered Plan: Within-Coda Log-ICI Quadratic Curvature Across Click Positions (`5 <= n <= 10`)

- **Status:** Pre-registered exploratory reanalysis of five familiar public catalogues (`S02`, `S782M`, `S01`, `S03`, `S19A`). **Not** an independent biological replication on new recordings and **not** evidence of listener response, caller intent, or linguistic encoding. Leaves `README.md` (discovery table) and `assets/progress.json` unchanged.
- **Date frozen:** 2027-01-02 (committed alone in its own standalone commit before writing or running any scoring code).
- **Owner:** `@lebedevilya` with Antigravity.

---

## 1. Scientific Question & Framing

Prior cross-ocean work ([T-1762](../../theories/current/rhythm-universals.md), [T-2471](../../theories/failed/interior-coda-deceleration.md), [T-5002](../../theories/current/coda-duration-allometry.md), [T-5003](../../theories/failed/terminal-gap-ratio-scaling.md)) examined total coda duration, interior linear slope, and terminal-gap lengthening across sperm whale coda catalogues. Here we test a distinct within-coda geometric property: **second-order (quadratic) curvature of log inter-click intervals across click positions**, orthogonal to both baseline tempo (constant) and linear acceleration/deceleration (linear trend).

For any eligible coda with $5 \le n \le 10$ clicks ($m = n - 1 \in \{4, 5, 6, 7, 8, 9\}$ inter-click intervals $\text{ICI}_1, \dots, \text{ICI}_m$), define log-intervals $y_k = \ln(\text{ICI}_k)$ for $k = 1, \dots, m$.

### Orthogonal Quadratic Contrast Formula

On any contiguous position grid $k = 1, \dots, L$ ($L \ge 3$), define centered position $u_k$, unit-interval rescaled position $t_k \in [-1, +1]$, and the orthogonalized quadratic regressor $q_k^{(L)}$:

$$u_k = k - \frac{L + 1}{2}, \qquad t_k = \frac{2 u_k}{L - 1} \in [-1, +1],$$

$$q_k^{(L)} = t_k^2 - \frac{1}{L}\sum_{j=1}^L t_j^2 = \left(\frac{2}{L - 1}\right)^2 \left(u_k^2 - \frac{L^2 - 1}{12}\right).$$

Because the grid is symmetric around zero, $\sum_{k=1}^L q_k^{(L)} = 0$ and $\sum_{k=1}^L t_k q_k^{(L)} = 0$ (exact orthogonality to constant and linear terms). Define the **log-ICI quadratic curvature** $\kappa_L$ as the exact OLS quadratic coefficient on $t_k^2$:

$$\kappa_L(y_1, \dots, y_L) = \frac{\sum_{k=1}^L q_k^{(L)} y_k}{\sum_{k=1}^L \left(q_k^{(L)}\right)^2}.$$

- **Exact parabolic calibration:** Whenever $y_k = a + b t_k + c t_k^2$, $\kappa_L(y) = c$ identically for every $L \ge 3$.
- **Physical interpretation (tempo- and trend-invariant):**
  - $\kappa_L > 0$: **U-shaped bowing** (opening and closing intervals longer than linear interpolation, middle intervals compressed);
  - $\kappa_L < 0$: **inverted-U arching** (edges shorter than linear interpolation, middle intervals stretched);
  - $\kappa_L = 0$: constant isochrony or pure log-linear geometric acceleration/deceleration.
- **Concrete closed forms:**
  - $L = 3$: $\kappa_3(y_1, y_2, y_3) = \frac{1}{2}(y_1 + y_3) - y_2 = \ln\!\big(\sqrt{\text{ICI}_1 \text{ICI}_3} / \text{ICI}_2\big)$.
  - $L = 4$: $\kappa_4(y_1, y_2, y_3, y_4) = \frac{9}{8}\!\left(\frac{y_1 + y_4}{2} - \frac{y_2 + y_3}{2}\right)$.

### Two Paired Primary Endpoints (Full vs. Interior-Only)

To test whether any cross-ocean curvature is merely driven by the final inter-click interval ($\text{ICI}_m$) or reflects an **interior bow** across earlier clicks, we evaluate two paired endpoints on every eligible coda (`5 <= n <= 10`, $m \ge 4$):

1. **Full-coda curvature ($\kappa_{\text{full}}$):** $\kappa_m(\ln \text{ICI}_1, \dots, \ln \text{ICI}_m)$ across all $k = 1 \dots m$ ($m \in \{4, \dots, 9\}$).
2. **Interior-only curvature ($\kappa_{\text{int}}$):** $\kappa_{m-1}(\ln \text{ICI}_1, \dots, \ln \text{ICI}_{m-1})$ across $k = 1 \dots m - 1$ ($m - 1 \in \{3, \dots, 8\}$), **excluding the terminal gap $\text{ICI}_m$**.

Because at $n = 5$ ($m = 4$) the interior prefix has $m - 1 = 3$ gaps whereas at $n \ge 6$ ($m \ge 5$) the interior prefix has $m - 1 \ge 4$ gaps (matching the $L \ge 4$ floor of $\kappa_{\text{full}}$), we additionally pre-register an **`N_GE_6` sensitivity** (`6 <= n <= 10`) comparing $\kappa_{\text{full}}$ and $\kappa_{\text{int}}$ on the same $n \ge 6$ codas, plus per-$n$ (`n = 5..10`) breakdowns.

### Strongest Competing Explanations & Pre-Registered Guards

1. **Terminal-gap artifact:** If sperm whale codas have near-constant or log-linear interior intervals followed by a lengthened (or shortened) final pause $\text{ICI}_m$, $\kappa_{\text{full}}$ will show positive (or negative) quadratic curvature even though interior gaps are flat ($\kappa_{\text{int}} \approx 0$). Comparing $\kappa_{\text{full}}$ directly against $\kappa_{\text{int}}$ (and `N_GE_6`) separates terminal-gap leverage from genuine interior curvature.
2. **Coda-type / regular vs. non-regular mixture:** Isochronous/regular codas (`max(ICI) / min(ICI) < 1.3`) have near-zero variance by definition, whereas uneven codas (`max(ICI) / min(ICI) >= 1.3`, e.g., `1+1+3` or `2+3`) drive rhythmic asymmetry. We pre-register an explicit **`REGULAR_ONLY` vs. `NON_REGULAR_ONLY`** breakdown (`max(ICI) / min(ICI) < 1.3` vs. `>= 1.3`) for both $\kappa_{\text{full}}$ and $\kappa_{\text{int}}$.
3. **Date / encounter clustering & dominant-date leverage:** Correlated codas on a dense recording day (such as `S02_REG` `2000-04-09`) can dominate coda-level averages. All primary cohort estimates weight **every canonical ISO date equally** ($\hat{\theta}_c = \frac{1}{D_c}\sum_d \bar{\kappa}_{c,d}$), use **date-cluster bootstrap 95% CIs**, **within-date sign-flip tests**, **leave-one-date-out (LODO)** checks, and an explicit **`S02_REG_OMIT_2000_04_09`** sensitivity.
4. **Coarse 5 ms / 12.5 ms timing grids in `S02` (1992–1993):** Early 1992–1993 Pacific records include coarse-stepped ICIs ([T-3399](../pacific-steps/README.md)). We pre-register both **`S02_FINE_GRID`** and **`S02_POST1993`** (`date >= 1994-01-01`).
5. **Cross-catalogue duplicates, Mediterranean repeats & tag-off contamination:**
   - `S782M`: exclude **all 33 `T-3340` repeated `codanum` second copies** listed in [`SOURCES.md`](../../SOURCES.md#s782m-mediterranean-dialects) as the **primary clean cohort** (followed by exact deduplication).
   - `S01` & `S19A`: deduplicate cross-tag pairs via [`tools/coda-pairs.csv`](../../tools/coda-pairs.csv) ([T-3074](../../tools/coda-pairs.md)), enforce `sw106a < 30,625 s` ([`tools/s06.py`](../../tools/s06.py)), keep `S19A_FOCAL` strictly outside the 12-cohort meta-analysis, frame `Focal` strictly as a table-level annotation role, and run **`S19A_FOCAL_DROP_BOTH`** on dual-focal pairs.
6. **Few-group meta-analysis anti-conservatism:** Standard DerSimonian-Laird Wald CIs (`±1.96 SE`) can be anti-conservative with `K = 12` (or fewer) heterogeneous cohorts ([`experiments/few-group-intervals/`](../few-group-intervals/README.md)). We therefore pre-register **Hartung-Knapp-Sidik-Jonkman (HKSJ) truncated CIs and $t$-tests** alongside DerSimonian-Laird RE as part of the primary verdict gate and report `K = 6` (combining the 7 Pacific clans) and `K = 4` (catalogue-level) Hartung-Knapp sensitivities.

---

## 2. Pinned Inputs (Never Redistributed)

All five CSV files are read locally from a user-supplied `--data-dir` (default `~/whales2human-inputs`, never committed to Git) and verified byte-for-byte via SHA-256 before parsing:

| Source ID | Relative Path | Pinned SHA-256 | Cohorts | Credit / Ledger |
| --- | --- | --- | --- | --- |
| `S02` | `S02/pacific_coda_data.csv` | `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf` | 7 Pacific clans (`REG`, `SH`, `FP`, `PALI`, `PO`, `RI`, `SI`) | [S02 Pacific codas](../../SOURCES.md#s02-pacific-codas) (Hersh et al. 2022) |
| `S782M` | `S782M/data_MedSpermWhales_AnalysedCodas.csv` | `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71` | 2 Mediterranean regions (`BAL`, `HEL`) | [S782M Mediterranean dialects](../../SOURCES.md#s782m-mediterranean-dialects) (**Hersh et al. 2026 and the Balearic and Hellenic survey teams, CC BY-SA 4.0**) |
| `S01` | `S01/DominicaCodas.csv` | `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45` | 2 Dominica clans (`EC1`, `EC2`) | [S01 Dominica dialogues](../../SOURCES.md#s01-dominica-dialogues) (Sharma et al. 2024; DSWP) |
| `S03` | `S03/codasp.galapagos.20260423.csv` | `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d` | 1 Galápagos 2023 cohort (`S03_GAL`) | [S03 Galapagos codas](../../SOURCES.md#s03-galapagos-codas) (Beguš 2026) |
| `S19A` | `S19A/dswp-2014-2016-retagged-maor-2025.csv` | `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` | 1 Dominica focal validation (`S19A_FOCAL`) | [S19A Retagged deployment](../../SOURCES.md#s19a-retagged-deployment) (**Maor Assayag, Shane Gero, Orr Paradise & Roee Diamant 2026**, *Bioacoustics*; DSWP) |

Cross-tag duplicate register: [`tools/coda-pairs.csv`](../../tools/coda-pairs.csv) (pinned SHA-256 `61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b`).

### Cohort Set & Non-Overlap

- **Primary non-overlapping cross-ocean set (`12` cohorts, canonical indices `0..11`):**
  `S02_REG`, `S02_SH`, `S02_FP`, `S02_PALI`, `S02_PO`, `S02_RI`, `S02_SI`, `S782M_BAL`, `S782M_HEL`, `S01_EC1`, `S01_EC2`, `S03_GAL`.
- **Separate focal validation cohort (canonical index `12`, excluded from 12-cohort meta-analysis):**
  `S19A_FOCAL` (Dominica 2014–2016 DTAG rows with `Focal == 1.0`, overlapping `S01` on 2014–2016 calendar dates; `Focal` is used strictly as a table-level annotation role).

---

## 3. Eligibility, Hygiene & Deduplication Rules (Fixed Before Scoring)

Read every CSV with `encoding="utf-8-sig"`.

1. **Common interval rules (`5 <= n <= 10`, $m = n - 1 \in \{4, \dots, 9\}$):**
   - `n` must be an exact integer with `5 <= n <= 10`.
   - All required intervals `ICI1 .. ICI_m` must parse as finite floats `>= 0.015 s`.
   - Any trailing interval column beyond `ICI_m` (up to `ICI30` in `S02`, `ICI9` in `S782M`/`S01`, `ICI25` in `S03`, `ICI40` in `S19A`) that is non-empty and parses as non-zero (`abs(val) > 0`) rejects the row (`trailing_ici`).

2. **Catalogue-specific parsing & deduplication:**
   - **`S02` (`pacific_coda_data.csv`):**
     - Require `date.strip()` to parse strictly as 10-char ISO `YYYY-MM-DD` (`datetime.date.fromisoformat`, excluding year-only strings like `1992`).
     - Require `clan_name.strip()` in `{"REG", "SH", "FP", "PALI", "PO", "RI", "SI"}`.
     - Require integer `5 <= nclicks <= 10` and integer `coda_type` (reading `coda_number` as text per `SOURCES.md`, not dropping prefixed IDs like `TON0001`/`WatGal001`).
     - **Exact dedup:** Within `(cohort, iso_date, nclicks)`, collapse exact duplicate ICI vectors using `tuple(round(x, 6) for x in icis)`, retaining the first row in CSV order.
   - **`S782M` (`data_MedSpermWhales_AnalysedCodas.csv`):**
     - Require `codacontam.strip().lower() == "clean"`.
     - Parse integer `(year, month, day)` into valid `datetime.date(y, m, d).isoformat()`.
     - Require `loc.strip() in {"BAL", "HEL"}` and integer `5 <= nclicks <= 10`.
     - **MANDATORY primary `T-3340` exclusion:** Exclude all `33` repeated `codanum` second copies listed in [`SOURCES.md`](../../SOURCES.md#s782m-mediterranean-dialects) (`135..148, 278, 279, 1029, 1030, 1032..1038, 2976, 3090..3092, 3095, 3096, 5917, 6101`).
     - **Exact dedup:** Within `(cohort, iso_date, nclicks)`, collapse exact duplicate ICI vectors using `tuple(round(x, 6) for x in icis)`, retaining the first row in CSV order.
   - **`S01` (`DominicaCodas.csv`):**
     - Parse `Date.strip()` strictly as `DD/MM/YYYY` or `DD-MM-YYYY` into `datetime.date(y, m, d).isoformat()`.
     - Require `Clan.strip() in {"EC1", "EC2"}`.
     - Reject `CodaType.strip().lower()` in `{"", "na", "#n/a", "unk", "noise", "-noise", "i"}` or ending with `"-noise"`.
     - Require integer `5 <= nClicks <= 10`.
     - **`tools/coda-pairs.csv` deduplication (`table == "DominicaCodas"`, `once` rule):** Using 1-based CSV line numbers (header = line `1`, first data row = line `2`), collect all `DominicaCodas` pairs `(line, other_line)` where **both** `line` and `other_line` passed eligibility above, and drop `behind = int(click_twice) if click_twice else max(line, other_line)`. Then collapse any remaining exact duplicates on `(cohort, iso_date, nClicks, tuple(round(x, 6) for x in icis))`, keeping first in CSV order.
   - **`S03` (`codasp.galapagos.20260423.csv`):**
     - Parse `date.strip()` strictly as 8-digit `YYYYMMDD` into `datetime.date(y, m, d).isoformat()`.
     - Read `ICI1..ICI25`: count contiguous leading non-empty entries, reject if any non-empty entry follows an empty entry (`non_contiguous_ici`), set `n = m + 1`, require `5 <= n <= 10`.
     - **Exact dedup:** Within `("S03_GAL", iso_date, n)`, collapse exact duplicate `tuple(round(x, 6) for x in icis)`, keeping first in CSV order.
   - **`S19A_FOCAL` (`dswp-2014-2016-retagged-maor-2025.csv`):**
     - Across the full `S19A` table, normalize `Date.strip()` by replacing `/` with `-` and Hebrew month names (`ינואר`->`01`, `פברואר`->`02`, `מרץ`->`03`, `אפריל`->`04`, `מאי`->`05`, `יוני`->`06`, `יולי`->`07`, `אוגוסט`->`08`, `ספטמבר`->`09`, `אוקטובר`->`10`, `נובמבר`->`11`, `דצמבר`->`12`), parse to canonical ISO `YYYY-MM-DD`, and **assert** exactly `14` canonical ISO dates with a strict 1-to-1 bijection between `Tag[:-1]` and `iso_date`.
     - Require `Focal` parses as finite float `1.0` (table-level annotation role).
     - **Tag-off cutoff ([`tools/s06.py`](../../tools/s06.py) line 31):** Parse `TsTo` as finite float; reject rows with `Tag.strip() == "sw106a"` and `TsTo >= 30625.0` (enforcing `sw106a < 30,625 s`).
     - Reject unclassified/noise `guy_coda_type` (same rule as `S01`), require integer `5 <= nClicks <= 10`, and valid `ICI1..ICI_m` with no trailing ICIs.
     - **`tools/coda-pairs.csv` deduplication (`table == "S19A"`):**
       - **Primary (`once`):** For all `S19A` pairs `(line, other_line)` where both passed eligibility above, drop `behind = int(click_twice) if click_twice else max(line, other_line)`, then collapse exact duplicates on `(iso_date, nClicks, tuple(round(x, 6) for x in icis))`.
       - **Sensitivity (`S19A_FOCAL_DROP_BOTH`):** For all `S19A` pairs where both `line` and `other_line` passed eligibility above, drop **both** `line` and `other_line`, then collapse exact duplicates on `(iso_date, nClicks, tuple(round(x, 6) for x in icis))`.

---

## 4. Statistical Estimator, Within-Date Clustering & Meta-Analysis

Within each cohort `c` (canonical index `0..12`) and for a given endpoint ($\kappa_{\text{full}}$ or $\kappa_{\text{int}}$):

1. **Date qualification gate:** Retain all canonical ISO dates `d` with `>= 1` eligible coda ($D_c$ qualifying dates, sorted ascending). For each date $d$, compute the per-date mean $\bar{\kappa}_{c,d} = \frac{1}{|I_d|}\sum_{i \in I_d} \kappa_i$.
2. **Cohort summary:**
   - **Primary equal-date mean:** $\hat{\theta}_c = \frac{1}{D_c}\sum_{d=1}^{D_c} \bar{\kappa}_{c,d}$.
   - Also report median date mean, count and fraction of dates with $\bar{\kappa}_{c,d} > 0$, coda-weighted mean $\frac{1}{N_c}\sum_i \kappa_i$, and per-$n$ (`n = 5..10`) equal-date means.
3. **Date-cluster bootstrap 95% CI (`B_boot = 2,000`, `BASE_SEED = 20270102`):**
   - Seed `rng = random.Random(20270102 + 1000 * spec_idx + cohort_idx)` where `spec_idx` is deterministically assigned per specification (`0`: primary full, `1`: primary interior, `2`: `S02_FINE_GRID` full, `3`: `S02_FINE_GRID` interior, `4`: `S02_POST1993` full, `5`: `S02_POST1993` interior, `6`: `S02_REG_OMIT_2000_04_09` full, `7`: `S02_REG_OMIT_2000_04_09` interior, `8`: `REGULAR_ONLY` full, `9`: `REGULAR_ONLY` interior, `10`: `NON_REGULAR_ONLY` full, `11`: `NON_REGULAR_ONLY` interior, `12`: `N_GE_6` full, `13`: `N_GE_6` interior, `14`: `S19A_FOCAL_DROP_BOTH` full, `15`: `S19A_FOCAL_DROP_BOTH` interior).
   - On each draw `b = 1..2000`, sample $D_c$ date means with replacement from `[\bar{\kappa}_{c,d_1}, ..., \bar{\kappa}_{c,d_{D_c}}]` and average them.
   - Report 2.5% and 97.5% linear-interpolated quantiles (at `p * (B_boot - 1)`) and bootstrap standard error $\text{SE}_c$ (`ddof = 1`).
4. **Within-date sign-flip test ($H_0: \mathbb{E}[\bar{\kappa}_{c,d}] = 0$):**
   - If $D_c \le 16$: exact enumeration over all $2^{D_c}$ sign vectors $\epsilon \in \{-1, +1\}^{D_c}$:
     $$p_{\text{flip}} = \frac{\#\{\epsilon : |\frac{1}{D_c}\sum_d \epsilon_d \bar{\kappa}_{c,d}| \ge |\hat{\theta}_c| - 10^{-15}\}}{2^{D_c}}.$$
   - If $D_c > 16$: $B_{\text{flip}} = 10{,}000$ Monte Carlo Rademacher sign vectors seeded with `random.Random(20270102 + 100000 + 1000 * spec_idx + cohort_idx)`:
     $$p_{\text{flip}} = \frac{1 + \#\{r : |\frac{1}{D_c}\sum_d \epsilon_{r,d} \bar{\kappa}_{c,d}| \ge |\hat{\theta}_c| - 10^{-15}\}}{B_{\text{flip}} + 1}.$$
5. **Leave-One-Date-Out (LODO):**
   - When $D_c \ge 2$, omit each date $d$ in turn and compute $\hat{\theta}_{c,-d} = \frac{1}{D_c - 1}\sum_{d' \ne d}\bar{\kappa}_{c,d'}$. Report `[lodo_min, lodo_max]`, whether all $D_c$ LODO folds retain the sign of $\hat{\theta}_c$, and the highest-leverage date (closest to zero or opposite sign).
6. **DerSimonian-Laird RE Meta-Analysis + Hartung-Knapp Interval Sensitivity (12 Non-Overlapping Primary Cohorts):**
   - Across all primary cohorts with $D_c \ge 2$ and $\text{SE}_c > 0$:
     - $v_c = \text{SE}_c^2$, $w_c = 1 / v_c$, $\hat{\mu}_{\text{FE}} = \sum w_c \hat{\theta}_c / \sum w_c$, $Q = \sum w_c (\hat{\theta}_c - \hat{\mu}_{\text{FE}})^2$, $df = K - 1$, $I^2 = \max(0, (Q - df)/Q)\times 100\%$ (`0%` if `Q <= 0`), $\hat{\tau}^2_{\text{DL}} = \max(0, (Q - df)/(\sum w_c - \sum w_c^2 / \sum w_c))$.
     - RE weights $w_c^* = 1 / (v_c + \hat{\tau}^2_{\text{DL}})$, $\hat{\mu}_{\text{RE}} = \sum w_c^* \hat{\theta}_c / \sum w_c^*$, $\text{SE}_{\text{RE}} = (\sum w_c^*)^{-1/2}$.
     - Normal RE 95% CI: $\hat{\mu}_{\text{RE}} \pm 1.959963984540054\,\text{SE}_{\text{RE}}$, $z = \hat{\mu}_{\text{RE}} / \text{SE}_{\text{RE}}$, $p_{\text{RE}} = \operatorname{erfc}(|z|/\sqrt{2})$.
     - **Hartung-Knapp-Sidik-Jonkman (HKSJ) truncated interval:**
       $$q_{\text{HK}} = \frac{1}{K - 1}\sum_{c=1}^K w_c^* (\hat{\theta}_c - \hat{\mu}_{\text{RE}})^2, \qquad \text{SE}_{\text{HK}} = \text{SE}_{\text{RE}} \sqrt{\max(1.0, q_{\text{HK}})},$$
       95% HK CI: $\hat{\mu}_{\text{RE}} \pm t_{K-1, 0.975}\,\text{SE}_{\text{HK}}$, $t_{\text{HK}} = \hat{\mu}_{\text{RE}} / \text{SE}_{\text{HK}}$, two-sided $p_{\text{HK}}$ from Student-$t_{K-1}$ distribution.
     - **Catalogue-grouped HK sensitivity (`K = 6` and `K = 4`):** Combine the 7 `S02` clans via DL RE into one `S02` group (`K = 6`), and also combine `S782M` (`BAL`/`HEL`) and `S01` (`EC1`/`EC2`) into one group per catalogue (`K = 4`), then recompute DL RE + HK 95% CI and $p_{\text{HK}}$.
     - **Leave-One-Cohort-Out (LOCO) RE sensitivity:** Omit each of the 12 primary cohorts in turn and recompute DL RE and HK CI/p-value on the remaining 11 cohorts.

---

## 5. Pre-Registered Sensitivity Analyses

All sensitivities evaluate **both** $\kappa_{\text{full}}$ and $\kappa_{\text{int}}$:

1. **`S02_FINE_GRID`:** Drop `S02` coarse-step rows (`1992-06-01 <= date <= 1993-04-30` where every gap satisfies `abs(g - 0.005 * round(g / 0.005)) < 0.000051`), recomputing `S02` cohorts and the 12-cohort meta-analysis.
2. **`S02_POST1993`:** Restrict `S02` to `date >= "1994-01-01"` (`K = 11` qualifying primary cohorts), recomputing `S02` cohorts and meta-analysis.
3. **`S02_REG_OMIT_2000_04_09`:** Omit `S02_REG` date `2000-04-09`, recomputing `S02_REG` and the 12-cohort meta-analysis.
4. **`REGULAR_ONLY` vs. `NON_REGULAR_ONLY`:** Partition codas into regular (`max(ICI) / min(ICI) < 1.3`) vs. non-regular (`max(ICI) / min(ICI) >= 1.3`), recomputing per-cohort estimates and 12-cohort meta-analysis for both subsets.
5. **`N_GE_6` (`6 <= n <= 10`, $L_{\text{int}} \ge 4$):** Restrict codas to `6 <= n <= 10` so interior curvature spans at least 4 gaps (`1..m-1`), recomputing both $\kappa_{\text{full}}$ and $\kappa_{\text{int}}$ per cohort and across the 12 primary cohorts.
6. **`S19A_FOCAL_DROP_BOTH`:** Drop both rows of every dual-focal eligible pair in `tools/coda-pairs.csv` (`table == "S19A"`).

---

## 6. Pre-Registered Classification & Verdict Gates

For a given endpoint ($\kappa_{\text{full}}$ or $\kappa_{\text{int}}$), each cohort with $D_c \ge 5$ is classified individually as:
- `U_SHAPED` if $\hat{\theta}_c > 0$, date-bootstrap 95% CI strictly $> 0$, and $p_{\text{flip}} < 0.05$;
- `INVERTED_U` if $\hat{\theta}_c < 0$, date-bootstrap 95% CI strictly $< 0$, and $p_{\text{flip}} < 0.05$;
- `NULL` otherwise (`UNDERPOWERED` if $D_c < 5$).

Across the **12 non-overlapping primary cohorts** (and checked against `S19A_FOCAL`):

- **`CONSISTENT_CURVATURE`** (destination: `theories/current/coda-interval-curvature.md`):
  Holds if and only if there exists a single common sign $s \in \{+1, -1\}$ (`+1` = U-shaped, `-1` = inverted-U) such that **BOTH** full-coda curvature ($\kappa_{\text{full}}$) **AND** interior-only curvature ($\kappa_{\text{int}}$) simultaneously satisfy ALL five gates on side $s$:
  1. Pooled RE mean $\hat{\mu}_{\text{RE}}$ has sign $s$ with **both** the normal 95% RE CI and the **Hartung-Knapp 95% CI** strictly excluding `0` on side $s$ ($p_{\text{HK}} < 0.05$);
  2. All `12/12` LOCO folds retain sign $s$ with normal 95% RE CI strictly on side $s$;
  3. At least `8/12` primary cohorts have point estimates on side $s$, at least `5/12` are individually significant on side $s$ (`U_SHAPED` for $s = +1$, `INVERTED_U` for $s = -1$), and `0/12` cohorts are individually significant on the opposite side;
  4. Pooled RE mean remains on side $s$ with normal 95% RE CI strictly on side $s$ under `S02_FINE_GRID`, `S02_POST1993`, `S02_REG_OMIT_2000_04_09`, and `N_GE_6`;
  5. `S19A_FOCAL` is not individually significant on the opposite side.
- **`HETEROGENEOUS_OR_TERMINAL_ONLY_OR_NULL`** (destination: `theories/failed/coda-interval-curvature.md`):
  All other outcomes (e.g., heterogeneous signs across oceans, Hartung-Knapp CI spanning zero, opposite-sign cohorts, sensitivity failure, or full-coda curvature disappearing/reversing once the terminal gap is excluded).

---

## 7. Planned Verification & Programmatic Rendering

1. Commit this `plan.md` alone in a standalone commit before writing or running `score.py`.
2. Implement stdlib-only `experiments/coda-interval-curvature/score.py` (accepting `--self-test` and `--data-dir`, writing `results.json` and `inputs.sha256`).
3. Implement an independent stdlib-only `experiments/coda-interval-curvature/check.py` (zero imports from `score.py`, accepting `--data-dir`) that independently recomputes every SHA-256 checksum, count, cohort estimate, bootstrap CI, sign-flip p-value, LODO range, DL RE + Hartung-Knapp meta-analysis, LOCO fold, sensitivity, and verdict directly from the CSVs and asserts exact agreement with `results.json`.
4. Implement `experiments/coda-interval-curvature/render_docs.py` (with `--check`) to generate `report.md` and the verdict-appropriate theory document directly from `results.json`.
