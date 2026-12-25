# Pre-registered plan: Subarctic North Pacific solar diel test on 5 Gulf of Alaska HARPs (`S2672G`)

- **Frozen before scoring:** This plan, `score.py`, `check.py`, and `inputs.sha256` are committed and pushed in a Draft PR **before** reading any click rates by hour or solar elevation from the `S2672G` CSVs. Only file headers, row counts, and SHA-256 hashes were checked before freezing.
- **Stage:** Stage 3 (passive-acoustic diel/solar ecology across 5 subarctic recorders; zero listener or communication claim).
- **Source:** [`S2672G`](../../SOURCES.md#s2672g-gulf-of-alaska-recorders) — Natalie Posdaljian et al. (2024), *PLOS ONE* 19(7): e0285068 (`doi:10.1371/journal.pone.0285068`), Dryad `doi:10.5061/dryad.4tmpg4fg2` (`AllSites_HourlyBinaryData.csv`, SHA-256 `25d6772626ae6e3a8283007f25af4a09278c174c78335723b3a59870e8ec2fa9`, CC0). We read the 6 site CSVs extracted deterministically by `experiments/killer-whale-visits/hourly_rows.py` already in `experiments/killer-whale-visits/hourly/` (`85,576` hourly rows; SHA-256 hashes pinned in [`inputs.sha256`](inputs.sha256)). No raw audio or external data is downloaded or copied.

## 1. Relation to closest prior work

Posdaljian et al. (2024) reported zero diel/solar tests on `S2672G`, and no PR in `whales2human` has tested diel/solar timing on `S2672G`. Our closest comparisons are `T-2802` (Gulf of Mexico `27–29°N` pre-sunrise dip at `S3`/`S9`, not `S6`), `T-2807` (Monterey `36.7°N` no pre-sunrise hole; daytime step-up `+22%`), `T-2851` (Gulf 2015 null), `T-2900` (Gulf sunset null), `T-2918` (Svalbard `78–79°N` Arctic: fewer clicks in noon half `OR = 0.59 [0.39, 0.89]`, sunlight `OR = 0.67 [0.42, 1.07]`), and `T-2672` / `T-2784` (which share this exact `S2672G` table for killer-whale visits and proved clicks show **no** midnight-UTC jump, unlike size classes). Zero acoustic recordings are shared with `T-2918`, `T-2807`, `T-2802`, `T-2851`, or `T-2900`; observing the **discordant-hour solar contrast** within fixed 12-hour clock halves separates true tracking of the >6-hour seasonal sunrise/sunset shift at `56°N–59°N` from any fixed local-clock or UTC artifact.

## 2. Competing hypotheses

1. **High-latitude nocturnal (`#2918` Svalbard direction):** sunlit hourly presence `<` dark presence (`rel_pct <= −10.0%`, `OR_MH < 1`), shifting with sunrise/sunset across seasons.
2. **Mid-latitude / Antarctic diurnal (`#2807` Monterey direction):** sunlit hourly presence `>` dark presence (`rel_pct >= +10.0%`, `OR_MH > 1`), shifting with sunrise/sunset across seasons.
3. **Null / flat:** `|rel_pct| < 10.0%` with 95% CI strictly inside `(−10.0%, +10.0%)`.
4. **Fixed-clock or detector artifact:** apparent difference tracks fixed 6–18 local solar clock rather than solar elevation in discordant shoulder hours (or jumps at midnight UTC).

## 3. Site coordinates (Table 1 of Posdaljian et al. 2024, `e0285068`)

| Site | Description | Depth (m) | Latitude (°N) | Longitude (°E) | Files |
| --- | --- | ---: | ---: | ---: | --- |
| `CB` | Kenai Continental Slope | 858–1,000 | `58.670` | `−148.025` | `CB-1.csv`, `CB-2.csv` |
| `PT` | Pratt Seamount | 987–989 | `56.243` | `−142.757` | `PT.csv` |
| `QN` | Quinn Seamount | 900–994 | `56.341` | `−145.185` | `QN.csv` |
| `AB` | Abyssal Deep | 1,200 | `57.514` | `−146.501` | `AB.csv` |
| `KOA` | Kodiak Island Slope | 1,000 | `57.224` | `−150.528` | `KOA.csv` |

Deployment coordinates within a site vary by `< 0.09°` (`< 22 s` of solar time), negligible for 1-hour bins.

## 4. Timestamp, solar geometry, and QC rules

- **Clock:** `tbin` (`%m/%d/%Y %H:%M`) is parsed as **UTC hour start**. Solar position is evaluated at **hour midpoint** (`tbin + 30 min`).
- **Solar geometry:** NOAA / Meeus astronomical equations in `score.py`; completely independent Spencer (1971) / Duffie–Beckman equations in pure-stdlib `check.py`. Primary sunlight indicator: geometric center elevation `α > 0.0°` (no refraction).
- **Duplicate `(site, tbin)` handling:** Explicitly addressing `#2784`'s 9 spring-forward DST rows, **all** rows belonging to any duplicated `(site, tbin)` are dropped in primary analysis; the exact dropped count is logged and an all-rows-retained sensitivity is reported.
- **Effort filter (primary):** `Effort_Bin > 0` and `Effort_Sec >= 1800`. Sensitivity: full hour (`Effort_Bin == 12` and `Effort_Sec == 3600`).
- **Local solar date:** `solar_day_int = floor((unix_utc_midpoint + lon_deg * 240.0) / 86400.0)` so each 24-hour day runs midnight-to-midnight in local mean solar time (note: UTC midnight is ~14:00 local solar time).
- **Qualifying mixed-light day (`P1`, `P3`):** `>= 4` sunlit hours (`α > 0°`) AND `>= 4` dark hours (`α <= 0°`).

## 5. Endpoints, inference, and random seed

Fixed RNG seed: `20261225`. All bootstrap intervals and permutation tests use `10,000` draws.

- **Hourly metrics:**
  - `y = Count_Bin / Effort_Bin` (fraction of 5-minute bins with clicks, `[0, 1]`).
  - `h = 1 if Count_Bin > 0 else 0` (binary hourly presence, matching `#2918`).
  - `c = Count_Click / (Effort_Sec / 3600.0)` (clicks per recorded hour).
- **`P1` (Primary — Within-day sunlight vs darkness):**
  - For each qualifying `(site, solar_day_int)`: `mean_day`, `mean_night`, `diff = mean_day - mean_night`.
  - Pooled relative contrast: `rel_pct = 100 * (mean(mean_day) - mean(mean_night)) / (0.5 * (mean(mean_day) + mean(mean_night)))`.
  - Inference: non-overlapping **7-day blocks** `(site, solar_day_int // 7)`; 10,000 block-bootstrap resamples for 95% CI; 10,000 whole-block sign-flip permutations of `diff` for two-sided `p_block`.
  - `#2918`-matched **Mantel–Haenszel odds ratio (`OR_MH`)** on binary `h` for both (a) `α > 0°` vs `α <= 0°` and (b) `noon-half` (`TST ∈ [6, 18)`) vs `midnight-half` (`TST ∉ [6, 18)`), reported with both 4-day block Student-`t` 95% CI (exact `#2918` formula) and 7-day block-bootstrap 95% CI.
- **`P2` (Seasonal >6-hour shift — Discordant-hour solar vs fixed-clock test):**
  - *Summer midnight-half (`TST ∉ [6, 18)`):* on `(site, solar_day_int)` with `>= 1` sunlit hour AND `>= 1` dark hour inside `TST ∉ [6, 18)`, compute `mean_sun - mean_dark` and `rel_pct` (7-day block bootstrap CI & `p_block`).
  - *Winter noon-half (`TST ∈ [6, 18)`):* on `(site, solar_day_int)` with `>= 1` sunlit hour AND `>= 1` dark hour inside `TST ∈ [6, 18)`, compute `mean_sun - mean_dark` and `rel_pct` (7-day block bootstrap CI & `p_block`).
  - *Combined discordant contrast:* pooled across both discordant regimes, holding the 12-hour solar-clock half strictly constant.
- **`P3` (Cross-site & leave-one-year-out robustness):**
  - Per-site `P1` (`CB`, `PT`, `QN`, `KOA`, `AB`), equal-site mean across sites with `>= 30` qualifying days, **without-`CB` pooled** (`PT + QN + KOA + AB`), and **leave-one-year-out** (each calendar year present in `solar_day_int` dropped in turn).
- **`P4` (Profiles, midnight-UTC sanity check, and sensitivities):**
  - 24-hour local true solar time (`TST` hour `0..23`) profile split by Summer (`May–Jul`) vs Winter (`Nov–Jan`).
  - Hourly profile relative to linearly interpolated sunrise (`t_sr`) and sunset (`t_ss`) over integer-hour bins `−4..+4`, plus descriptive pre-sunrise contrast (`[−2, 0)` vs midpoint of `[−4, −2)` and `[0, +2)`).
  - Midnight-UTC step check (`23:00 UTC → 00:00 UTC` mean `Δy` and `ΔCount_Click` vs all other consecutive-hour transitions), confirming `#2784`.
  - Sensitivities: refraction (`α > −0.833°`), civil twilight (`α > −6.0°`), full effort (`Effort_Bin == 12` & `Effort_Sec == 3600`), keep-duplicate-hours, `Count_Click / hr`, conditional `Count_Click / Count_Bin` (where `Count_Bin > 0`), seasonal quarters (`DJF`, `MAM`, `JJA`, `SON`), and active-days-only (`mean_day + mean_night > 0`, reported strictly as a descriptive count since zero-click days drop out arithmetically).

## 6. Pre-registered verdict criteria

- **Meaningful effect bar:** `|rel_pct| >= 10.0%`.
- **`SUPPORTED_DIURNAL`** (`SUPPORTED_NOCTURNAL`):
  1. Pooled `P1` 7-day block-bootstrap 95% CI excludes `0`, `p_block < 0.01`, and `|rel_pct| >= 10.0%` (positive for diurnal, negative for nocturnal);
  2. Same sign holds **without `CB`** (pooled `PT + QN + KOA + AB`) OR in `>= 4/5` sites with `>= 30` qualifying days;
  3. Same sign holds in every leave-one-year-out drop;
  4. `#2918`-matched `OR_MH` (both sun-up/down and noon/midnight) has matching sign with 95% CI (4-day block Student-`t` and 7-day block bootstrap) excluding `1.0`.
- **`FAIL`:** Pooled `P1` 7-day block-bootstrap 95% CI lies strictly inside `(−10.0%, +10.0%)`.
- **`INCONCLUSIVE` / `MIXED`:** Otherwise (e.g., statistically significant `< 10%` effect, CI straddles `±10%`, or `CB` and the other 4 sites disagree in sign).

## 7. Independent verification tolerances (`check.py`, pure Python stdlib)

`check.py` shares zero code with `score.py` and uses independent Spencer (1971) / Duffie–Beckman solar geometry. Pre-registered tolerances (no post-freeze widening):

- Input SHA-256 hashes, total raw rows, duplicate dropped count, site qualifying day counts (noon/midnight exact): exact match (`diff == 0`).
- `noon-half vs midnight-half` `OR_MH` and 4-day block Student-`t` CI: `|diff| <= 0.005`.
- `P1` sun-up/down (Spencer vs NOAA): `|diff_rel_pct| <= 0.50` pts, `|diff_abs| <= 0.001`, `|diff_OR| <= 0.015`.
- Exact algebraic replay from `score.py`'s exported `daily.csv`: `max_abs_diff < 1e-9`.
