# T-5029 · Two-ocean pooled coda-to-hunt onset (`SRHGOM` + `SPIPAN200`)

Pre-registered replication of [T-4223](../../theories/failed/caller-hunts.md) on two single-hydrophone archives (`181` `SRHGOM` Gulf + `51` `SPIPAN200` Pacific `360 s` windows, `0` raw audio saved).

- **Verdict:** **`NOT_HELD`** in both oceans (frozen and corrected). Conclusions apply strictly to **pooled single-hydrophone regular-click detections**; forward/reverse symmetry and individual caller behavior remain **unresolved**.
- **PR:** [#5029](https://github.com/DenisSergeevitch/whales2human/pull/5029) · **Owner:** `@kirill-developer` with Antigravity
- **Frozen Commit 1 (`T-5020` working ID in `plan.md`):** `d8f76414af` — [plan.md](plan.md), [manifest.csv](manifest.csv), [score.py](score.py), [test_known.py](test_known.py) (preserved unchanged).
- **Frozen Commit 2 outputs:** `ef2af08e71` — [results.csv](results.csv), `shift_profiles.json.gz`, [summary.json](summary.json), [recount.py](recount.py), [recount.txt](recount.txt) (preserved unchanged).
- **Review corrections & addendum:** [plan_addendum.md](plan_addendum.md) · [corrected_report.txt](corrected_report.txt) · [corrected_summary.json](corrected_summary.json) · [corrected_results.csv](corrected_results.csv) · `corrected_shift_profiles.json.gz` · [harp_coverage.csv](harp_coverage.csv) · [corrected_recount.txt](corrected_recount.txt).
- **Full report:** [theories/failed/caller-hunts-two-oceans.md](../../theories/failed/caller-hunts-two-oceans.md).

## Headline corrected results

| Subset | `n_win` | `Q1` fwd (`hits/sil` vs usual) | Excess (95% CI) | `p_shift` / `p_turn` | `Q1` rev (`p_shift` / `p_turn`) | Eye gate | Verdict |
| --- | ---: | ---: | --- | --- | --- | --- | --- |
| Gulf continuous | `181` | `3/92` vs `5.90` | `-3.16 pp` (`[-6.59, +0.15]`) | `0.9790` / `0.9246` | `8/103` vs `7.48` (`0.4730` / `0.0771`) | `FAIL` (`1/30`) | **`NOT_HELD`** |
| Pacific HARP-clean | `39` | `2/19` vs `1.69` | `+1.64 pp` (`[-3.24, +7.83]`) | `0.5861` / `0.1809` | `2/15` vs `2.33` (`0.9002` / `0.8095`) | `NOT_POWERED` (`0/2`) | **`NOT_HELD`** |
| Pacific unexcluded | `51` | `3/21` vs `1.89` | `+5.30 pp` (`[-2.18, +15.25]`) | `0.2391` / `0.0726` | `2/18` vs `2.68` (`0.9303` / `0.9286`) | `NOT_POWERED` (`0/2`) | **`NOT_HELD`** |

`Q3` IPI yielded `0` paired bouts in both oceans (frozen and uncollapsed-coda sensitivity).

## Replay

```sh
# Offline independent recounts (pure stdlib)
python3 -I experiments/caller-hunts-two-oceans/recount.py
python3 -I experiments/caller-hunts-two-oceans/corrected_recount.py

# HARP 8-kB header audit (51 Pacific + 3 Gulf spot-checks)
python3 experiments/caller-hunts-two-oceans/fetch_harp_bounds.py

# Waveform spec-vs-code sensitivities (defaults to fresh mkdtemp output dir)
python3 experiments/caller-hunts-two-oceans/spec_sensitivity.py --check-p6025
python3 experiments/caller-hunts-two-oceans/spec_sensitivity.py --run --workers 8
```
