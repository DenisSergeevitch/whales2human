# Pre-Coda Planning Latency vs. Post-Coda Recovery Period Asymmetry — Full Report

- **Pre-registered verdict:** `SYMMETRIC_OR_NULL` → [`theories/failed/pre-post-pause-asymmetry.md`](../../theories/failed/pre-post-pause-asymmetry.md)
- **Frozen plan:** [`plan.md`](plan.md) (commit `bfbe5d442`, committed prior to writing or running `score.py`)
- **Independent verification:** `python3 -I experiments/pre-post-pause-asymmetry/check.py` (zero imports from `score.py`)
- **Scope:** Exploratory reanalysis of familiar public Dominica sperm whale catalogues (`S19A`, with `S01` overlap check). No discovery-table rows or progress-bar metrics are modified.

---

## 1. Headline Result

Across `n = 989` interior focal-whale bout codas in `S19A` (`14` canonical dates, `21` `(Date, Tag)` strata, `0 < gap <= 10 s`), there is **no statistically robust directional asymmetry** between pre-coda and post-coda silent intervals:

- **Within-`(Date, Tag)` demeaned (`ln Duration`):** `r_pre = -0.3004` (95% CI `[-0.3860, -0.1865]`), `r_post = -0.2424` (95% CI `[-0.3818, -0.0435]`), `Delta_asym = r_pre - r_post = -0.0581` (date-cluster bootstrap 95% CI `[-0.1673, +0.0197]`, two-sided within-date time-reversal `p_rev = 0.1894`).
- **Autocorrelation-controlled partial correlations (lag-1 duration autocorrelation `r = +0.9159`, gap autocorrelation `r = +0.3616`):** `r_pre_partial = -0.1503` (95% CI `[-0.2466, -0.0007]`), `r_post_partial = -0.0016` (95% CI `[-0.1865, +0.1427]`), `Delta_asym_partial = -0.1487` (95% CI `[-0.3787, +0.1842]`, `p_rev = 0.3893`).
- **Within-date paired summary (`12` dates with `n >= 10`):** equal-date mean `Delta_asym = -0.0207` (`7/12` positive, `5/12` negative); partial equal-date mean `Delta_asym_partial = +0.0497` (`5/12` positive, `7/12` negative).
- **Secondary click-count estimand (`nClicks`):** `r_pre_clicks = -0.2093` (`[-0.2772, -0.0556]`), `r_post_clicks = -0.1410` (`[-0.1936, -0.0067]`), `Delta_asym_clicks = -0.0683` (`[-0.1586, -0.0250]`, `p_rev = 0.1014`); partial `Delta_asym_clicks_partial = -0.1159` (`[-0.2564, +0.0455]`, `p_rev = 0.2474`).
- **Mechanistic within-type guard (`S19A_WITHIN_TYPE`, demeaning within `(Date, Tag, guy_coda_type)`, `n = 961`):** Both the negative pause-duration correlation and any apparent asymmetry **vanish completely** once coda type is held fixed: `r_pre = -0.0024`, `r_post = -0.0224`, `Delta_asym = +0.0200` (`[-0.0949, +0.0615]`, `p_rev = 0.6667`), partial `Delta_asym_partial = -0.0384` (`[-0.1499, +0.0844]`, `p_rev = 0.5172`). The raw negative `r_pre` / `r_post` (`-0.3004` / `-0.2424`) is therefore driven by between-coda-type bout composition (longer coda types occurring in faster-cadence bouts), not motor planning latency or post-coda recovery.

---

## 2. Input Hygiene, Deduplication, and Structural Eligibility

- **`S19A`** (`SHA-256 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`): `3,933` total rows → `1,423` `Focal == 1` rows → `1,423` eligible rows (`0` dropped for bad date/tag or timing). Cross-tag duplicate screen (`DUP_TOL_S = 0.002 s`): `58` pairs across `52` components (`57` rows flagged under keep-one, `109` under drop-both). Adjacent focal pairs in `S19A_PRIMARY`: `1,401` total, `0` excluded with `gap <= 0 s`, `207` bout breaks (`gap > 10 s`), `1,194` valid pairs → `989` interior codas (`989` after dropping `0` singleton `(Date, Tag)` strata).
- **`S01` (`sperm-whale-dialogues.csv`)** (`SHA-256 1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`): `3,840` total rows → `1,394` `Whale == 1` rows → `1,391` eligible rows (`3` dropped for non-positive duration / invalid clicks) → `966` interior codas across `108` `REC` excerpt strata (`108` `rec_day` clusters).
- **Structurally ineligible catalogues (no onset timestamps `TsTo`):** `S01/DominicaCodas.csv` (`53dd44fbfb00…`), `S02/pacific_coda_data.csv` (`96bbf264286e…`), `S03/codasp.galapagos.20260423.csv` (`7836c5e6c051…`), and `S782M/data_MedSpermWhales_AnalysedCodas.csv` (`67148f6eed6d…`).

---

## 3. Summary Table Across All Pre-Registered Analyses (`ln Duration`)

| Analysis | `n` | Clusters | `r_pre` | `r_post` | `Delta_asym` (95% CI) | `p_rev` | `r_pre_partial` | `r_post_partial` | `Delta_asym_partial` (95% CI) | `p_rev_partial` |
| --- | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: | --- | ---: |
| `S19A_PRIMARY` | 989 | 14 | -0.3004 | -0.2424 | -0.0581 `[-0.1673, +0.0197]` | 0.1894 | -0.1503 | -0.0016 | -0.1487 `[-0.3787, +0.1842]` | 0.3893 |
| `S19A_CAP5` | 809 | 14 | -0.3897 | -0.3123 | -0.0774 `[-0.2054, +0.0276]` | 0.2344 | -0.2320 | +0.0515 | -0.2835 `[-0.5666, +0.2799]` | 0.4763 |
| `S19A_CAP20` | 1,107 | 14 | -0.2095 | -0.1777 | -0.0318 `[-0.0932, +0.0167]` | 0.2164 | -0.0677 | -0.0282 | -0.0395 `[-0.1915, +0.2215]` | 0.6572 |
| `S19A_DEDUP_KEEP_ONE` | 941 | 14 | -0.2908 | -0.2310 | -0.0598 `[-0.1745, +0.0276]` | 0.2224 | -0.1513 | +0.0009 | -0.1522 `[-0.3792, +0.1824]` | 0.3838 |
| `S19A_DEDUP_DROP_BOTH` | 907 | 14 | -0.2933 | -0.2307 | -0.0626 `[-0.1846, +0.0301]` | 0.2204 | -0.1591 | +0.0028 | -0.1619 `[-0.3803, +0.1493]` | 0.3423 |
| `S19A_NO_SKIP_TAGS` | 989 | 14 | -0.3004 | -0.2424 | -0.0581 `[-0.1673, +0.0197]` | 0.1894 | -0.1503 | -0.0016 | -0.1487 `[-0.3787, +0.1842]` | 0.3893 |
| `S19A_WITHIN_TYPE` | 961 | 14 | -0.0024 | -0.0224 | +0.0200 `[-0.0949, +0.0615]` | 0.6667 | +0.0428 | +0.0811 | -0.0384 `[-0.1499, +0.0844]` | 0.5172 |
| `S19A_WITHIN_TYPE_DROP_BOTH` | 883 | 14 | -0.0066 | -0.0267 | +0.0202 `[-0.1025, +0.0627]` | 0.6702 | +0.0390 | +0.0851 | -0.0462 `[-0.1581, +0.0652]` | 0.4328 |
| `S01_OVERLAP_CAP10` | 966 | 108 | +0.1553 | +0.0459 | +0.1093 `[-0.0111, +0.2297]` | 0.1254 | +0.1439 | -0.0544 | +0.1983 `[-0.0072, +0.4020]` | 0.1009 |
| `S01_OVERLAP_CAP5` | 794 | 94 | +0.2182 | +0.1014 | +0.1168 `[-0.0314, +0.2815]` | 0.2229 | +0.1923 | -0.0144 | +0.2067 `[-0.0646, +0.4718]` | 0.2349 |
| `S01_OVERLAP_CAP20` | 1,047 | 111 | +0.1186 | +0.0057 | +0.1129 `[+0.0166, +0.2112]` | 0.0575 | +0.1419 | -0.0794 | +0.2213 `[+0.0455, +0.3876]` | 0.0335 |

> **Notes on sensitivities:** (1) `S19A_NO_SKIP_TAGS` matched `S19A_PRIMARY` (`n = 989`) because the pre-registered filter used `S06` tag names (`sw15_091a`, `sw15_078c`), whereas `S19A` omits the year prefix (`sw091a`, `sw078c`); LODO below confirms that dropping the corresponding dates (`2015-04-01` and `2015-03-19`) leaves the null verdict completely unchanged. (2) In `S01/sperm-whale-dialogues.csv`, `REC` is a bout/excerpt identifier (`147` unique values such as `sw061b001_124`) rather than a full tag deployment (`22` tags in `S19A`), and `S01` omits `> 10`-click codas (`max Duration = 1.86 s` vs. `3.45 s` in `S19A`). Even under `S01`'s finer excerpt-level clustering, neither `CAP = 10 s` (`p_rev = 0.1254` / `0.1009`) nor `CAP = 5 s` reaches `p < 0.01`.

---

## 4. Leave-One-Date-Out (LODO) Sensitivity on `S19A_PRIMARY`

Across all `14` single-date drops, `Delta_asym` ranges from `-0.0928` to `-0.0298` and `Delta_asym_partial` ranges from `-0.2118` to `-0.0241`:

| Dropped Date | `n_dropped` | `r_pre` | `r_post` | `Delta_asym` | `r_pre_partial` | `r_post_partial` | `Delta_asym_partial` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `2014-04-16` | 55 | -0.3240 | -0.2749 | -0.0491 | -0.1562 | -0.0118 | -0.1444 |
| `2014-04-24` | 19 | -0.2961 | -0.2352 | -0.0609 | -0.1517 | -0.0005 | -0.1513 |
| `2014-04-29` | 84 | -0.2983 | -0.2237 | -0.0745 | -0.1812 | +0.0306 | -0.2118 |
| `2015-03-02` | 303 | -0.2487 | -0.1559 | -0.0928 | -0.1541 | +0.0314 | -0.1854 |
| `2015-03-19` | 64 | -0.3135 | -0.2745 | -0.0390 | -0.1455 | -0.0235 | -0.1220 |
| `2015-03-26` | 139 | -0.3176 | -0.2877 | -0.0298 | -0.0932 | -0.0691 | -0.0241 |
| `2015-03-31` | 121 | -0.3155 | -0.2394 | -0.0760 | -0.1699 | +0.0178 | -0.1876 |
| `2015-04-01` | 77 | -0.2965 | -0.2480 | -0.0485 | -0.1505 | +0.0010 | -0.1516 |
| `2015-04-07` | 9 | -0.3018 | -0.2428 | -0.0589 | -0.1552 | +0.0009 | -0.1561 |
| `2015-04-10` | 62 | -0.2899 | -0.2372 | -0.0527 | -0.1424 | -0.0027 | -0.1397 |
| `2016-04-12` | 22 | -0.3037 | -0.2421 | -0.0616 | -0.1435 | +0.0019 | -0.1454 |
| `2016-04-24` | 3 | -0.3004 | -0.2424 | -0.0581 | -0.1503 | -0.0017 | -0.1486 |
| `2016-05-12` | 18 | -0.2894 | -0.2288 | -0.0606 | -0.1489 | -0.0008 | -0.1481 |
| `2016-05-13` | 13 | -0.3023 | -0.2426 | -0.0597 | -0.1526 | -0.0010 | -0.1516 |

---

## 5. Per-Whale and Per-Coda-Type Breakdown (`S19A_PRIMARY`, `n >= 30`)

### 5.1 Per-Whale (`Name`)

| Whale | `n` | `r_pre` | `r_post` | `Delta_asym` | `r_pre_partial` | `r_post_partial` | `Delta_asym_partial` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `ATWOOD` | 303 | -0.4267 | -0.4453 | +0.0186 | -0.1443 | -0.0790 | -0.0653 |
| `FORK` | 212 | -0.1357 | +0.0740 | -0.2097 | -0.2256 | +0.2230 | -0.4486 |
| `PINCHY` | 95 | -0.1968 | -0.3178 | +0.1210 | +0.1426 | -0.3558 | +0.4984 |
| `TBB` | 90 | -0.5101 | -0.4571 | -0.0530 | +0.0445 | -0.1156 | +0.1601 |
| `SOPH` | 45 | -0.5094 | -0.2577 | -0.2517 | -0.3532 | +0.0190 | -0.3722 |
| `SALLY` | 43 | -0.3501 | -0.5446 | +0.1945 | +0.6249 | -0.7623 | +1.3872 |
| `JOCASTA` | 37 | -0.6270 | -0.6482 | +0.0212 | -0.0349 | +0.0035 | -0.0383 |
| `SAM` | 37 | -0.0160 | +0.5020 | -0.5180 | -0.4183 | +0.1007 | -0.5190 |
| `FRUIT` | 30 | +0.0201 | +0.2410 | -0.2209 | -0.3112 | +0.3004 | -0.6116 |
| `LAIUS` | 30 | -0.5219 | -0.6537 | +0.1318 | -0.0850 | -0.0297 | -0.0553 |

### 5.2 Per-Coda-Type (`guy_coda_type`)

| Coda Type | `n` | `r_pre` | `r_post` | `Delta_asym` | `r_pre_partial` | `r_post_partial` | `Delta_asym_partial` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `1+1+3` | 608 | -0.1131 | -0.1116 | -0.0015 | +0.1307 | -0.0229 | +0.1536 |
| `5R1` | 176 | -0.6641 | -0.6424 | -0.0217 | -0.2657 | -0.1973 | -0.0684 |
| `10i` | 36 | -0.5187 | -0.3087 | -0.2100 | -0.4654 | -0.1248 | -0.3406 |
| `6i` | 30 | +0.0604 | -0.1836 | +0.2440 | +0.6156 | -0.1226 | +0.7382 |

---

## 6. Pre-Registered Decision-Rule Checklist

- Planning criteria (`Delta > 0`, 95% CI `> 0`, `p_rev < 0.01`, partial & sensitivities): `{'criterion_1_raw': False, 'criterion_2_partial': False, 'criterion_3_sensitivities_lodo': False}`
- Recovery criteria (`Delta < 0`, 95% CI `< 0`, `p_rev < 0.01`, partial & sensitivities): `{'criterion_1_raw': False, 'criterion_2_partial': False, 'criterion_3_sensitivities_lodo': True}`
- **Final Verdict:** **`SYMMETRIC_OR_NULL`**
