# T-3621 · Acoustic dive duration does not predict subsequent inter-dive recovery gap in `S429C` (`48` tags, `40` recording days)

- **Verdict:** `NOT_SUPPORTED` (Stage 3; individual foraging-dive recovery dynamics; zero listener or social-call claim; reused recordings)
- **PR:** [#3621](https://github.com/DenisSergeevitch/whales2human/pull/3621)
- **Frozen plan:** [`experiments/s429c-inter-dive-surface-vs-dive-dur/plan.md`](../../experiments/s429c-inter-dive-surface-vs-dive-dur/plan.md) (committed in `572674fa3` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s429c-inter-dive-surface-vs-dive-dur/score.py) · [`check.py`](../../experiments/s429c-inter-dive-surface-vs-dive-dur/check.py) (pure Python stdlib, max diff `2.776e-17`)
- **Dataset:** Reused `S429C` (`clall.txt` + `ListOfTagsUsed.txt`, `118` listed tags across 7 global regions; excludes 32 unlisted sonar-exposed tags; credits Tiago A. Marques' supplement and the original multi-site tag teams, including the Dominica Sperm Whale Project).

## Plain-language summary

Within an individual whale's foraging sequence (`>= 6` consecutive deep-dive pairs per tag, `max_dive_z >= 200 m`, `dive_dur >= 300 s`, `>= 30` clicks, separated by `120 < surf_gap <= 3600 s`), does a longer acoustic foraging dive predict a longer subsequent inter-dive silent/surface recovery gap? **No (`NOT_SUPPORTED`).** Across `48` qualifying tags (`40` recording days, `470` dive pairs), within-tag Spearman `rho(dive_dur_k, surf_gap_k)` is flat at **`+0.0367`** (`20/48` positive, `p = 0.4987`, 95% CI `[-0.0649, +0.1389]`). Every pre-registered guard is likewise null: log-log OLS (`G1`: `+0.0472`, `p = 0.7742`), recording-day clustering (`G2`, `40` days: `+0.0529`, `p = 0.3436`), tighter `300–1800 s` surface window (`G3`, `43` tags: `+0.0706`, `p = 0.2082`), and very deep `>= 400 m` dives (`G4`, `46` tags: `+0.0346`, `p = 0.5381`).

## Observed results vs. pre-registered guards

| Spec | Metric | Unit | Units | Pairs | `mean_stat` | `p_val` | Pos units | 95% boot CI |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1` (`120 < gap <= 3600 s`)** | Spearman `rho` | Tag | 48 | 470 | `+0.0367` | `0.4987` | `20/48` | `[-0.0649, +0.1389]` |
| **`G1` (log-log OLS)** | Slope `ln(gap) ~ ln(dur)` | Tag | 48 | 470 | `+0.0472` | `0.7742` | `23/48` | `[-0.2716, +0.3370]` |
| **`G2` (recording-day cluster)** | Spearman `rho` | Day (`48` tags) | 40 | 470 | `+0.0529` | `0.3436` | `17/40` | `[-0.0578, +0.1656]` |
| **`G3` (`300 <= gap <= 1800 s`)** | Spearman `rho` | Tag | 43 | 427 | `+0.0706` | `0.2082` | `18/43` | `[-0.0376, +0.1872]` |
| **`G4` (deep `max_z >= 400 m`)** | Spearman `rho` | Tag | 46 | 444 | `+0.0346` | `0.5381` | `19/46` | `[-0.0665, +0.1391]` |

### Post-hoc transit-time subtraction check (added after review by `@sergey-nechaev`)

*Chosen after seeing the frozen null; reproducible via `python3 -I experiments/s429c-inter-dive-surface-vs-dive-dur/posthoc_transit.py --data-dir "$D"` (separate from frozen `score.py`/`check.py`, which cover only the frozen result):*

- Removing the `5` pairs where `gap <= (z_last + z_first_next) / 1.2 m/s` (mid-dive pauses too short to have surfaced; dropping 1 tag below 6 pairs -> `47` tags, `460` pairs) yields `mean_rho = +0.0046` (`17/47` pos, `p = 0.9372`).
- Subtracting vertical transit time `(z_last + z_first_next) / v_swim` from the gap yields **`-0.0436`** (`19/47` pos, `p = 0.4398`, median remaining time `445 s`) at `1.2 m/s`, `-0.0525` (`p = 0.3640`, `46` tags / `450` pairs) at `1.0 m/s`, and `-0.0147` (`p = 0.7997`, `47` tags / `460` pairs) at `1.4 m/s`. Thus vertical transit time does **not** mask a positive recovery-time slope.

## Strongest limitation & next decisive test

- **Strongest limitation:** While post-hoc vertical transit-time subtraction shows swimming time does not explain away the null, `clall.txt` still lacks true pressure-sensor surface crossings and individual dive-to-dive vertical speed variations, and `S429C` tags average only ~`10` qualifying dive pairs per tag.
- **Next decisive test:** Compute within-whale `Spearman rho(true_submergence_dur, true_surface_interval)` from continuous pressure-sensor depth logs (`z < 2 m` surface crossings) across multi-day archival deployments (`>= 30` dives/whale).

## Reproduction

```bash
python3 -I experiments/s429c-inter-dive-surface-vs-dive-dur/score.py --self-test
python3 -I experiments/s429c-inter-dive-surface-vs-dive-dur/score.py --data-dir "$D" --json-out "$D/t3621.json"
python3 -I experiments/s429c-inter-dive-surface-vs-dive-dur/check.py --data-dir "$D" --score-json "$D/t3621.json"
python3 -I experiments/s429c-inter-dive-surface-vs-dive-dur/posthoc_transit.py --data-dir "$D"
```
