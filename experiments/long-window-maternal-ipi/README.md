# `long-window-maternal-ipi` — T261227-b201: Long-Window (`<= 300 s`) `< 3.74 ms` Dual-Path IPI on Deep Pacific HARPs

Pre-registered follow-up to `T04` (PR `#4172`, `experiments/social-coda-dual-ipi/`) testing untruncated `<= 300 s` isolated foraging/mixed tracks (`n_pairs >= 40`) on unused blind dates of 19 deep Pacific HARP deployments (`SPIPAN200`) with the `6 files/deployment` Stage-B cap lifted (`30 files/deployment`, `90/stratum`).

## Contents

- [plan.md](plan.md) — Pre-registered protocol, exact constants, overlap exclusions (`±1 day` on all 24 upstream ledgers + pinned `T04` PR `#4172` manifest), dual `h_bot` rules, per-half PR `#3794` bounds, equal-encounter gates, and verdict thresholds (frozen before accessing any blind audio).
- [t04_exclusions.tsv](t04_exclusions.tsv) — Pinned `121`-row exclusion manifest (`120` Stage-B/C files from `T04` PR `#4172` `results/processed.tsv` + `1` extra duty-cycled `block_utc` date from `results/tracks.tsv`, commit `d976ad150d`).
- [blocked_dates.tsv](blocked_dates.tsv) — Frozen `1,965`-row `(deployment, date_utc)` exclusion table compiled from all 24 upstream ledgers + `t04_exclusions.tsv` (`±1 day`) and read fail-closed by `pipeline.py`, `score.py`, and `check.py`.
- [build_schedule.py](build_schedule.py) — Deterministic NOAA GCS metadata-only schedule & `blocked_dates.tsv` builder (zero audio downloaded; deterministic `mtime=0` gzip).
- [schedule.tsv.gz](schedule.tsv.gz) — Frozen blind schedule (`4,471` rows: `A = 2,440` across 10 deployments, `B = 2,031` across 9 deployments; `phr_a_05` and `kauai_a_01` excluded per `SOURCES.md` `< 4 kHz` dropout fault; `0` overlaps with `blocked_dates.tsv`).
- [pipeline.py](pipeline.py) — Stage-A 30 s foraging/mixed Range screener (`200 ms` refractory), Stage-B HARP rest-aware & `block_utc`-guarded untruncated (`<= 300 s`) echo tracker with global cross-`10 s`-seam `28 ms` refractory, 4-disjoint-half coherent cepstrum, exact-geometry seabed shift probe, and quiet-window noise control.
- [score.py](score.py) — Pure-stdlib scorer (direct-path-only cohort, 5 mutually exclusive echo outcomes under exact stationary seabed geometry, full-track + per-half PR `#3794` dual-`h_bot` moving-bottom exclusion + `{10, 20} m` sensitivity, equal-encounter rate, inclusive permutation test (`>= 2` weeks, `n >= 4`), long-window/no-ladd/signflip subgroups, fail-closed `FAILED_CLOSED` gating).
- [check.py](check.py) — Independent Python 3 stdlib verifier (zero imports from `pipeline.py`, `score.py`, or `build_schedule.py`; 42-digit `Decimal` half-plane PR `#3794` & exact-geometry seabed checks; fail-closed on missing `blocked_dates.tsv` / `processed.tsv`).
- [test_offline.py](test_offline.py) — 10 offline synthetic unit tests (zero network access).
- [results/screen.tsv](results/screen.tsv) — Stage-A blind screen (`4,471` files, `375` hits, `0` errors; SHA-256 `dba9ef53a93c2a78c2aeb09df0a11885bd07cdfe0e80f5fd6a14b53a3d0d1a34`).
- [results/processed.tsv](results/processed.tsv) — Stage-B file manifest (`127` files: `90` A, `37` B; `981` blocks, `22` duty-cycled overlap blocks skipped, `0` errors; SHA-256 `59a9a2d4cf6239e27690919c156d4c375e9c96281ec0488951164f32993dfbb9`).
- [results/tracks.tsv](results/tracks.tsv) — `66` extracted echo-paired tracks (`60` foraging/mixed, `6` social; `0` overlap with `blocked_dates.tsv`; SHA-256 `c75559a10b7221766b010b8e302309780b091a32273f891af541a3b8cc46df3b`).
- [results/results.json](results/results.json) — Committed scorer output (post-hoc inclusive `perm_p` fix applied with zero `< 3.74 ms` count or verdict change; `UNDERPOWERED` on Stratum A and A+B; SHA-256 `be0c2a3bc59ccdf54638ffb71886e57ff1da512c62ba039531d2fcd5b8cd7448`).
- Report: [theories/current/long-window-maternal-ipi.md](../../theories/current/long-window-maternal-ipi.md).

## Instant Offline Replay (Pure Python 3 Stdlib, Zero Downloads)

```sh
python3 -I experiments/long-window-maternal-ipi/score.py \
  experiments/long-window-maternal-ipi/results/tracks.tsv \
  experiments/long-window-maternal-ipi/results/processed.tsv \
  > results.replay.json && \
diff -u experiments/long-window-maternal-ipi/results/results.json results.replay.json && \
python3 -I experiments/long-window-maternal-ipi/check.py \
  experiments/long-window-maternal-ipi/results/tracks.tsv \
  results.replay.json \
  experiments/long-window-maternal-ipi/results/processed.tsv && \
rm results.replay.json
```

Expected output: empty `diff` and `CHECK PASS (0 mismatches)` (`stratum_a_verdict = "UNDERPOWERED"`, `stratum_ab_verdict = "UNDERPOWERED"`, `n_direct_cohort = 3`, `n_e_clear = 2`, `matched_4h = 1`, `disagreed_other = 1`, `shifted_seabed = 0`, `t3794_nom_union_excl = 0`, `noise_ab_fm.match_4h = 0/60`, positive control `>= 3.74 ms`: `2/2` matched, `decoy = 0/2`, `perm_p = null`).

## Offline Synthetic Unit Tests (Requires `numpy`, `scipy`, `soundfile`)

```sh
python3 experiments/long-window-maternal-ipi/test_offline.py
```

Expected output: `ALL 10 OFFLINE TESTS PASSED`.

## Full Blind Execution from NOAA GCS (Requires `numpy`, `scipy`, `soundfile`, `flac` CLI)

```sh
python3 experiments/long-window-maternal-ipi/pipeline.py \
  --schedule experiments/long-window-maternal-ipi/schedule.tsv.gz \
  --out-dir experiments/long-window-maternal-ipi/results && \
python3 -I experiments/long-window-maternal-ipi/score.py \
  experiments/long-window-maternal-ipi/results/tracks.tsv \
  experiments/long-window-maternal-ipi/results/processed.tsv \
  > experiments/long-window-maternal-ipi/results/results.json && \
python3 -I experiments/long-window-maternal-ipi/check.py \
  experiments/long-window-maternal-ipi/results/tracks.tsv \
  experiments/long-window-maternal-ipi/results/results.json \
  experiments/long-window-maternal-ipi/results/processed.tsv
```
