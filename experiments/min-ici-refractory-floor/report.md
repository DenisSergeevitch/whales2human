# Minimum ICI Refractory Floor vs. Click-Count Compression Across Five Multi-Ocean Coda Catalogues

- **Verdict:** `COMPRESSES_BEYOND_IID`
- **Destination:** [`theories/current/min-ici-refractory-floor.md`](../../theories/current/min-ici-refractory-floor.md)
- **Pre-registered plan:** [`plan.md`](plan.md) (frozen before scoring)
- **Framing:** Exploratory reanalysis of five familiar public sperm-whale coda catalogues (`S02`, `S782M`, `S01`, `S03`, `S19A`). No discovery row or progress bar is changed.
- **Reproducibility:** Deterministic seed `20261228`, `B_boot = 2,000`, `B_perm = 10,000`, `nClicks = 4..10`, `min_ICI >= 15 ms`. Independently verified by [`check.py`](check.py); report and theory note rendered directly from [`results.json`](results.json) by [`render_docs.py`](render_docs.py).

## 1. Headline Result

Across **12 non-overlapping multi-ocean cohorts** (31,374 retained `4..10`-click codas across 425 cohort-dates, 360 effective dates with click-count variation), the order-statistic-adjusted minimum inter-click interval $\Delta_{\min} = \ln(\min\text{ICI}) - E_{\text{iid}}(n - 1)$ has a **negative random-effects pooled within-date slope** on $\ln(n - 1)$:

- **Primary pooled slope ($\Delta_{\min}$, DerSimonian-Laird RE):** `-0.3387` (SE `0.1179`, 95% CI `[-0.5699, -0.1076]`, `z = -2.87`, `p = 0.0041`).
- **Sign consistency:** **9/12** cohorts negative, **3/12** positive; leave-one-cohort-out (LOCO) range `[-0.4399, -0.2758]` (strictly negative on every drop).
- **Cross-cohort heterogeneity:** Substantial — Cochran's `Q = 279.19` (`df = 11`), `I^2 = 96.1%`, `tau^2 = 0.1551`.
- **Raw vs. order-statistic decomposition:** The raw within-date slope of $\ln(\min\text{ICI})$ on $\ln(n - 1)$ is `-0.7248` (95% CI `[-0.9522, -0.4974]`, `p = 4.184e-10`, 11/12 negative). Pure i.i.d. order-statistic selection accounts for roughly half of the raw drop, leaving `-0.3387` of excess click-count compression beyond i.i.d. chance.

## 2. Hygiene and Pinned Input Verification

| Source | SHA-256 prefix | Raw rows | Retained (`4..10`) | Exclusions |
| :--- | :--- | ---: | ---: | :--- |
| `S02` | `96bbf264286e...` | 24,237 | 18,806 | drop_clan=682, drop_date=36, drop_exact_dup=100, drop_n_range=4,566, drop_short_or_bad_ici=47 |
| `S782M` | `67148f6eed6d...` | 5,291 | 4,439 | drop_contam=412, drop_n_range=409, drop_short_or_bad_ici=1, drop_t3340_repeat=30 |
| `S01` | `53dd44fbfb00...` | 8,719 | 7,598 | drop_coda_pairs=445, drop_exact_dup=2, drop_n_range=80, drop_noise=582, drop_short_or_bad_ici=12 |
| `S03` | `7836c5e6c051...` | 687 | 531 | drop_n_range=150, drop_short_or_bad_ici=6 |
| `S19A` | `17b37605e56a...` | 3,933 | 1,224 | drop_coda_pairs=454, drop_n_range=67, drop_nonfocal=2,180, drop_short_or_bad_ici=8 |

## 3. Primary 12-Cohort Results (`Delta_min` vs. Raw `ln(min_ICI)`)

| Cohort | Codas | Dates (eff) | Median `min_ICI` (ms) | `beta_delta` | 95% Boot CI | Sign-flip `p` | LODO range | `beta_raw` | `beta_null` |
| :--- | ---: | ---: | ---: | ---: | :---: | ---: | :---: | ---: | ---: |
| `S02_FP` | 2,182 | 27 (26) | 146.9 | -0.0863 | [-0.3015, +0.1174] | 0.4346 | [-0.1449, -0.0475] | -0.5165 | -0.4302 |
| `S02_PALI` | 1,946 | 15 (15) | 85.8 | -0.8991 | [-1.0218, -0.7997] | 3.000e-04 | [-0.9241, -0.8611] | -1.2546 | -0.3556 |
| `S02_PO` | 1,973 | 15 (15) | 199.0 | -0.4713 | [-0.5500, -0.4138] | 9.999e-05 | [-0.4846, -0.4572] | -0.7270 | -0.2557 |
| `S02_REG` | 8,037 | 50 (50) | 167.0 | +0.1523 | [-0.0365, +0.2824] | 0.1323 | [+0.1304, +0.2081] | -0.0602 | -0.2125 |
| `S02_RI` | 1,484 | 19 (19) | 47.0 | +0.0061 | [-0.1943, +0.2112] | 0.9553 | [-0.0287, +0.0849] | -0.3875 | -0.3936 |
| `S02_SH` | 2,449 | 51 (50) | 103.5 | -0.2929 | [-0.4301, -0.1516] | 3.000e-04 | [-0.3378, -0.2619] | -0.6976 | -0.4047 |
| `S02_SI` | 735 | 16 (16) | 242.0 | -0.3051 | [-0.4830, -0.1486] | 0.0129 | [-0.3578, -0.2720] | -0.7492 | -0.4441 |
| `S782M_BAL` | 2,245 | 71 (26) | 170.5 | -1.0932 | [-1.3732, -0.7490] | 3.000e-04 | [-1.1821, -0.9911] | -1.4812 | -0.3880 |
| `S782M_HEL` | 2,194 | 41 (40) | 34.2 | +0.8473 | [+0.5893, +1.0908] | 9.999e-05 | [+0.7953, +0.9014] | +0.3238 | -0.5235 |
| `S01_EC1` | 6,749 | 91 (74) | 134.7 | -0.8110 | [-1.0842, -0.5357] | 9.999e-05 | [-0.8721, -0.7377] | -1.2326 | -0.4215 |
| `S01_EC2` | 849 | 6 (6) | 266.4 | -0.4921 | [-0.6343, -0.3583] | 0.0335 | [-0.5305, -0.3960] | -0.8082 | -0.3161 |
| `S03_GAL2023` | 531 | 23 (23) | 85.8 | -0.6881 | [-1.0644, -0.3366] | 9.999e-04 | [-0.7751, -0.5905] | -1.2123 | -0.5243 |

### Heterogeneity Structure

The extreme heterogeneity (`I^2 = 96.1%`) is strongly structured by baseline tempo. The two fastest-click cohorts — Mediterranean Hellenic (`S782M_HEL`, median `min_ICI = 34.2 ms`, `beta_delta = +0.8473`, `beta_raw = +0.3238`) and Pacific Rapid-Increasing (`S02_RI`, median `min_ICI = 47.0 ms`, `beta_delta = +0.0061`) — show either a strong positive departure above the i.i.d. baseline or a flat i.i.d. slope, whereas Pacific Regular (`S02_REG`, median `167.0 ms`) is mildly positive (`+0.1523`, CI crosses 0). All nine remaining cohorts across the Pacific, Balearic Mediterranean, Dominica Caribbean, and Galápagos 2023 show negative `beta_delta` (eight of nine with 95% CIs strictly below 0; only `S02_FP` crosses zero among those nine).

## 4. Pre-Registered Sensitivity Analyses and Validation

### 4.1 Terminal-Excluded `min_ICI_no_last` (`ICI_1 .. ICI_{n-2}`)

- **Pooled RE slope (`Delta_min_no_last`):** `-0.2092` (SE `0.1107`, 95% CI `[-0.4262, +0.0077]`, `p = 0.0587`, `9/12` negative, `I^2 = 97.6%`, LOCO `[-0.2956, -0.1522]`).
- **Pooled RE raw slope (`no_last`):** `-0.6016` (95% CI `[-0.8282, -0.3750]`, `p = 1.946e-07`).
- **Caveat:** The pooled sign remains negative (satisfying the pre-registered criterion), but excluding the terminal gap attenuates the excess compression slope from `-0.3387` to `-0.2092` and its 95% CI narrowly crosses zero (`[-0.4262, +0.0077]`).

| Cohort | Codas | Eff dates | `beta_delta` (`no_last`) | 95% Boot CI | Sign-flip `p` | `beta_raw` (`no_last`) |
| :--- | ---: | ---: | ---: | :---: | ---: | ---: |
| `S02_FP` | 2,182 | 26 | -0.0185 | [-0.1988, +0.1476] | 0.8439 | -0.4416 |
| `S02_PALI` | 1,946 | 15 | -0.7916 | [-0.8701, -0.7397] | 9.999e-05 | -1.1756 |
| `S02_PO` | 1,973 | 15 | -0.2991 | [-0.3655, -0.2525] | 4.000e-04 | -0.5594 |
| `S02_REG` | 8,037 | 50 | +0.1528 | [+0.0040, +0.2511] | 0.0508 | -0.0627 |
| `S02_RI` | 1,484 | 19 | +0.0764 | [-0.0751, +0.2271] | 0.3302 | -0.3084 |
| `S02_SH` | 2,449 | 50 | -0.1762 | [-0.2930, -0.0581] | 0.0024 | -0.5826 |
| `S02_SI` | 735 | 16 | -0.1626 | [-0.2900, -0.0418] | 0.0611 | -0.6002 |
| `S782M_BAL` | 2,245 | 26 | -0.7380 | [-0.9312, -0.4985] | 8.999e-04 | -1.1053 |
| `S782M_HEL` | 2,194 | 40 | +0.7647 | [+0.5680, +0.9342] | 9.999e-05 | +0.2649 |
| `S01_EC1` | 6,749 | 74 | -0.5641 | [-0.7622, -0.3648] | 9.999e-05 | -1.0708 |
| `S01_EC2` | 849 | 6 | -0.3361 | [-0.4474, -0.2314] | 0.0305 | -0.6454 |
| `S03_GAL2023` | 531 | 23 | -0.4322 | [-0.7180, -0.1670] | 0.0036 | -0.9624 |

### 4.2 `S02` Fine-Grid (T-3399) and Post-1993 Sensitivities

- **`S02` full (7 clans):** `-0.2773` (95% CI `[-0.5298, -0.0249]`, `p = 0.0313`).
- **`S02` fine-grid (excluding June 1992–April 1993 12.5 ms coarse rows, 7 clans):** `-0.2955` (95% CI `[-0.5459, -0.0450]`, `p = 0.0208`).
- **`S02` post-1993 (`year > 1993`, 6 qualifying clans):** `-0.3501` (95% CI `[-0.6735, -0.0266]`, `p = 0.0339`).

| Clan | Full `S02` | Fine-grid (`!coarse`) | Post-1993 (`year > 1993`) |
| :--- | :--- | :--- | :--- |
| `S02_FP` | -0.0863 (n=2,182) | -0.0926 (n=1,685) | -0.0622 (n=1,083, eff=16) |
| `S02_PALI` | -0.8991 (n=1,946) | -0.8991 (n=1,946) | -0.8984 (n=1,916, eff=14) |
| `S02_PO` | -0.4713 (n=1,973) | -0.4837 (n=1,838) | excluded (n=0, eff=0) |
| `S02_REG` | +0.1523 (n=8,037) | +0.1523 (n=8,037) | -0.3905 (n=4,990, eff=15) |
| `S02_RI` | +0.0061 (n=1,484) | +0.0061 (n=1,484) | +0.0433 (n=1,243, eff=16) |
| `S02_SH` | -0.2929 (n=2,449) | -0.3186 (n=2,074) | -0.3272 (n=1,868, eff=33) |
| `S02_SI` | -0.3051 (n=735) | -0.3794 (n=679) | -0.4131 (n=588, eff=11) |

### 4.3 Separate DTAG Focal Validation (`S19A_FOCAL`)

Kept separate from the 12-cohort meta-analysis because `S19A` overlaps `S01` Dominica (2014–2016):
- **Full `min_ICI`:** `1,224` focal codas across `13` tag-days (`13` effective), median `min_ICI = 150.8 ms`, `beta_delta = -1.0467` (95% CI `[-1.5336, -0.6137]`, sign-flip `p = 0.0068`, LODO `[-1.1924, -0.8377]`, `beta_raw = -1.4465`).
- **Terminal-excluded `min_ICI_no_last`:** `beta_delta = -0.7958` (95% CI `[-1.1269, -0.4909]`, sign-flip `p = 0.0039`).

## 5. Limitations and Next Step

1. **Exploratory reanalysis of familiar public catalogues:** All five datasets are heavily reused; this does not establish a communication or listener mechanism.
2. **High cross-cohort heterogeneity (`I^2 = 96.1%`):** Compression beyond i.i.d. is not universal — the fastest-click cohort (`S782M_HEL`, median `34.2 ms`) shows a strong positive slope (`+0.8473`), consistent with hitting a local floor around `30–40 ms`.
3. **Terminal-gap sensitivity:** Removing the last gap attenuates the 12-cohort random-effects slope from `-0.3387` to `-0.2092` (95% CI `[-0.4262, +0.0077]`), though `S19A_FOCAL` remains strongly negative (`-0.7958`).
4. **Next:** Test whether per-cohort `beta_delta` is predicted by baseline minimum ICI (floor saturation near `30–45 ms`) on independent, non-overlapping coda catalogues with individual whale IDs.
