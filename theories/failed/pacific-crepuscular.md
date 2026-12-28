# T-4577 · Cross-ocean crepuscular (dawn + dusk) peak test: 11 Atlantic HARPs & Monterey `S470O`

**Verdict (frozen rules):** **Atlantic 11 HARPs (`S2802W`/`S2854C`): `FAIL`** (`C1 = +0.39% [−1.81, +2.64], p_block = 0.732`; twilight `+20.12%` vs night but **`−16.10%` vs midday**; dolphin-free `C1 = +2.08% [−0.43, +4.52]`) · **Monterey Canyon `MARS` (`S470O`): `FAIL`** (`C1 = −12.46% [−18.87, −5.79], p_block = 0.00010`; `C1b = −24.90%` vs midday, Dawn `−9.87%`, Dusk `−14.94%`) · Track: `T-4577` · Owner: `@QuiltyVal` · PR: [#4577](https://github.com/DenisSergeevitch/whales2human/pull/4577).

![T-4577 cross-ocean crepuscular peak test across 11 Atlantic HARPs and Monterey MARS](../../experiments/pacific-crepuscular/results.png)

## One-sentence takeaway

The symmetric **dawn-and-dusk crepuscular peak** seen post-scoring in the Gulf of Alaska ([`#2995`](https://github.com/DenisSergeevitch/whales2human/pull/2995), `56°–59°N`) **fails to replicate in both temperate basins**: across **`11,349` Atlantic site-days (`11` HARPs, `30.3°–41.1°N`)** and **`2,476` Monterey days (`36.7°N`)**, sperm whales show a **strong diurnal (daytime > night) pattern** with twilight sitting *below* midday (**`C1b = −16.10%`** Atlantic, **`−24.90%`** Monterey), while **nocturnal dolphin masking (`#2760`) explains ~42% of the raw Atlantic day-night gap** (`+29.45%` → **`+17.13%`** dolphin-free) without removing the daytime excess or introducing a twilight peak.

## Pre-registration, amendment & exact UTC chronology

- `2026-12-28 18:24:11Z` — Initial freeze commit `0cc888f47b` created and Draft PR `#4577` opened targeting Aleutian HARPs `BD`/`KS` from Dryad `doi:10.5061/dryad.4tmpg4fg2`. Dryad blocked automated download (`HTTP 401` on API v2; `HTTP 403` AWS WAF on `/downloads/file_stream/3230368`), with no public mirror.
- `2026-12-28 18:36:48Z` — Pre-scoring amendment `a7d1546f47` switched Cohort 1 to **11 Western North Atlantic Scripps HARPs (`S2802W`/`S2854C`, Zenodo `10017459`, CC0 1.0)** with a direct **nocturnal dolphin-masking control (`#2760`)**.
- `2026-12-28 18:37:12Z` — Final pre-scoring freeze commit `729a978be1` tightened the verdict rule so `REPLICATED_CREPUSCULAR` requires 95% CIs `> 0` on both `C2_dawn` and `C2_dusk`; `score.py --self-test` passed all 4 synthetic scenarios (`null → FAIL`, `step_day_25 → FAIL`, `crepuscular_25 → REPLICATED_CREPUSCULAR`, `dawn_only_25 → INCONCLUSIVE`).
- `2026-12-28 18:37:28–18:37:56Z` — Downloaded the 5 CC0 CSVs from Zenodo `10017459` outside the repository; all 5 SHA-256 hashes matched [`inputs.sha256`](../../experiments/pacific-crepuscular/inputs.sha256) (alongside cached `S470O` files).
- `2026-12-28 18:38:02–18:38:28Z` — First run of `score.py` and pure-Python stdlib `check.py` (`VERIFY: PASS`). Zero post-freeze edits to `plan.md`, `score.py`, `check.py`, or tolerances.
- **Stage & scope:** Stage 3 passive-acoustic diel/twilight ecology; zero listener or communication claim. **`README.md` discovery table and `assets/progress.json` are untouched.**

## Original sources & exposure disclosure

- **Cohort 1 (`S2802W` / `S2854C`, CC0 1.0):** Rebecca E. Cohen, Kaitlin E. Frasier, Simone Baumann-Pickering & John A. Hildebrand (2023), *MEPS* 720:1–24 (`doi:10.3354/meps14396`), Dryad `10.6076/D1WS32`, Zenodo [`10017459`](https://zenodo.org/records/10017459) (`SpermWhale_5minBin.csv` + 4 delphinid tables, `315,360` 5-min UTC bins per site, `2016-05-01` to `2019-04-30`, `750–1,210 m`). Prior reuse disclosed: `#2802` (30-min pre-sunrise hole), `#2854` (moonrise), `#2760` (dolphin masking), `#2808` (clock check); **never** scored for bimodal crepuscular peaks or twilight-vs-midday.
- **Cohort 2 (`S470O`, MIT):** John Ryan / MBARI MARS Monterey Canyon (`36.7125° N, −122.1869° W`, `891 m`, `2015-08-01` to `2022-12-31`, `770,517` clicks, `2,519` effort-filtered days). Prior reuse disclosed: `#2807` scored pre-sunrise (`−2.5..+2.5 h`); **sunset, midday, and bimodal crepuscular contrast were never scored**.

## Frozen primary & secondary results ([`summary.json`](../../experiments/pacific-crepuscular/summary.json))

| Endpoint | Atlantic 11 HARPs (`11,349` d, `1,637` blk) | Atlantic dolphin-free (`10,110` d) | Monterey `MARS` (`2,476` d, `380` blk) |
| --- | ---: | ---: | ---: |
| **Verdict (`+10%` `C1` bar)** | **`FAIL`** | *(control: fails)* | **`FAIL`** |
| **`C1` Twilight vs `0.5·(NG+MD)`** | **`+0.39%` `[−1.81, +2.64]`** (`p = 0.732`) | `+2.08%` `[−0.43, +4.52]` (`p = 0.102`) | **`−12.46%` `[−18.87, −5.79]`** (`p = 0.00010`) |
| `C1a` Twilight vs deep night (`NG`) | `+20.12%` `[+16.52, +23.74]` (`p = 0.00010`) | `+13.65%` `[+9.68, +17.67]` (`p = 0.00010`) | `+1.88%` `[−6.94, +10.65]` (`p = 0.673`) |
| **`C1b` Twilight vs midday (`MD`)** | **`−16.10%` `[−19.10, −13.09]`** (`p = 0.00010`) | **`−8.31%` `[−11.58, −5.04]`** (`p = 0.00010`) | **`−24.90%` `[−33.24, −16.53]`** (`p = 0.00010`) |
| `C2_dawn` Dawn vs `non_tw` | `−8.01%` `[−11.61, −4.46]` | `−7.66%` `[−11.60, −3.90]` | `−9.87%` `[−19.55, −0.44]` |
| `C2_dusk` Dusk vs `non_tw` | `+8.14%` `[+4.80, +11.39]` | `+9.84%` `[+6.26, +13.27]` | `−14.94%` `[−24.67, −5.88]` |
| **`C3` Sunlit (`α > 0°`) vs dark (`α ≤ 0°`)** | **`+29.45%` `[+25.63, +33.10]`** | **`+17.13%` `[+13.05, +21.22]`** | **`+24.90%` `[+15.96, +33.97]`** |
| `OR_MH` sun-up vs sun-down | `1.4105` (`4d [1.3516, 1.4719]`) | — | `1.4080` (`4d [1.2751, 1.5548]`) |
| `OR_MH` noon `[6,18)` vs midnight | `1.3844` (`4d [1.3274, 1.4439]`) | — | `1.3706` (`4d [1.2420, 1.5125]`) |
| `C4` same-`(site, TST hr)` `TW` (centered) | `+3.72% ± 1.80%` `[+0.17, +7.18]` (`p = 0.039`) | — | `+8.72% ± 5.01%` `[−1.04, +18.38]` (`p = 0.082`) |
| **`C4` same-`(site, TST hr)` sun (centered)** | **`+14.29% ± 1.98%` `[+10.45, +18.16]`** (`p = 4.7e-13`) | — | **`+14.13% ± 5.59%` `[+3.39, +25.13]`** (`p = 0.012`) |

### Key findings beyond the primary `FAIL`

1. **Both temperate basins are robustly diurnal even inside the exact same clock hour:** Controlling simultaneously for fixed 24-hour clock curves and day-to-day whale abundance (`y − day_mean_y` within the exact same `(site, TST hour)`), sunlit hours beat dark hours by **`+14.29% ± 1.98%` (`p = 4.69e-13`, `58` cells, `59,444` h)** in the Atlantic and **`+14.13% ± 5.59%` (`p = 0.0115`, `4` cells, `10,076` h)** in Monterey — far cleaner than the fixed-clock-confounded `P2` contrast.
2. **Nocturnal dolphin masking (`#2760`) accounts for ~42% of the raw Atlantic day–night gap:** Dolphins occupy `19.96%` of recorded Atlantic 5-min bins. Dropping all dolphin-occupied bins lowers `C3_diel` from `+29.45%` to **`+17.13% [+13.05, +21.22]`** and `C1b_vs_midday` from `−16.10%` to **`−8.31% [−11.58, −5.04]`**, leaving the monotonic daytime plateau intact (Panel A: flat `0.087–0.090` up to sunset, then a sharp drop `0 h → +1 h: 0.0896 → 0.0738`).
3. **Atlantic north–south contrast (`HAT` outlier noted, not claimed):**
   - **North (`HZ..NFC`, `37.2°–41.1°N`, `6,219` d):** `C1 = −2.57% [−4.94, −0.14]` (all `6/6` sites `−4.45%` to `+0.25%`; `C3_diel` `+13.15%` to `+53.68%`).
   - **South (`HAT..JAX`, `30.3°–35.3°N`, `5,130` d):** `C1 = +12.76% [+7.78, +17.68]`, driven by **Cape Hatteras `HAT`** (`+15.21% [+9.70, +20.75]`, where `C3_diel = +55.13%`), while low-presence southern sites (`GS 3.2%`, `BP 0.5%`, `BS 1.7%`, `JAX 1.1%`) all have CIs spanning zero (`BS`/`JAX` slightly nocturnal in `C3_diel`).
4. **Sensitivities all agree:**
   - **Atlantic `C1`:** `±1.5 h: +1.23%`, `±3.0 h: −0.35%`, `±12°: +1.40%` (all `C1b` strictly negative: `−14.27%` to `−17.34%`).
   - **Monterey `C1`:** `±1.5 h: −11.19%`, `±3.0 h: −12.53%`, `±12°: −13.39%`, `10-min bins: −11.60%`, `all 2,710 calendar days: −12.20%`, pre `2018-12-17: −8.50%`, post `2018-12-17: −17.17%`.

## Independent verification

Pure-Python stdlib verifier [`check.py`](../../experiments/pacific-crepuscular/check.py) (zero shared code, zero NumPy/SciPy, independent Spencer 1971 solar geometry) passed **every check** (`VERIFY: PASS`):
- All `7/7` external input SHA-256 hashes exact; Atlantic header `HZ..JAX` and `315,360` grid rows exact.
- Spencer vs NOAA: Atlantic `C1` diff `8.39e-2`, `C1a` `1.43e-1`, `C1b` `4.13e-2`, `C3` `3.04e-2` (tol `0.75`), `OR_sun` `7.28e-4` (tol `0.02`); Monterey all-days `C1` diff `2.36e-1`, `C1a` `2.82e-1`, `C1b` `1.99e-1` (tol `0.75`).
- Exact algebraic replay from [`daily_atlantic_n.csv`](../../experiments/pacific-crepuscular/daily_atlantic_n.csv), [`daily_atlantic_s.csv`](../../experiments/pacific-crepuscular/daily_atlantic_s.csv), and [`daily_mars.csv`](../../experiments/pacific-crepuscular/daily_mars.csv): `max_abs_diff = 3.73e-14` (tol `1e-9`).

## Strongest limitations & next decisive test

1. **Blocked Aleutian `BD`/`KS` Cohort 1:** Because Dryad `doi:10.5061/dryad.4tmpg4fg2` blocked automated download (`HTTP 401/403`), the closest **subpolar high-latitude** test (`52°N`, matching Gulf of Alaska `#2995` latitude!) remains untested.
2. **Presence ≠ foraging rate:** Passive 5-min bin presence cannot distinguish genuine daytime foraging from diel shifts in echolocation depth, beam orientation, or unmodeled ambient noise (though `#2760` dolphin masking is directly removed in the Atlantic control).
3. **Next decisive test:** Run the exact same frozen `plan.md` crepuscular rule on **Western Aleutian `BD`/`KS` (`S2672G`)** once obtained via browser download, and on **raw Svalbard sound (`T-2918`, `78–79°N`)**, to test whether bimodal crepuscular peaks appear strictly at high latitudes (`> 50°N`) while temperate sites (`30°–41°N`) stay broadly diurnal.
