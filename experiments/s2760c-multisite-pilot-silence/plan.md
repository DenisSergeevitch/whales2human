# Plan: Do deep-diving whales fall silent after pilot whale visits across 10 untouched Atlantic recorders? (`S2760C`)

- **Track / PR:** `[NEW]` (Stage 4: Listener — inter-species predator-avoidance silence with spatial placebo and sperm-whale contrast) — PR number unassigned until contributor approves publication.
- **Owner:** `@kirill-developer`
- **Agent:** Antigravity (Gemini), under contributor direction; contributor reviews this plan locally before any unseen site/species outcome is scored, and reviews results before any push or PR.
- **Status:** Pre-registered plan committed **before** computing any real outcome on any unseen site or species in `S2760C` (only already-published `Cuvier@HAT` was reproduced as a dev check; all supply counts and power calibration used strictly blind presence counts or `14..1,081`-day shifted visitor worlds).
- **Date:** 2026-12-26

## One-sentence question

Using the exact visit definitions of [T-2769](../../theories/current/quiet-for-pilot-whales.md) on the **10 completely untouched Atlantic seafloor recorders** of [`S2760C`](../../SOURCES.md#s2760c-toothed-whales-of-the-western-north-atlantic) (Cohen et al. 2023, `Zenodo 10017459`, CC0 1.0), do **shy beaked whales** (5 species, excluding `HAT` and `Gervais@GS`) click less in the `15–75 min` **after** a pilot-whale visit than in the `15–75 min` **before** it (`Direct After − Before`), more strongly than after length/loudness-matched **common dolphins**, more strongly than on **neighboring recorders `50–150 km` away without pilot whales** (**Spatial Placebo**), and in contrast to apex-sized **Atlantic sperm whales** across all `11` sites?

## Closest results, shared encounters, and distinguishing observation

- **Closest results:**
  - **[T-2769](../../theories/current/quiet-for-pilot-whales.md)** (`@NikitaZhidkov`) scored **`Cuvier@HAT` only** (`752` pilot visits, `+23.8%` missing after, `+9.5%` mirror before, `−9.8%` after dolphins; `Gervais@GS` secondary `+7%`, `157` visits, underpowered). Explicit next step named in `T-2769`: *"a second site with a rule fixed on `after minus before`, for both visitors."*
  - **[T-2760](../../theories/current/dolphin-masking.md)** showed that *while* dolphins click, `~31%` of sperm-whale 5-minute bins go missing (detector masking), returning within `5–10 min` — motivating the `15–75 min` post-visit scoring gap and exclusion of visitor-occupied bins.
  - **[T-2752](https://github.com/DenisSergeevitch/whales2human/pull/2752)** tested sperm whales after pilot whales in the Gulf of Mexico (`12%` fewer, not shown).
  - **[T-2757](../../theories/failed/boat-starts.md)** tested goose-beaked whales off Guadalupe Island after boat starts (`6.8%` missing over `4 h`, not shown).
- **Shared encounters:** **Zero overlap** between **Arm 1** (the `10` unseen Atlantic sites `HZ, OC, NC, BC, WC, NFC, GS, BP, BS, JAX`, excluding `HAT` entirely and excluding `Gervais@GS`) and `T-2769`'s scored `Cuvier@HAT` / `Gervais@GS`. **Arm 2** (Atlantic `SpermWhale`, all `11` sites) was never scored for `15–75 min` post-pilot silence.
- **Distinguishing observation:**
  1. **Direct `After − Before` (`Δ_AB = L_after − L_before`):** Removes slow day-to-day habitat differences that affect both sides equally.
  2. **Common-dolphin comparison (length & loudness weighted):** Removes generic visitor-driven detector masking or shared foraging conditions.
  3. **Supersystem Spatial Placebo (`50–150 km` neighbor without pilot whales):** Separates a **local acoustic reaction** (Site `i` drops, clean neighbor Site `j` stays flat) from a **regional water-mass / oceanographic shift** (both drop together).
  4. **Shifted-characteristics species contrast (shy beaked whales vs apex sperm whales):** On the exact same recorders and pilot-whale visits, predator-avoiding beaked whales should respond more strongly than adult sperm whales if the effect reflects predation fear rather than an array-wide artifact.

## Pinned `S2760C` inputs ([`inputs.sha256`](inputs.sha256), Zenodo `10017459`, CC0 1.0)

Ten `_5minBin.csv` tables downloaded and SHA-256 verified (`Kogia_5minBin.csv` returned HTTP 504 and is excluded): `Blainville`, `Cuvier`, `Gervais`, `RissoGg1`, `RissoGg2`, `ShortBeakedCommonDolphin`, `ShortFinnedPilotWhale`, `Sowerby`, `SpermWhale`, and `True`.

## Blind supply inventory & published `Cuvier@HAT` dev check

**Zero unseen outcomes computed.** Marginal presence and eligible visits with listener present in the `2 h` before (Pilot / Dolphin):

| Arm | Unseen Scope | Pilot / Dolphin visits (2 h before) | Active strata |
| --- | --- | ---: | ---: |
| **Arm 1 — Shy Beaked Whales** | `10` sites (excl. `HAT`, `Gervais@GS`): `386/1,062` `Cuvier`, `351/703` `Sowerby`, `146/414` `True`, `40/302` `Gervais`, `69/246` `Blainville` | **`992 / 2,727`** | **`22`** (`>= 0.1%` pres.) |
| **Arm 2 — Atlantic Sperm Whales** | All `11` sites (`HZ..JAX`) | **`2,187 / 4,750`** | **`11`** (`>= 0.5%` pres.) |
| **Arm 3 — Spatial Placebo** | Clean slope-neighbor visits (`0` pilot whales `±75 min` at neighbor) | **`3,726`** clean (`940` w/ beaked 2 h before) | `10` site pairs |

**Exact `T-2769` reproduction check on already-published `Cuvier@HAT` (`multisite_pilot.py --mode dev-check`):**
Expected exact match: `n_pilot = 752`, `missing = +0.238`, `mirror = +0.095`, `weighted_pilot = +0.220`, `weighted_dolphin = −0.098`, `n_dolphin = 370`.

## Blind shifted-table power & false-positive calibration (`40` worlds, zero real outcomes)

Shifting all visitor tables together by one shared whole-day offset (`14..1,081` days) preserves calendar clustering while removing every real visitor–listener link:

| Arm | Scenario | `n_matched` / `n_AB` | `T-2769` Matched-Before (power / FP) | **Direct `After − Before` (power / FP)** |
| --- | --- | ---: | ---: | ---: |
| **Arm 1 — Non-`HAT` Beaked** | Null (`0%`) | `503` / `11,353` | `0.0%` FP (`sd = 0.125`) | **`2.5%` FP** (`sd = 0.085`) |
| Arm 1 | Mask clicks *during* visit only | `500` / `11,346` | `0.0%` FP | **`2.5%` FP** |
| Arm 1 | Plant `25%` silence | `479` / `11,353` | `15.0%` power *(underpowered)* | **`70.0%` power** (`+0.231`, `p−d = +0.207`) |
| Arm 1 | Plant `35%` silence | `476` / `11,357` | `40.0%` power *(underpowered)* | **`97.5%` power** (`+0.302`, `p−d = +0.313`) |
| **Arm 2 — Atlantic Sperm** | Null (`0%`) | `1,513` / `5,431` | `2.5%` FP (`sd = 0.035`) | **`5.0%` FP** (`sd = 0.034`) |
| Arm 2 | Plant `15%` silence | `1,473` / `5,411` | `87.5%` power (`+0.129`) | **`90.0%` power** (`+0.126`, `p−d = +0.130`) |
| Arm 2 | Plant `20%` silence | `1,474` / `5,412` | `100.0%` power (`+0.193`) | **`100.0%` power** (`+0.170`, `p−d = +0.163`) |

## Exact frozen rules (matches [`multisite_pilot.py`](multisite_pilot.py))

1. **Visit & deployment definitions (exact `T-2769`):** `5`-min bins; gaps `>= 1 h` (`12` bins) start a new deployment (plus `2018-12-14 14:40 UTC` swap at `HAT`). Visits require `>= 2` visitor-positive bins, gaps `<= 75 min` (`15` bins), total span `< 6 h` (`72` bins). Dolphin visits exclude any pilot whale within `±75 min`.
2. **Primary metric — `Direct After − Before` (`Δ_AB`):** For every eligible visit with `>= 50%` clean bins (free of pilot, common dolphin, `RissoGg1`, `RissoGg2`) in both **`[last+15, last+75] min`** (`after`) and **`[first−75, first−15] min`** (`before`), compute clock-matched expectations across the same deployment (`2–30` days away, `±2 h` in `10`-min steps, visitor-free `±75 min`, requiring `>= 5` distinct days). Score:
   `Δ_AB = (1 − Σ o_aft / Σ exp_aft) − (1 − Σ o_bef / Σ exp_bef)`
   (`Δ_AB > 0` = more silence *after* than *before*).
3. **Dolphin weighting:** Length (`3` bins) × loudness (`4` bins, visitor clicks per active bin) cuts from Pilot visits; `b/(a+b)` for Pilot, `a/(a+b)` for Dolphin.
4. **Uncertainty:** `4,000`-draw whole-calendar-week cluster bootstrap (seed `20261226`), stretched **`1.25×`** around the point estimate (matching `T-2769`).
5. **Spatial Placebo (Arm 3):** For each Pilot visit at non-`HAT` Site `i`, map identical timestamps to nearest slope neighbor `j` (`HZ↔OC`, `OC↔NC`, `NC↔BC`, `BC↔WC`, `WC↔NFC`, `GS↔BP`, `BS↔BP`, `JAX↔BS`) requiring zero pilot whales within `±75 min` at `j`; score `j`'s active non-`HAT` beaked-whale strata.
6. **Secondary metric (reported alongside, never decides verdict):** Exact `T-2769` `Matched-Before` (`After`, `Mirror`, `After − Mirror`, weighted `Pilot` & `Dolphin`).

## Pre-registered verdict rules

- **Support floor (both arms):** `n_pilot >= 500` and `n_sites >= 5`; otherwise `INCONCLUSIVE (underpowered)`.
- **Arm 1 (`beaked_direct_ab`):**
  - `spatial_ok`: `5th pct(Δ_own − Δ_spatial) > 0` **OR** (`ci95_spatial` spans `0` AND `Δ_spatial < Δ_own / 2`).
  - `base_ok`: `Δ_AB(Pilot) >= 0.10`, stretched 95% CI `> 0`, `min_loso >= 0.05`, `min_lospo >= 0.05`, and `spatial_ok`.
  - **`QUIET AFTER PILOT WHALES`** iff `base_ok` AND `5th pct(weighted Pilot − Dolphin) > 0`.
  - **`QUIET AFTER BOTH`** iff `base_ok` AND weighted `Δ_AB(Dolphin) >= 0.10` with stretched 95% CI `> 0`.
  - **`NO SILENCE >= 25%`** iff stretched 95% CI lies wholly within `[−0.25, +0.25]`.
  - Otherwise **`UNDECIDED`**.
- **Arm 2 (`sperm_direct_ab`):** Same `base_ok` (without `lospo` or `spatial_ok`), with **`NO SILENCE >= 15%`** iff stretched 95% CI lies wholly within `[−0.15, +0.15]`.

## Replay commands (zero raw audio)

```sh
# 1. Verify published T-2769 Cuvier@HAT reproduction (dev check)
python3 -I experiments/s2760c-multisite-pilot-silence/multisite_pilot.py \
  --data-dir "$DATA" --mode dev-check --out-dir "$OUT"

# 2. Score all 3 pre-registered arms (ONLY after plan commit)
python3 -I experiments/s2760c-multisite-pilot-silence/multisite_pilot.py \
  --data-dir "$DATA" --mode score --out-dir experiments/s2760c-multisite-pilot-silence/results
```
