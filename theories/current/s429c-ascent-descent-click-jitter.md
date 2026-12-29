# T-2972 · Ascent vs. Descent Transit Click-to-Click Timing Jitter Across Seven Regions (`S429C`)

- **PR:** [#2972](https://github.com/DenisSergeevitch/whales2human/pull/2972) (`@kviz781`)
- **Stage:** Stage 3 (within-dive transit click-to-click timing stability across 7 regions; zero listener claim)
- **Frozen plan:** [`experiments/s429c-ascent-descent-click-jitter/plan.md`](../../experiments/s429c-ascent-descent-click-jitter/plan.md) (committed and pushed at `e669dc31b` before scoring)
- **Verdict:** **`TRANSIT_JITTER_ASYMMETRIC`** — during strict transit (`0 <= z <= 0.75 * max_dive_z`) of deep foraging dives (`max_dive_z >= 200 m`), using strictly consecutive full-record `usual()` click triples so boundary crossings cannot inject artificial jumps, click-to-click **relative** timing jitter (`SD(diff(ln ICI)) / sqrt(2)`) is systematically **higher on ascent (`0.0650`) than on descent (`0.0557`)** across `107` listed `S429C` tags spanning `83` recording days (`602` dives, `d_tag = +0.1014`, `69/107` positive, `p_tag = 0.0045`, `95% CI [+0.0294, +0.1741]`, `6/7` regions positive, equal-region `+0.1695`, `p_reg = 0.0469`). The asymmetry strengthens under depth-matched mid-water transit (`G1`, `200..0.75 z_max`: `+0.1372`, `p_tag = 0.0006`) and under robust `MAD` (`G2`: `+0.3416`, `95/107` tags positive, `p_tag = 0.0001`). **After-score caveats (retaining frozen `P1`/`G1`/`G2` eligibility):** `P1` passes the frozen `0.01` rule by tag (`p = 0.0045`, `602` dives) but misses it by day (`83` days: `+0.0953`, `59/83` pos, `p = 0.0126`, CI `[+0.0155, +0.1680]`, while day-level `G1` on `82` days and `G2` on `83` days hold at `p <= 0.0004`); measured in **seconds** rather than relative `ln(ICI)`, `SD` reverses (`-0.1203`, `49/107`), while `MAD` stays positive (`+0.1991`, Dominica `-0.0236`) and within-dive pace-matched `SD` stays strongly positive (`+0.3333`, `91/107`).

## 1. Motivation and Scope

Earlier `S429C` studies showed that ascending transit clicks run slightly faster ([T-2463](ascent-descent-click-pace.md)) and include more extended click pauses ([PR #2960](https://github.com/DenisSergeevitch/whales2human/pull/2960), still open). Here we test **short-timescale click-to-click relative timing stability** (`SD(diff(ln ICI)) / sqrt(2)` across consecutive raw-record `usual()` click triples), comparing ascent vs. descent within the same dive. Because ascending intervals are shorter (~`14%` shorter in these triples), relative jitter (`ln ICI`) is **not** orthogonal to pace: constant absolute scatter in seconds mechanically raises relative jitter when intervals shorten, which we examine directly in the after-score checks below.

## 2. Dataset, Filtering, and Verification

- **Sources:** Pinned `S429C` `clall.txt` (`26606776...`) and `ListOfTagsUsed.txt` (`47565640...`), SHA-256 verified at runtime (never committed).
- **Consecutive-triple hygiene:** Uniform `usual()` applied to every tag; differences `ln(ici_2) - ln(ici_1)` computed only on three consecutive clicks in the full dive record that all lie inside the depth band with both intervals in `(0.20, 2.50] s`.
- **Self-test & independent verification:**
  - `score.py --self-test`: equal jitter gave `d_tag = -0.0028` (`p_tag = 0.7465`); planted `1.5x` ascent jitter gave `+0.4080` (vs `ln 1.5 = 0.4055`, `p_tag = 0.0001`); double-boundary-crossing constant-ICI dive gave `1.194e-15` jitter.
  - Independent pure-Python stdlib `check.py` (zero `numpy`/`scipy`) verified all 4 cohorts and equal-region means to `max abs diff = 2.776e-17 < 1e-9`.

## 3. Frozen Results (Seed `20261224`)

| Cohort / Guard | Tags | Dives | Mean Descent Jitter | Mean Ascent Jitter | `d_tag` (`ln(asc / desc)`) | Pos / Total | `p_tag` | 95% Tag Bootstrap CI |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| **`P1` transit `SD` (listed)** | **107** | **602** | **0.0557** | **0.0650** | **`+0.1014`** | **69 / 107** | **`0.0045`** | **`[+0.0294, +0.1741]`** |
| `G1` mid-water `200..0.75 z_max` | 106 | 606 | 0.0533 | 0.0646 | `+0.1372` | 70 / 106 | `0.0006` | `[+0.0628, +0.2096]` |
| `G2` transit `MAD` (listed) | 107 | 602 | 0.0218 | 0.0319 | `+0.3416` | 95 / 107 | `0.0001` | `[+0.2831, +0.4022]` |
| `G3` all `clall.txt` tags (incl. sonar-exposed unlisted tags) | 138 | 834 | 0.0612 | 0.0763 | `+0.1531` | 98 / 138 | `0.0001` | `[+0.0917, +0.2167]` |

### Regional Breakdown (`P1`, 6/7 Regions Positive; Equal-Region Mean `+0.1695`, Exact `p_region = 0.0469`)

| Region | Tags | Mean `d_tag` | Pos / Total Tags |
| --- | ---: | ---: | ---: |
| Azores | 28 | `+0.1484` | 19 / 28 |
| Delaware | 7 | `+0.2149` | 5 / 7 |
| Dominica | 31 | `+0.0316` | 18 / 31 |
| GoM | 21 | `-0.0403` | 9 / 21 |
| Kaikoura | 6 | `+0.1024` | 5 / 6 |
| Mediterranean | 5 | `+0.5318` | 5 / 5 |
| Norway | 9 | `+0.1980` | 8 / 9 |

### After-Score Checks: Day Clustering, Seconds Scale, and Pace Matching (Added 2026-12-26 After Review)

*Chosen after seeing the frozen results above; reproducible via `python experiments/s429c-ascent-descent-click-jitter/posthoc.py --data-dir /path/to/s429c` (seed `20261224`):*

1. **Shared recording days (`107` tags across `83` recording days; `19` shared days carry `43` tags):** Collapsing tags to one value per recording day gives:
   - `P1` (day-level, `83` days, frozen `602` dives / `20` triples per leg): **`+0.0953`** (`59/83` pos, `p = 0.0126`, 95% CI `[+0.0155, +0.1680]`) — **`P1` passes the frozen `0.01` threshold by tag (`p = 0.0045`) but misses it by day**.
   - `G1` mid-water (day-level, `82` days, frozen `106` tags / `606` dives / `350 m` min dive / `15` triples per leg): **`+0.1317`** (`58/82` pos, `p = 0.0004`, CI `[+0.0632, +0.2020]`).
   - `G2` `MAD` (day-level, `83` days, frozen `602` dives): **`+0.3427`** (`76/83` pos, `p = 0.0001`, CI `[+0.2799, +0.4098]`).
2. **Seconds scale vs. pace-matched triples:** Because ascending intervals in these triples are ~`14%` shorter, constant absolute scatter in seconds inflates relative (`ln ICI`) jitter:
   - **Seconds-scale `SD` (`107` tags, frozen `602` dives):** reverses to **`-0.1203`** (`49/107` pos, `p = 0.0106`, CI `[-0.2186, -0.0373]`).
   - **Seconds-scale `MAD` (`107` tags, frozen `602` dives):** stays positive at **`+0.1991`** (`74/107` pos, `p = 0.0001`, CI `[+0.1355, +0.2604]`), though Dominica is `-0.0236` (`31` tags).
   - **Within-dive pace-matched `SD` (`107` tags, frozen `602` dives, matching ascent/descent triples within `+-0.10` mean `ln ICI` without replacement):** stays strongly positive at **`+0.3333`** (`91/107` pos, `p = 0.0001`, CI `[+0.2713, +0.3945]`; maintainer's pace-matched recount `+0.24`, `88/107`).

## 4. Interpretation and Limits

1. **Higher relative click-to-click jitter on ascent (zero listener claim):** Across six of seven regions (`GoM` is the sole negative exception at `-0.0403`), ascending transit clicks exhibit ~`10.7%` higher `SD`-based relative jitter (`+0.1014` log-ratio) and ~`40.7%` higher `MAD`-based core relative jitter (`+0.3416`, `95/107` tags) than descending clicks. Day-level `G1` (`82` days, `p = 0.0004`), day-level `G2` (`83` days, `p = 0.0001`), and within-dive pace-matched `SD` (`+0.3333`, `91/107`) all remain positive, while day-level `P1` (`+0.0953`, `p = 0.0126`) misses the frozen `0.01` tag bar and raw seconds-scale `SD` reverses (`-0.1203`).
2. **Possible explanations (not separated here):** Higher ascent relative jitter reflects a combination of **shorter ascending intervals (pace scaling)** — which flips raw seconds-scale `SD` negative — plus excess timing scatter even at matched pace, which could stem from looser echolocation tracking when returning to the surface, intermittent switching between regular and slower/social/ascent clicks, or higher missed-click / off-axis SNR fluctuations on ascent.
3. **Next evidence needed:** Replicate on raw-audio DTAG deployments with verified click detections (ruling out missed clicks or SNR-driven detection jitter) and synchronous pitch/stroke rate.
