# T-5029 · Two-ocean coda-to-hunt onset (`SRHGOM` + `SPIPAN200`)

Pre-registered replication of [T-4223](../../theories/failed/caller-hunts.md) (`3–30 s` coda-to-hunt onset) across `181` Gulf of Mexico (`SRHGOM`) and `51` Pacific Islands (`SPIPAN200`) 6-hour encounter windows (`123` `<= 2`-day UTC encounters), with zero raw audio saved or committed.

- **Full report:** [theories/failed/caller-hunts-two-oceans.md](../../theories/failed/caller-hunts-two-oceans.md)
- **PR:** [#5029](https://github.com/DenisSergeevitch/whales2human/pull/5029) · **Owner:** `@kirill-developer` with Antigravity
- **Frozen Commit 1:** `d8f76414af` (`plan.md`, `score.py`, `test_known.py`, `manifest.csv` — unchanged in Commit 2)
- **Verdict:** **`NOT_HELD`** in both oceans (`Gulf`: `3/92` vs `7.39`, `-4.8 pp`, 95% CI `[-9.6, -0.4] pp`, `p_shift = 0.9987`; `Pacific`: `3/21` vs `2.26`, `+3.5 pp`, CI `[-2.7, +12.8] pp`, underpowered). `assets/progress.json` unchanged (`7/28`).

## Files

| File | Purpose |
| --- | --- |
| `plan.md` | Frozen pre-registration plan (Commit 1 `d8f76414af`) |
| `manifest.csv` | Zero-bias chronological first-bout `360 s` encounter windows (`232` rows, SHA-256 `ebc9611a...`) |
| `score.py` | Frozen HTTP Range + FLAC + `ffmpeg` streamer, 64-bit detector, `Q1`–`Q4` scorer |
| `test_known.py` | Synthetic 5-test verification suite (causality, null FP, planted recovery, IPI, fast-coda/echo collapse) |
| `recount.py` | Independent zero-shared-code plain-loop verifier (`--offline` and `--clicks-jsonl`) |
| `results.csv` | Per-window derived aggregate counts (`232` rows, zero raw audio or click timestamps) |
| `shift_profiles.json.gz` | Compact integer per-shift hit counts + `ipi_pairs` + `q4` counts for offline replay |
| `summary.json` | Exact frozen output from `score.py` |
| `recount.txt` | Verified output from `recount.py` |
| `posthoc.txt` | Post-hoc diagnostics only (two-sided `p`, `FWD`/`REV`, crowding audit, LODO, quartiles, `G6_187` dual-IPI) |

## Replay

```bash
# 1. Synthetic unit tests (offline, ~20 s)
python3 -I experiments/caller-hunts-two-oceans/test_known.py

# 2. Offline exact verification of summary.json from derived artifacts (<1 s)
python3 -I experiments/caller-hunts-two-oceans/recount.py --offline

# 3. Full two-ocean NOAA stream (~25 GB streamed in RAM, ~21 min at 4 workers; requires ffmpeg)
python3 -I experiments/caller-hunts-two-oceans/score.py --ocean both --workers 4 --out-dir /tmp/caller_hunts_run
```
