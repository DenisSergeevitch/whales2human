# S09 Biometric Rival-Size ("Свой / Чужой" / IFF) Yielding and Asymmetric Pace/Level Test

- **Status:** `FAILED` on both co-primary arms (Arm 1: `yield`; Arm 2: `did`). Post-review note: whole-night full-rule power reaches `>= 80%` for `1.5 dB` loudness (`82%`), straddles `80%` across scenarios for `+20 pp` yielding (`82%` with visits dealt out vs `78%` with nights drawn anew, so only the former reaches `80%`), and stays below `80%` for `+15 pp` yielding (`48–57%`) and `0.08–0.10 s` pace (`62–71%`).
- **PR:** `T-3341` · [#3341](https://github.com/DenisSergeevitch/whales2human/pull/3341) (`@kirill-developer`, branch `research/s09-iff-rival-size`)
- **Stage:** Stage 4: Listener (biometric size-badge rivalry over multi-hour visits)
- **Frozen plan commit:** `6b93b149b` ([`plan.md`](../../experiments/s09-iff-rival-size/plan.md), [`iff_rival.py`](../../experiments/s09-iff-rival-size/iff_rival.py)) — committed **before** opening any row of `voices.csv.gz` or `delays.csv.gz`
- **Data:** Offline replay of [T-2686](../../discoveries/who-clicks.md) (`@gulldan`) published 38-night [`S09 WhaleSonic`](../../SOURCES.md#s09-whalesonic) `BottomHydrophones` tables (`voices.csv.gz`, SHA-256 `eee7e74a960096c22a32f81af5fb56680d6ae0109124bdc7fffd4a87972603e1`; `delays.csv.gz`, SHA-256 `c2cb408aabd400d45a7f40fc2efa1b7e4077dbd31c380b0313b0c78a3f4eddf5`). Zero raw audio downloaded.
- **Verification:** Zero-shared-code [`recount.py`](../../experiments/s09-iff-rival-size/recount.py) → [`RECOUNT: PASS (26/26 checks)`](../../experiments/s09-iff-rival-size/results/recount.txt)

![S09 biometric rival-size (IFF) 4-panel summary chart](../../experiments/s09-iff-rival-size/iff-result.png)

## One-sentence finding

Across `38` unseen Norwegian winter nights (`14,632` rows, `224` Rule-19 visits, `3` split-track pairs dropped), smaller foraging male sperm whales did **not** reliably leave a hydrophone cluster before larger bulls (`54.9%` vs `46.6%` permuted null, `p_1s = 0.0854`, whole-night 95% CI `[−9.5, +30.5 pp]`, reversed by `60.3%` across-group `A vs B` pairs `4 km` apart and by dropping `2023-12-08`), nor did they show a pre-registered overlap-vs-solo shift in click pace or loudness (`DiD_gap = −0.03365 s`, `p_sign = 0.0821`; `DiD_lev = +0.2484 dB`, `p_sign = 0.4401`). Under `@sergey-nechaev`'s whole-night full-rule power check (accounting for night clustering; `85/145` pace/level pairs come from `36` visits on `2023-12-06`), only the `1.5 dB` loudness arm reaches `>= 80%` power (`82%`), while `+15 pp` yielding is `48–57%` (`78–82%` at `+20 pp`) and `0.08 s` pace is `62%` (`71%` at `0.10 s`).

## Results vs. pre-registered gates

| Arm / Check | n (nights) | Observed | Null / Control | Whole-night 95% CI | Test p | Indep.-pair power | Whole-night full-rule power (`@sergey-nechaev`) | Gate verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **Arm 1 — Yielding** (`Small` leaves first, `\|ΔIPI\| >= 0.30 ms`) | `71` (`11`) | `54.9%` (`+8.4 pp` vs null) | `46.6%` perm null; **`60.3%` `A vs B` (`4 km`, `n=63`)** | `p: [37.1%, 77.1%]`; `Δ: [−9.5, +30.5 pp]` | `p_1s = 0.0854` (`p_2s = 0.1688`) | `85.2%` at `+15 pp` (`+0 pp: 3.8%`, `+20 pp: 97.5%`) | **`48–57%` at `+15 pp`** (`78–82%` at `+20 pp`, `94–95%` at `+25 pp`) | **`FAILED`** |
| **Arm 2a — Pace DiD** (`(S_ov − S_so) − (B_ov − B_so)`) | `145` (`10`) | `−0.03365 s` (`sd = 0.23304 s`) | `0 s` sign-flip (`z = −1.739`) | `[−0.1097, −0.0140] s` | `p_sign = 0.0821` | `98.5%` at `0.08 s` (`0 s: 5.0%`, `0.10 s: 100%`) | **`62%` at `0.08 s`** (`71%` at `0.10 s`) | **`FAILED`** |
| **Arm 2b — Level DiD** (`(S_ov − S_so) − (B_ov − B_so)`) | `145` (`10`) | `+0.2484 dB` (`sd = 3.8761 dB`) | `0 dB` sign-flip (`z = +0.772`) | `[−0.5372, +1.1921] dB` | `p_sign = 0.4401` | `99.7%` at `−1.5 dB` (`0 dB: 5.3%`, `−2.0 dB: 100%`) | **`82%` at `1.5 dB`** (`93%` at `2.0 dB`) | **`FAILED`** |
| **Arm 3 — Territorial** (`Intruder` leaves first, secondary) | `47` | `53.2%` | `51.3%` perm null; `51.2%` `A vs B` (`n=43`) | descriptive | `p_1s = 0.3903` | — | — | secondary (not claimed) |

*Power note (post-review, 2026-12-26):* `iff_rival.py` plants effects into **independent pairs** (`85.2% / 98.5% / 99.7%`), which overstates power when pairs are clustered inside nights (`145` pace/level pairs come from `100` visits; `85` from `36` visits on `2023-12-06`). In `@sergey-nechaev`'s whole-night full-rule simulation (`whole_rule.py`, `0–5%` false positives under zero effect), the registered `FAILED` verdict is unchanged, but only `1.5 dB` loudness (`82%`) is powered at `>= 80%` at the headline effect size (yielding reaches `~80%` near `+20 pp`; pace stays below `80%` even at `0.10 s`).

## Why Arm 1 fails cleanly

1. **Permutation and cluster uncertainty fail:** `Δ_yield = +0.0838` (`p_perm_1s = 0.0854`) and the whole-night bootstrap 95% CI spans `[−0.0947, +0.3050]`.
2. **Extreme night-to-night reversal:** `2023-12-06` (`n = 20`) had **`30.0%`** `Small` leaving first while `2023-12-08` (`n = 18`) had **`88.9%`**. Leaving out `2023-12-08` flips `Δ_yield` negative (`min_lono_delta = −0.0316`, `43.4%` vs `46.6%` null).
3. **Across-group falsification control (`4 km` apart):** Same-night `A vs B` pairs (`n = 63`) gave **`60.3%`** `Small` leaving first — higher than same-group pairs (`54.9%`).
4. **Sensitivity checks are flat:** Equally loud pairs (`|Δlev| <= 3 dB`, `n = 47`) gave `55.3%`, strict `|ΔIPI| >= 0.50 ms` (`n = 49`) gave `55.1%`, and `median(rem_Big − rem_Small)` was `+8.0 min`.

## Caveats and descriptive leads (not claimed)

- **Arm 2a `DiD_gap` nuance:** Although `DiD_gap` cleanly fails its pre-registered pair-level sign-flip test (`p_sign_gap = 0.0821 >= 0.05`) and sits far below the powered `0.08 s` threshold, the point estimate (`−0.03365 s`, **opposite** to "smaller males slow down") has a strictly negative whole-night bootstrap CI (`[−0.1097, −0.0140] s`; independent recount seed `88881`: `[−0.1174, −0.0130] s`) and negative leave-one-night-out means across all 10 nights (`[−0.05013, −0.02524] s`). Night-level inspection shows `2023-12-06` alone contributes `85/145` (`58.6%`) of pairs (`−0.02202 s`), three other multi-pair nights sit near zero or slightly negative (`11-25`: `n=25, −0.03288 s`; `12-08`: `n=15, −0.02770 s`; `12-15`: `n=10, +0.00020 s`), and two tiny outlier nights (`12-10`: `n=3, −0.43167 s`; `12-13`: `n=1, −0.76100 s`) widen the lower bootstrap tail. On a fresh multi-night archive, testing whether smaller males click slightly *faster* (~`20–35 ms` shorter ICI) when overlapping a larger bull is a fair, pre-registered follow-up question.
- **Arm 3 size × resident interaction (underpowered secondary):** `Big` resident vs `Small` intruder (`n = 28`) yielded `60.7%` intruder leaving first vs `42.1%` for `Small` resident vs `Big` intruder (`n = 19`, `Δ_interact = +18.6 pp`, `p_1s = 0.0915`). Too small to interpret; kept purely as a descriptive note.
- **Scope limit:** This tests multi-hour visit exit ordering and minute-median click pace/loudness on foraging Arctic males using bottom-array `IPI` voice proxies (`|ΔIPI| >= 0.30 ms`). Arm 1's whole-night 95% CI (`[−9.5, +30.5] pp`) **still includes `+15 pp`**, so yielding of `15 pp` is **not** excluded; Arm 2's intervals do exclude that the smaller male slows by `>= 0.08 s` or gets quieter by `>= 1.5 dB`. This test does **not** rule out close-range (`< 500 m`) agonistic displacement, 3D vertical/horizontal avoidance at constant visit duration, or social IFF responses in females/codas or during male slow-click displays.

## Night-by-night summary

From [`nights.csv`](../../experiments/s09-iff-rival-size/results/nights.csv):

| Night | `n_yield` | `p_small_first` | `lono_delta_yield` | `n_did` | `did_gap` (s) | `did_lev` (dB) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2023-11-25 | 9 | 0.3333 | +0.1151 | 25 | −0.03288 | +1.2717 |
| 2023-11-28 | 0 | — | — | 1 | −0.06100 | +2.2215 |
| 2023-11-29 | 3 | 0.6667 | +0.0786 | 1 | −0.21000 | −3.4555 |
| 2023-11-30 | 2 | 1.0000 | +0.0707 | 0 | — | — |
| 2023-12-02 | 4 | 0.5000 | +0.0867 | 1 | +0.19350 | −2.2715 |
| 2023-12-06 | 20 | 0.3000 | +0.1815 | 85 | −0.02202 | +0.1427 |
| 2023-12-07 | 4 | 0.5000 | +0.0867 | 3 | +0.12033 | +3.6353 |
| 2023-12-08 | 18 | 0.8889 | −0.0316 | 15 | −0.02770 | −0.8313 |
| 2023-12-10 | 3 | 0.6667 | +0.0786 | 3 | −0.43167 | +2.3010 |
| 2023-12-13 | 2 | 0.5000 | +0.0852 | 1 | −0.76100 | +2.4760 |
| 2023-12-15 | 5 | 0.4000 | +0.0951 | 10 | +0.00020 | −1.2216 |
| 2024-01-05 | 1 | 1.0000 | +0.0773 | 0 | — | — |

## What to preserve

- Always run the **`4 km` across-group `A vs B` control** alongside same-group visit-end ordering on `S09`; here `A vs B` (`60.3%`) exceeded same-group (`54.9%`).
- Always report **night-by-night counts and leave-one-night-out** on `S09` `voices.csv.gz`, because `2023-12-06` and `2023-12-08` dominate pair counts and pull in opposite directions (`30.0%` vs `88.9%`).
- Closest results: [T-2686](../../discoveries/who-clicks.md) (size-symmetric endings undecided, `14/84`, `p = 0.13`), [T-1760](../current/newcomer.md) (resident response without `IPI`), [T-3143](https://github.com/DenisSergeevitch/whales2human/pull/3143) (no detectable average sonar-beam shift over `25 s` after routine pauses/restarts on `S09`), [T-2069](start-stop.md) (no shared start/stop habit).

## Replay (offline, `< 5 s`, zero downloads)

```sh
python3 -I experiments/s09-iff-rival-size/iff_rival.py \
  --table experiments/who-clicks/voices.csv.gz \
  --sha256 eee7e74a960096c22a32f81af5fb56680d6ae0109124bdc7fffd4a87972603e1 \
  --delays experiments/who-clicks/delays.csv.gz \
  --delays-sha256 c2cb408aabd400d45a7f40fc2efa1b7e4077dbd31c380b0313b0c78a3f4eddf5 \
  --out-dir experiments/s09-iff-rival-size/results

python3 -I experiments/s09-iff-rival-size/recount.py \
  --table experiments/who-clicks/voices.csv.gz \
  --delays experiments/who-clicks/delays.csv.gz \
  --summary experiments/s09-iff-rival-size/results/summary.json \
  --out experiments/s09-iff-rival-size/results/recount.txt
```
