# Plan: Do smaller male sperm whales yield or change hunting behaviour when overlapping a larger bull? ("Свой / Чужой" IFF rival-size test)

- **Track / PR:** `[NEW]` (Stage 4: Listener) — PR number unassigned until contributor approves publication.
- **Owner:** `@kirill-developer`
- **Agent:** Antigravity (Gemini), under contributor direction; contributor reviews this plan locally before reading any row of `voices.csv.gz` / `delays.csv.gz`, and reviews results before any push or PR.
- **Status:** Pre-registered plan committed **before** opening any row of `experiments/who-clicks/voices.csv.gz` or `delays.csv.gz` (only SHA-256 checksums were computed).
- **Date:** 2026-12-26

## One-sentence question

Because a sperm whale click's inter-pulse interval (`IPI`, "voice") is an unforgeable biometric badge of head/body size ("Свой / Чужой" / IFF transponder), when two **unequal-size** hunting males (`|ΔIPI| >= 0.30 ms`, `>= 5°` apart) share the same seafloor array cluster in [`S09 WhaleSonic`](../../SOURCES.md#s09-whalesonic), does the **smaller** male leave the area before the **larger** bull (**Arm 1**), or slow/quiet its clicks more during overlap than during solo foraging (**Arm 2**), or yield faster when intruding on an established resident (**Arm 3**)?

## Closest result, shared encounters, and distinguishing observation

- **Closest results:**
  - **[T-2686](../../discoveries/who-clicks.md)** (`@gulldan`) built the `12`-night dev / `38`-night test split on `S09` `BottomHydrophones`, validated `IPI` voice persistence (`92.3%` across far clusters, `84.0%` after `1–3 min`), and tested **size-symmetric** ending coincidence (`14/84` vs `11%`, `p = 0.13`, undecided) — **never testing size-asymmetric yielding (`Big` vs `Small`), overlap-vs-solo pace/level DiD, or territorial resident advantage**.
  - **[T-1760](../../theories/current/newcomer.md)** (`@AndreyBobrov`, `ADEON`) tested whether residents shift depth or leave in the single minute after a newcomer appears (`+1.7 m`, odds `0.88`, undetermined) — **without biometric body size (`IPI`) or multi-hour visits**.
  - **[T-3143](https://github.com/DenisSergeevitch/whales2human/pull/3143)** (`@kirill-developer`, `S09` `12–36 kHz` broadband) ruled out `> 3–5°` sonar-beam head turns over `25 s` after routine pauses/restarts (`+0.24 dB`, `100.0%` planted power; **different outcome and cue** — routine click blinks vs biometric rival size over multi-hour visits).
  - **[T-2069](../../theories/failed/start-stop.md)** tested whether hunting whales start or stop clicking together (`<= 3%` habit), not who yields to whom by size.
- **Shared encounters:** Our Test inputs are the published `38`-night `T-2686` tables ([`voices.csv.gz`](../who-clicks/voices.csv.gz), [`delays.csv.gz`](../who-clicks/delays.csv.gz)). None of their rows have been read or scored for size-asymmetric yielding, overlap-vs-solo DiD, or resident/intruder ordering.
- **Distinguishing observation:** Larger bulls might simply have slightly longer intrinsic visits (dev `corr(v_med, dur_min) = +0.194`), or two whales on the same night might share prey/environment. Comparing `P_obs(Small leaves first)` against **`10,000` within-site visit-night permutations** preserves every whale's exact `v_med`, duration, start time, end time, and censoring — isolating *co-occurrence* yielding from intrinsic size-duration bias. Comparing same-group pairs against **same-night across-group pairs (`A vs B`, `4 km` apart)** separates local rivalry from night-wide context. In Arm 2, the **within-visit overlap-vs-solo Difference-in-Differences (DiD)** subtracts each whale's own solo foraging baseline and any shared environment shift.

## Pinned `T-2686` inputs (SHA-256 verified)

| File | Role | SHA-256 |
| --- | --- | --- |
| `experiments/who-clicks/development.csv.gz` | Dev calibration (`12` nights, `6,944` rows) | `18661e7bd12f0519d07f74715268b7555aefb6eaf0a57e9053c1c54e29e211f5` |
| `experiments/who-clicks/voices.csv.gz` | **Sealed Test (`38` nights, 0 rows read)** | `eee7e74a960096c22a32f81af5fb56680d6ae0109124bdc7fffd4a87972603e1` |
| `experiments/who-clicks/delays.csv.gz` | **Sealed Test split-track guard (0 rows read)** | `c2cb408aabd400d45a7f40fc2efa1b7e4077dbd31c380b0313b0c78a3f4eddf5` |
| `experiments/who-clicks/noise.csv.gz` | Reference only (checksum pinned, unused) | `4d6c47da0ab54b8783d00b22ead0843c916bbb42a3973ca256a93842360679ee` |

## Development calibration (`development.csv.gz`, 12 nights, 135 visits)

Verified end-to-end run of [`iff_rival.py`](iff_rival.py) strictly on `development.csv.gz` (before touching `voices.csv.gz`):
- **Arm 1 (`|ΔIPI| >= 0.30 ms`, uncensored ends, no ties):** `n = 50` pairs (`9` nights), `P_obs(Small leaves first) = 58.0%` vs `10,000`-permutation null **`52.8%`** (`Δ = +5.2 pp`, `95% CI [-5.8, +17.5 pp]`, `p_perm_1s = 0.233`), same-night across-group `A vs B = 40.6%` (`n = 32`), `median(rem_Big − rem_Small) = +12.5 min`, `|ΔIPI| >= 0.50 ms` = `62.1%` (`n = 29`). Projected `38`-night supply: **`~158` pairs** (giving `~82–99%` power at `+10–15 pp`).
- **Arm 2 (`>= 2` overlap mins & `>= 2` solo mins per whale):** `n = 59` pairs (`10` nights), `DiD_gap = +0.0126 s` (`sd = 0.2581 s`, `p = 0.709`), `DiD_lev = -0.299 dB` (`sd = 4.879 dB`, `p = 0.645`). Projected `38`-night supply: **`~187` pairs** (giving `~99%` power at `0.08 s` or `1.5 dB`).
- **Arm 3 (territorial secondary, `|t0_A − t0_B| >= 10 min`):** `n = 35`, `P_obs(Intruder leaves first) = 71.4%` vs `53.6%` perm null (`p = 0.019`), **but** same-night across-group `A vs B` was **`60.7%` (`n = 28`)** — demonstrating why the `A vs B` control is essential to guard against start-time/nesting artifacts. `Δ_interact = +11.9 pp` (`p = 0.335`).

## Exact frozen method (matches [`iff_rival.py`](iff_rival.py))

1. **Clear trains & visits (exact `T-2686` Rule 19):** Keep rows with `share < 0.30`, `quality >= 2.0`, `voice > 5.75 ms`. Assign `night = UTC − 12 h` and `t_rel` = seconds since `20:00 UTC`. Within each `(night, site)`, sort by `(time, voice)` and greedily assign each row to the open visit last seen `<= 2,700 s` (`45 min`) earlier whose median of its last 9 readings is nearest and within `0.12 ms` (skipping duplicate-minute readings for the same visit). Keep visits with `>= 4` readings; `v_med = median(voice)`, `cens_end = (t1_rel >= 26,100 s)` (`03:15 UTC`, exact `T-2686` Rule 21).
2. **Unequal-size encounter pairs:** All unordered same-`(night, site)` pairs with `|v_med_A − v_med_B| >= 0.30 ms` and `>= 1` shared clock minute with bearing separation `>= 5.0°`. Exclude any pair with `>= 3` agreeing hydrophones within `1.5 ms` in any shared minute in `delays.csv.gz` (`T-2686` `split.py` one-whale-twice guard). Label `Big` (larger `v_med`) and `Small` (smaller `v_med`).
3. **Arm 1 (Primary — Biometric Size-Dominance Yielding):** Uncensored ends (`not cens_end`) and `t1_Small != t1_Big`. Score `Δ_yield = P_obs(Small leaves first) − P_perm_mean` against `10,000` within-site visit-night permutations (seed `20261226`). Uncertainty: `4,000`-draw whole-night cluster bootstrap 95% CI, leave-one-night-out `min_lono_delta`, plus descriptive controls (`A vs B` across-group, `|Δlev| <= 3.0 dB` equally loud, `|ΔIPI| >= 0.50 ms`, `median(rem_Big − rem_Small)`).
4. **Arm 2 (Co-Primary — Asymmetric Overlap-vs-Solo Pace & Loudness DiD):** Both `Big` and `Small` have `>= 2` shared overlap minutes and `>= 2` solo minutes (minutes without that partner). Score `DiD_gap = mean[(med_gap(S_ov) − med_gap(S_so)) − (med_gap(B_ov) − med_gap(B_so))]` and `DiD_lev` analogously, with `10,000` within-pair sign-flip permutations, `4,000`-draw whole-night bootstrap 95% CI, and leave-one-night-out.
5. **Arm 3 (Secondary — Territorial Intruder & Size × Resident Interaction):** Uncensored ends with `|t0_A − t0_B| >= 600 s`. Report `P(Intruder leaves first)` vs `10,000`-permutation null and same-night `A vs B` across-group control, plus `Δ_interact = P(Small intruder | Big resident) − P(Big intruder | Small resident)`.
6. **Planted power (`2,000` reps, using actual scored sample sizes, `p_perm_null`, and `sd`):** Arm 1 at `+0, +10, +15, +20 pp`; Arm 2 at `0, +0.05, +0.08, +0.10 s` and `0, -1.0, -1.5, -2.0 dB`.

## Pre-registered verdict rules

- **Arm 1 (`yield`):** Support requires `n_pairs >= 60`, `n_nights >= 8`, and `power(+15pp) >= 80%`. Otherwise `INCONCLUSIVE (underpowered)`. Passes iff support met, `Δ_yield > 0`, one-sided `p_perm_1s < 0.05`, whole-night 95% CI for `Δ_yield > 0`, `min_lono_delta > 0`, and `P_obs > P_across_group_ab`. Otherwise `FAILED (well-powered null)` (two-sided reversal noted if `Δ_yield < 0` and `p_perm_2s < 0.05`).
- **Arm 2 (`did`):** Support requires `n_pairs >= 60`, `n_nights >= 8`, `power_gap(0.08s) >= 80%`, and `power_lev(-1.5dB) >= 80%`. Either `DiD_gap` or `DiD_lev` passes iff two-sided `p_sign < 0.05`, whole-night 95% CI excludes `0`, and every leave-one-night-out keeps the same sign.
- **Arm 3 (`territorial`):** Secondary descriptive / hypothesis-generating only; never decides the primary verdict.

## Replay command (offline, `< 5 s`, zero downloads)

```sh
python3 -I experiments/s09-iff-rival-size/iff_rival.py \
  --table experiments/who-clicks/voices.csv.gz \
  --sha256 eee7e74a960096c22a32f81af5fb56680d6ae0109124bdc7fffd4a87972603e1 \
  --delays experiments/who-clicks/delays.csv.gz \
  --delays-sha256 c2cb408aabd400d45a7f40fc2efa1b7e4077dbd31c380b0313b0c78a3f4eddf5 \
  --out-dir experiments/s09-iff-rival-size/results
```
