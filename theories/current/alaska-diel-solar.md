# T-2995 · Subarctic North Pacific solar diel test on 5 Gulf of Alaska HARPs (`S2672G`)

**Verdict (frozen primary rule):** **`INCONCLUSIVE`** (statistically significant positive sunlight contrast `+7.02%`, 95% CI `[+2.28, +11.81]`, `p_block = 0.00460`, **opposite in sign to Svalbard `#2918`**, straddling the pre-registered `+10.0%` effect-size bar; `OR_sun = 1.1241 [1.0404, 1.2146]` excludes `1.0`, while `OR_noon = 1.0652 [0.9893, 1.1468]` crosses `1.0`) · Track: `T-2995` · Owner: `@QuiltyVal` · PR: [#2995](https://github.com/DenisSergeevitch/whales2human/pull/2995).

![T-2995 Gulf of Alaska solar diel results across 5 HARPs](../../experiments/alaska-diel-solar/results.png)

## One-sentence takeaway

Across **85,576 hourly rows (`3,573` mixed-light site-days, `525` 7-day blocks)** at five Gulf of Alaska recorders (`56.2°N–58.7°N`, `858–1,200 m`, `2011–2019`), sperm whales are heard **+7.02% more often in sunlight than darkness** (`[+2.28, +11.81]`, `p_block = 0.00460`, all `5/5` sites positive, `+17.84%` outside `CB`), staying **`INCONCLUSIVE`** against the frozen `+10.0%` bar; **post-review correction (2026-12-28):** frozen `P2` (`+8.45%`) does **not** rule out a fixed clock because any year-round midnight trough also makes `P2` positive (`+3.63%`–`+4.00%` under a fixed-clock null), while an **exploratory** same-`(site, TST hour)` day-centered comparison still shows sunlit `>` dark (**`+4.71% ± 1.77%`**, `[+1.23, +8.14]`, `p_wald = 0.0078`) with morning hours positive (`04–06 TST: +15%..+19%`) and afternoon hours negative (`15–18 TST: −4%..−9%`), consistent with the post-scoring dawn+dusk crepuscular shape in `P4`.

## Pre-registration, execution chronology & provenance

- **Frozen commit (pushed in Draft PR `#2995` before reading any click rates by hour or solar elevation):** `d25a3d131` ([`plan.md`](../../experiments/alaska-diel-solar/plan.md), [`score.py`](../../experiments/alaska-diel-solar/score.py), [`check.py`](../../experiments/alaska-diel-solar/check.py), [`inputs.sha256`](../../experiments/alaska-diel-solar/inputs.sha256)).
- **Exact UTC execution chronology (requested in PR `#2995` Review #1):**
  - `2026-12-25 15:39:27 UTC` — Freeze commit `d25a3d131` created locally (`plan.md`, `score.py`, `check.py`, `inputs.sha256`). Prior to this commit, only file headers, `wc -l`, `shasum -a 256`, and synthetic `score.py --self-test` were run — **zero real-data click rates by hour or solar elevation were computed or seen**.
  - `2026-12-25 15:39:59 UTC` — `d25a3d131` pushed and Draft PR `#2995` opened.
  - `2026-12-25 15:40:00–15:40:45 UTC` — First run of `score.py` (~2 s on the 85,576 already-local repo CSV rows) and `check.py` (~1 s), followed by `make_plot.py`, visual inspection via `read_file`, and a legend adjustment.
  - `2026-12-25 15:40:45–15:41:38 UTC` — Autonomous agent (`Antigravity`) wrote this page and updated all 5 ledgers in one parallel edit batch, committing `b3df05bb5` at `15:41:38 UTC`, pushing and marking `#2995` ready at `15:41:46 UTC`. (The 107 s gap between PR open and rename reflects automated agent execution on local files already inside the repository, not pre-scoring before `d25a3d131`.)
- **Zero post-freeze changes to `plan.md`, `score.py`, `check.py`, `summary.json`, or tolerances.** The post-review exploratory check lives in a separate script ([`exploratory_same_hour.py`](../../experiments/alaska-diel-solar/exploratory_same_hour.py)).
- **Source (`S2672G`, CC0):** Natalie Posdaljian, Alba Solsona-Berga, John A. Hildebrand, Caroline Soderstjerna, Sean M. Wiggins, Kieran Lenssen and Simone Baumann-Pickering (2024), *PLOS ONE* 19(7): e0285068 (`doi:10.1371/journal.pone.0285068`), Dryad `doi:10.5061/dryad.4tmpg4fg2` (`AllSites_HourlyBinaryData.csv`, SHA-256 `25d6772626ae6e3a8283007f25af4a09278c174c78335723b3a59870e8ec2fa9`). We read the 6 CC0 site CSVs extracted deterministically by `experiments/killer-whale-visits/hourly_rows.py` already committed in `experiments/killer-whale-visits/hourly/` (`AB.csv`, `CB-1.csv`, `CB-2.csv`, `KOA.csv`, `PT.csv`, `QN.csv`). No raw audio or external files were downloaded or copied.
- **Stage & scope:** Stage 3 passive-acoustic diel/solar ecology; zero listener or communication claim. **`README.md` discovery table and `assets/progress.json` are untouched.**
- **Closest prior work:** `T-2802` (Gulf of Mexico `27–29°N` pre-sunrise quiet at `S3`/`S9`, not `S6`), `T-2807` (Monterey `36.7°N` no pre-sunrise hole; daytime step-up), `T-2851` (Gulf 2015 null), `T-2900` (Gulf sunset null), `T-2918` (Svalbard `78–79°N` Arctic: **fewer** clicks in noon half `OR = 0.59 [0.39, 0.89]`, sunlight `OR = 0.67 [0.42, 1.07]`), and `T-2672` / `T-2784` (same `S2672G` table, which showed clicks have no midnight-UTC jump while size classes do).

## QC summary

- Raw rows: `85,576` (`AB`: `3,319`; `CB-1`: `26,114`; `CB-2`: `19,451`; `KOA`: `3,738`; `PT`: `16,228`; `QN`: `16,726`).
- Duplicate `(site, tbin)` keys dropped in primary analysis (DST spring-forward hours, cf. `#2784`): `7` keys (`14` rows).
- Qualifying mixed-light site-days (`≥ 4` sunlit & `≥ 4` dark hours, `Effort_Bin > 0`, `Effort_Sec ≥ 1800`): **`3,573`** (`525` 7-day blocks across years `2011–2015`, `2017–2019`; no `2016` deployment).

## Frozen primary & key secondary results ([`summary.json`](../../experiments/alaska-diel-solar/summary.json))

| Endpoint | `n` (days / blocks) | Sunlit mean `y` | Dark mean `y` | Relative contrast (95% 7-d block CI) | `p_block` | Note |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| **`P1` Primary (`α > 0°` vs `≤ 0°`)** | `3,573` / `525` | `0.17436` | `0.16253` | **`+7.02%` `[+2.28, +11.81]`** | **`0.00460`** | **`INCONCLUSIVE`** (CI straddles `+10%` bar) |
| `OR_MH` sun-up vs sun-down | `2,190` inf. d / `769` 4-d | — | — | **`OR = 1.1241`** (`4d [1.0404, 1.2146]`, `7d [1.0384, 1.2177]`) | `p4 = 0.00311` | Excludes `1.0` |
| `OR_MH` noon `[6,18)` vs midnight | `2,194` inf. d / `770` 4-d | — | — | `OR = 1.0652` (`4d [0.9893, 1.1468]`, `7d [0.9887, 1.1471]`) | `p4 = 0.09374` | Crosses `1.0` (`#2918`-matched) |
| **`P2` Summer midnight half** (`TST ∉ [6,18)`) | `1,909` / `290` | `0.20459` | `0.17612` | **`+14.95%` `[+9.81, +20.28]`** | **`0.00010`** | Dawn/dusk peaks sit inside midnight half |
| `P2` Winter noon half (`TST ∈ [6,18)`) | `1,462` / `217` | `0.15040` | `0.15373` | `−2.19%` `[−9.54, +4.73]` | `0.54065` | Midday dip vs `07:00`/`15–16:00` twilight |
| **`P2` Combined discordant** | **`3,371` / `505`** | `0.18109` | `0.16641` | **`+8.45%` `[+4.24, +12.67]`** | **`0.00020`** | **Confounded by midnight trough** *(see post-review note below)* |

> **Post-review correction on `P2` (2026-12-28, caught by `@DenisSergeevitch` in `#2995` Review #1):** An earlier revision stated that `P2` "confirms" the pattern tracks the seasonal sunrise/sunset shift. That claim is **wrong and withdrawn**: inside `TST ∉ [6,18)`, sunlit hours are always further from midnight than dark hours, so even a **fixed year-round midnight dip** yields positive `P2`. Replaying `P2` with each site's year-round average 24-hour profile substituted into every day ([`exploratory_same_hour.py`](../../experiments/alaska-diel-solar/exploratory_same_hour.py), [`exploratory_same_hour.json`](../../experiments/alaska-diel-solar/exploratory_same_hour.json)) gives **`combined = +4.00%`** (`summer_mid = +9.22%`, `winter_noon = −2.87%`; pooled profile: `+3.63%`, `+8.31%`, `−2.29%`). The synthetic `fixed_clock_25` self-test missed this because it used a flat step at `6` and `18`.
>
> **Post-review exploratory check — exact same `(site, TST hour)` sunlit vs dark (`43` cells with `≥ 20` sunlit & `≥ 20` dark hours, `39,638` h, `526` 7-d blocks):**
> - **Raw same-hour (mixes seasonal abundance):** `+16.32% ± 7.42%` (`95% CI [+2.06, +31.30]`, `p_wald = 0.0279`, `p_boot = 0.0210`; equal-cell `+26.19% [+12.83, +39.71]`).
> - **Within-day centered (`y − day_mean_y`, removes both fixed 24-h clock curve and seasonal abundance):** **`+4.71% ± 1.77%` (`95% CI [+1.23, +8.14]`, `p_wald = 0.0078`, `p_boot = 0.0104`; equal-cell `+6.22% [+2.76, +9.78]`)**.
> - **Per-TST-hour day-centered pattern:** all `6/6` morning hours are positive (`03: +7.31%`, `04: +18.66%`, `05: +18.77%`, `06: +15.12%`, `07: +2.22%`, `08: +2.99%`), while afternoon `15–18 TST` are negative (`15: −4.61%`, `16: −9.47%`, `17: −5.88%`, `18: −3.75%`) and late evening returns positive (`19: +1.92%`, `20: +6.62%`) — matching winter dusk (`15–17 TST`) vs bright summer afternoon and summer dawn (`04–06 TST`) vs dark winter night. Strictly exploratory; prospective testing is required.

### Per-site & leave-one-out (`P3`)

All **`5/5` sites are positive** (`equal-site mean = +15.97%`), and **without `CB` pooled** the effect is more than twice as large (**`+17.84%`**):

| Subset | Days (`blocks`) | Sunlit `y` | Dark `y` | `rel_pct` (95% 7-d CI) | `p_block` | `OR_sun` (4-d `t`-CI) | `OR_noon` (4-d `t`-CI) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `CB` (Kenai Slope, `58.7°N`) | `1,899` (`277`) | `0.25191` | `0.24212` | `+3.96%` `[−1.78, +9.37]` | `0.17018` | `1.0488` `[0.9517, 1.1559]` | `1.0285` `[0.9388, 1.1268]` |
| `PT` (Pratt Seamount, `56.2°N`) | `679` (`100`) | `0.05747` | `0.05234` | `+9.34%` `[−9.03, +28.02]` | `0.32107` | `1.1240` `[0.8835, 1.4299]` | `1.0538` `[0.8217, 1.3514]` |
| `QN` (Quinn Seamount, `56.3°N`) | `700` (`103`) | `0.09086` | `0.07175` | **`+23.50%` `[+8.53, +37.55]`** | `0.00360` | **`1.4050` `[1.1850, 1.6659]`** | **`1.2556` `[1.0651, 1.4802]`** |
| `KOA` (Kodiak Slope, `57.2°N`) | `156` (`24`) | `0.17586` | `0.15811` | `+10.63%` `[−5.36, +25.82]` | `0.20618` | `1.3037` `[0.9069, 1.8742]` | `1.0333` `[0.7385, 1.4457]` |
| `AB` (Abyssal Deep, `57.5°N`) | `139` (`21`) | `0.10473` | `0.07551` | `+32.42%` `[+1.43, +73.12]` | `0.09079` | `1.2756` `[0.7676, 2.1198]` | `1.1207` `[0.6499, 1.9325]` |
| **Without `CB` (`PT+QN+KOA+AB`)** | **`1,674` (`248`)** | `0.08639` | `0.07224` | **`+17.84%` `[+8.24, +27.36]`** | **`0.00040`** | **`1.2868` `[1.1344, 1.4598]`** | **`1.1432` `[1.0081, 1.2963]`** |

- **Leave-one-year-out (`8/8` years positive, every 95% CI excludes `0`):** dropping `2011`: `+7.16%` (`p = 0.0057`); `2012`: `+6.96%` (`0.0099`); `2013`: `+6.29%` (`0.0162`); `2014`: `+8.53%` (`0.0011`); `2015`: `+5.70%` (`0.0297`); `2017`: `+7.46%` (`0.0055`); `2018`: `+5.66%` (`0.0292`); `2019`: `+8.61%` (`0.0012`).

## Why `INCONCLUSIVE`? Crepuscular (dawn + dusk) peaks in the frozen `P4` profiles

Inspecting the pre-registered `P4` hourly profiles ([`profiles.json`](../../experiments/alaska-diel-solar/profiles.json)) reveals a **symmetric bimodal twilight pattern** (explicitly reported as a **post-scoring shape observation**, not a pre-registered primary hypothesis):

- **Seasonal 5–6 h shift follows the sun:**
  - **Summer (`May–Jul`, Panel A):** trough near solar midnight (`00:00`: `0.1505`, `23:00`: `0.1520`), sharp dawn peak at **`03:00–05:00 TST` (`0.1979, 0.1993, 0.1919`)**, midday plateau (`~0.178–0.190`), and sharp dusk peak at **`19:00–21:00 TST` (`0.1926, 0.1962, 0.1921`)**.
  - **Winter (`Nov–Jan`, Panel A):** flat dark night (`~0.148–0.162`), dawn peak at **`07:00–09:00 TST` (`0.1674, 0.1764, 0.1707`)**, **midday dip (`11:00–13:00 TST`: `0.1602, 0.1541, 0.1595`)**, and dusk peak at **`15:00–17:00 TST` (`0.1783, 0.1797, 0.1752`)**.
- **Exact horizon-aligned symmetry (Panel D):**
  - **Sunrise (`n = 3,553`):** `−4 h: 0.1503` → `−3 h: 0.1523` → `−2 h: 0.1594` → `−1 h: 0.1739` → **`0 h: 0.1816`** → **`+1 h: 0.1827`** (`+21.6%` vs `−4 h`) → `+2 h: 0.1788` → `+3 h: 0.1749` → `+4 h: 0.1731`. Descriptive pre-sunrise contrast (`[−2, 0) h`): **`−0.06%`** vs mid, **`+10.12%`** vs before (no Gulf-style hourly pre-sunrise hole).
  - **Sunset (`n = 3,547`):** `−4 h: 0.1626` → `−3 h: 0.1695` → `−2 h: 0.1781` → **`−1 h: 0.1847`** (`+23.3%` vs `+3 h`) → **`0 h: 0.1831`** → `+1 h: 0.1771` → `+2 h: 0.1602` → `+3 h: 0.1498` → `+4 h: 0.1505`.
- Because `−1 h` before sunrise and `−1 h` before sunset carry twilight energy while midnight and winter midday dip, splitting at `α = 0°` blurs the peaks (`+7.02%`), whereas splitting at civil twilight (`α > −6°`) separates the twin peaks from deep night (**`+11.39% [+6.27, +16.53]`, `p = 0.00010`, `OR_sun = 1.1964 [1.1029, 1.2978]`**).

## Sensitivities & midnight-UTC sanity check

| Check | `n_days` | `rel_pct` (95% CI) | `p_block` | `OR_sun` (4-d `t`-CI) |
| --- | ---: | ---: | ---: | ---: |
| Refraction `α > −0.833°` | `3,573` | `+7.40%` `[+2.49, +12.18]` | `0.00290` | `1.1274` `[1.0430, 1.2186]` |
| Civil twilight `α > −6.0°` | `3,411` | **`+11.39%` `[+6.27, +16.53]`** | `0.00010` | `1.1964` `[1.1029, 1.2978]` |
| Full effort (`12` bins, `3,600 s`) | `3,263` | `+7.59%` `[+2.58, +12.62]` | `0.00370` | `1.1412` `[1.0519, 1.2381]` |
| Keep duplicate DST hours | `3,573` | `+7.03%` `[+2.16, +11.75]` | `0.00400` | `1.1241` `[1.0404, 1.2146]` |
| Clicks per recorded hour | `3,573` | `+11.56%` `[+0.75, +22.02]` | `0.03470` | — |
| **Clicks per active 5-min bin** | `1,608` | **`+0.08%` `[−8.22, +8.23]`** | `0.98480` | — |
| `DJF` / `MAM` / `JJA` / `SON` | `792`/`762`/`1,135`/`884` | `−7.19%` / `+11.01%` / `+7.39%` / `+8.97%` | `.332`/`.015`/`.086`/`.059` | — |
| Active days only *(descriptive count; zero-click days drop out arithmetically)* | `2,279` | `+7.02%` `[+2.09, +11.88]` | `0.00560` | — |

- **Presence, not click density:** `clicks_per_active_bin = +0.08%` (`75.52` vs `75.45` clicks/bin, `p = 0.985`) — when clicks are present in a 5-min bin, rate is indistinguishable between sunlight and darkness.
- **Midnight-UTC sanity check (confirming `#2784`):** Across `3,545` `23:00→00:00 UTC` transitions vs `81,657` other hourly transitions, `mean |Δy|` is `0.0723` vs `0.0732` (slightly smaller at midnight UTC), and `mean Δy` is `+0.00275` vs `−0.00014` (`mean ΔCount_Click` `+11.50` vs `−0.51`; note `00:00 UTC ≈ 14:00 TST` sits on the winter afternoon climb toward dusk at `15:00 TST`).

## Independent verification

Pure-Python stdlib verifier [`check.py`](../../experiments/alaska-diel-solar/check.py) (zero shared code, zero NumPy/SciPy, independent Spencer 1971 / Duffie–Beckman solar equations) passed **every pre-registered tolerance** on the first run (`VERIFY: PASS`):
- All `6/6` input SHA-256 hashes exact; `raw_rows = 85,576`, `dup_keys = 7`, `dup_rows = 14`, `OR_noon n_informative_days = 2,194` exact.
- Spencer vs NOAA: `P1 rel_pct` `7.0210%` vs `7.0232%` (`diff = 2.18e-3`, tol `0.50`); `OR_sun` diff `7.94e-4` (tol `0.015`); `OR_noon` diff `9.49e-5` (tol `0.005`); all `5/5` sites and `without_CB` within `0.451` pts (tol `0.50`).
- Exact algebraic replay from [`daily.csv`](../../experiments/alaska-diel-solar/daily.csv): `max_abs_diff = 2.78e-17` on means/diff, `1.69e-14` on `rel_pct`, `4.44e-16` on `OR_sun` 4-d `t`-CI.

## Strongest limitations & next decisive test

1. **1-hour bin resolution:** Cannot rule out a brief `< 30 min` pre-sunrise silence like `T-2802` (`S3`/`S9`).
2. **Presence ≠ foraging rate & noise confounding:** Passive click presence cannot separate genuine crepuscular hunting (e.g., following vertically migrating prey at dawn/dusk) from diel shifts in click orientation, group range, or ambient/biological masking noise.
3. **Post-scoring crepuscular finding:** The symmetric sunrise+sunset peak pattern emerged from inspecting `P4` and **must be tested prospectively** on an independent high-latitude archive.
4. **Next decisive test:** Pre-register a **twilight-vs-deep-night/midday crepuscular test** (explicitly contrasting `|t − t_sr| <= 2 h` or `|t − t_ss| <= 2 h` against both midnight and midday, and testing 30-min pre-sunrise bins) on an independent subpolar/high-latitude dataset such as **Monterey MARS (`S470O`)**, **Svalbard (`T-2918` raw AWI 2016/17 & 2022/23 sound)**, or the **Bering Sea/Aleutian Islands (`BD`, `KS`)** sites in full Dryad `S2672G`, ideally paired with ambient-noise levels.
