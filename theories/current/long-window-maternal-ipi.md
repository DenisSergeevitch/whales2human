# T-4252 · Long-window (`<= 300 s`) `< 3.74 ms` dual-path IPI on deep Pacific HARPs (`UNDERPOWERED`)

**Question.** Does lifting the `90 s` window truncation and the `6 files/deployment` Stage-B cap of `T04` ([#4172](https://github.com/DenisSergeevitch/whales2human/pull/4172)) recover a powered (`n_e_clear >= 10`, `n_encounters >= 4`, `n_dates >= 4`, `n_deployments >= 2`), PR [#3794](https://github.com/DenisSergeevitch/whales2human/pull/3794)-cleared blind replication of `< 3.74 ms` direct-vs-surface-echo IPI agreement ([T-3412](https://github.com/DenisSergeevitch/whales2human/pull/3412)) on isolated foraging/mixed tracks from unused dates of deep Pacific HARP deployments (`SPIPAN200`)?

**Pre-registered verdict:** **`UNDERPOWERED`** on both Stratum A (`n_e_clear = 2`, `1/2 = 50.0%` matched, `1` deployment `ladd_d_03`) and combined Stratum A+B (`n_e_clear = 2`, `1/2 = 50.0%` matched, `n_direct_cohort = 3`, `1` deployment `ladd_d_03`). Quiet-window noise control: `0/60` (`0` false 4-half matches). Independent pure-stdlib verification ([`check.py`](../../experiments/long-window-maternal-ipi/check.py)): **`CHECK PASS (0 mismatches)`**.

**Main empirical finding.** The untruncated `<= 300 s` tracker worked as designed (`50/66 = 75.8%` of tracks exceeded `90 s`, median `122.8 s`, max `298.3 s`), yet blind `< 3.74 ms` 4-half power stayed far below threshold (`2` vs `10`) and **`0/3` 4-half matches (low or high IPI) excluded PR `#3794` moving single-pulse seabed bounce at nominal `h_bot = 10.0 m`**. Lengthening single-hydrophone deep-HARP windows alone did not resolve the `T-3412` / `T-3794` gap: (1) `51/60` (`85%`) of foraging/mixed tracks still failed direct 2-half clarity, and `150–300 s` tracks yielded `5/20` direct-cohort tracks and `1/20` (`5.0%`) 4-half echo-clear vs `4/40` direct-cohort and `3/40` (`7.5%`) echo-clear in `< 150 s` tracks (statistically indistinguishable at `n = 60`), (2) broadband `2–14 kHz` Stage-A screening spent `71/90` (`79%`) of Stratum A's file budget on four high-hit deployments (`palmyra_ns_10`, `tinian_a_07`, `wake_s_03`, `palmyra_ns_09`) that produced `0` `< 3.74 ms` direct-cohort tracks, and (3) shallow-`dt` foraging/mixed tracks (`dt = 36–75 ms`) on `10 m`-off-bottom HARPs cannot exclude a moving single-pulse seabed bounce under PR `#3794` geometry.

## Frozen protocol and zero-overlap audit

- **Frozen plan:** [`experiments/long-window-maternal-ipi/plan.md`](../../experiments/long-window-maternal-ipi/plan.md) (frozen before streaming any blind audio; zero verdict thresholds changed post-hoc; see post-hoc audit notes below for scorer/method disclosures).
- **Data source:** [`SPIPAN200`](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality) (NOAA Fisheries PIFSC `noaa-passive-bioacoustic/pifsc/audio/`, `200 kHz`, 16-bit HARP `.x.flac`, `300 s` continuous bursts). Only derived TSV/JSON summaries are committed; zero raw audio is redistributed.
- **Exclusion discipline:** `1,965` frozen `(deployment, date_utc)` pairs in [`blocked_dates.tsv`](../../experiments/long-window-maternal-ipi/blocked_dates.tsv) (`±1 day` around all 24 upstream repository ledgers plus all `121` rows of [`t04_exclusions.tsv`](../../experiments/long-window-maternal-ipi/t04_exclusions.tsv) from `T04` / `#4172`, covering `120` Stage-B/C files and `1` extra duty-cycled `block_utc` date). `phr_a_05` and `kauai_a_01` were excluded pre-scoring for the `< 4 kHz` dropout-click fault documented in `SOURCES.md`.
- **Zero-overlap verification:** `0` exact `T04` file overlaps in `processed.tsv`, `0` filename `date_utc` overlaps, `0` decoded `block_utc` overlaps in `tracks.tsv`. Across `981` decoded HARP blocks in `127` Stage-B files, the runtime `block_utc` guard caught and skipped `22` duty-cycled blocks that rolled into blocked calendar dates (`6` in `palmyra_ns_10`, `6` in `wake_s_03`, `7` in `phr_b_09`, `3` in `phr_b_11`).

## Blind funnel and Stage-A / Stage-B attrition

| Stage | Stratum A (10 deployments) | Stratum B (9 deployments) | Total (19 deployments) | Errors |
| --- | ---: | ---: | ---: | ---: |
| Frozen schedule ([`schedule.tsv.gz`](../../experiments/long-window-maternal-ipi/schedule.tsv.gz)) | 2,440 files | 2,031 files | 4,471 files | — |
| Stage-A 30 s Range screen ([`screen.tsv`](../../experiments/long-window-maternal-ipi/results/screen.tsv)) | 2,440 screened, 338 hits | 2,031 screened, 37 hits | 4,471 screened, 375 hits | 0 (0.0%) |
| Stage-B full-file extraction ([`processed.tsv`](../../experiments/long-window-maternal-ipi/results/processed.tsv)) | 90 files (cap 30/dep) | 37 files (all hits) | 127 files (981 blocks, 22 skipped) | 0 (0.0%) |
| Echo-paired tracks ([`tracks.tsv`](../../experiments/long-window-maternal-ipi/results/tracks.tsv)) | 49 (24 for., 19 mix., 6 soc.) | 17 (10 for., 7 mix., 0 soc.) | 66 (60 for./mix., 6 soc.) | — |
| Direct-path cohort (`d1_q, d2_q >= 2`, `\|d1-d2\| <= 0.15`, edge-safe) | 7 (2 `<3.74`, 5 `>=3.74`) | 2 (1 `<3.74`, 1 `>=3.74`) | 9 (3 `<3.74`, 6 `>=3.74`) | — |
| 4-half echo-clear (`e1_q, e2_q >= 2` or shifted/disagreed) | 3 (2 `<3.74`, 1 `>=3.74`) | 1 (0 `<3.74`, 1 `>=3.74`) | 4 (2 `<3.74`, 2 `>=3.74`) | — |

**Stage-A deployment saturation.** In Stratum A, `palmyra_ns_10` (`111/240` hits -> `30` Stage-B files -> `6/30` files with tracks, `8` tracks, `0` direct cohort), `tinian_a_07` (`32/240` -> `20` files -> `5/20` with tracks, `5` tracks, `0` direct cohort), `wake_s_03` (`149/200` -> `12` files -> `3/12` with tracks, `5` tracks, `1` `>= 3.74 ms` direct cohort), and `palmyra_ns_09` (`18/240` -> `9` files -> `0/9` with tracks) absorbed `71/90` (`79%`) of Stratum A's file budget while yielding `0` `< 3.74 ms` direct-cohort tracks. Across all `127` Stage-B files, only `28/127` (`22%`) yielded `>= 1` echo-paired track; `ladd_d_03` (`5/7` files -> `20` tracks), `saipan_a_03` (`4/10` -> `13` tracks), and `kingman_a_01` (`1/4` -> `7` tracks) produced `40/66` (`61%`) of all tracks.

**Duration vs. 4-half clarity.** Lifting the `90 s` ceiling produced long tracks (`min 57.9 s`, `median 122.8 s`, `max 298.3 s`; `50/66 >= 90 s`, `35/66 >= 120 s`, `14/66 >= 180 s`; `n_pairs` median `63`, max `391`, `25/66 >= 80`), yet `51/60` (`85%`) of foraging/mixed tracks still failed direct 2-half clarity (`35` both halves `< 2.0`, `16` one half `< 2.0`):

| Track duration bin (foraging + mixed) | Tracks (`n`) | Direct cohort (`n`) | 4-half echo-clear (`n`) | 4-half echo-clear yield |
| --- | ---: | ---: | ---: | ---: |
| `[30, 90) s` | 13 | 2 | 1 (`#03`, `>=3.74`) | 7.7% |
| `[90, 150) s` | 27 | 2 | 2 (`#44` `<3.74`, `#63` `>=3.74`) | 7.4% |
| `[150, 305) s` | 20 | 5 | 1 (`#41`, `<3.74` disagreed) | 5.0% |

## Primary, subgroup, and control results

All counts match [`results.json`](../../experiments/long-window-maternal-ipi/results/results.json) and pass [`check.py`](../../experiments/long-window-maternal-ipi/check.py) with `0` mismatches.

| Cohort / sensitivity | `n_direct` | `n_e_clear` | `matched_4h` | `shifted_seabed` | `disagreed_other` | `partial_agree` | `echo_unclear` | `rate_e_clear` | `eq_enc_rate` | `enc / dates / dep` | `T-3794 nom` | `compat_2h`* | Verdict |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: | ---: | --- |
| **Stratum A `<3.74 ms` (for.+mix.)** | 2 | 2 | 1 | 0 | 1 | 0 | 0 | 50.0% | 0.500 | 2 / 2 / 1 | 0 / 1 | 2 / 2 | **UNDERPOWERED** |
| **Stratum A+B `<3.74 ms` (for.+mix.)** | 3 | 2 | 1 | 0 | 1 | 0 | 1 | 50.0% | 0.500 | 2 / 2 / 1 | 0 / 1 | 2 / 2 | **UNDERPOWERED** |
| A+B `<3.74` `long120` (`dur >= 120 s`) | 3 | 2 | 1 | 0 | 1 | 0 | 1 | 50.0% | 0.500 | 2 / 2 / 1 | 0 / 1 | 1 / 1 | — |
| A+B `<3.74` `long180` (`dur >= 180 s`) | 1 | 0 | 0 | 0 | 0 | 0 | 1 | 0.0% | 0.000 | 0 / 0 / 0 | 0 / 0 | 0 / 0 | — |
| A+B `<3.74` `npairs80` (`n >= 80`) | 3 | 2 | 1 | 0 | 1 | 0 | 1 | 50.0% | 0.500 | 2 / 2 / 1 | 0 / 1 | 1 / 1 | — |
| A+B `<3.74` `no_ladd` | 1 | 0 | 0 | 0 | 0 | 0 | 1 | 0.0% | 0.000 | 0 / 0 / 0 | 0 / 0 | 1 / 1 | — |
| A+B `<3.74` `signflip` (`sf = 1`) | 3 | 2 | 1 | 0 | 1 | 0 | 1 | 50.0% | 0.500 | 2 / 2 / 1 | 0 / 1 | 2 / 2 | — |
| A+B `<3.74` `foraging` only | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 100.0% | 1.000 | 1 / 1 / 1 | 0 / 1 | 1 / 1 | — |
| A+B `<3.74` `mixed` only | 2 | 1 | 0 | 0 | 1 | 0 | 1 | 0.0% | 0.000 | 1 / 1 / 1 | 0 / 0 | 1 / 1 | — |
| **Positive control A+B `>=3.74 ms`** | 6 | 2 | 2 | 0 | 0 | 1 | 3 | 100.0% | 1.000 | 2 / 2 / 2 | 0 / 2 | 6 / 7 | decoy `0/2`, `perm_p=null` |
| Direct-only audit `q >= 1.5` (`<3.74`) | 4 | 3 (`clear_e`) | 2 (`agree`) | 0 | 1 | — | 1 | 66.7% | — | — | — | — | diagnostic |
| Quiet-window noise control (A+B) | 60 tested | 0 | 0 (`0` low) | — | — | — | — | — | — | — | — | — | **PASS (0/60)** |

*\*`compat_2h` checks cross-halves (`D1–E2` and `D2–E1`) and partitions low vs. high by `max(dv, ev) < 3.74 ms`. Because that filter uses the echo lag `ev`, counterexample `#41` (`D1 = 3.700 ms` vs `E2 = 7.840 ms`) is routed into the `>= 3.74 ms` bin (`6/7`, its sole miss), leaving `< 3.74 ms` at `2/2` (`#44` and `#29`). Under direct-only stratification (`dv < 3.74 ms`), cross-half `compat_2h` is **`2/3` (`66.7%`)** (`#44` and `#29` match; `#41` misses).*

**Sensitivity to alternate band (`2–14 kHz`) and `9 ms` window (`s9`).** `alt_match_4h = 0` and `s9_match_4h = 0` in both `< 3.74 ms` and `>= 3.74 ms`. Critically, the single `< 3.74 ms` match `#44` is **not robust to the `2–14 kHz` alternate band**: its `alt` peaks split by `0.20 ms` (`D1/D2 = 3.62 / 3.42 ms`, `E1/E2 = 3.62 / 3.42 ms`), exceeding the `0.15 ms` spread limit regardless of `q` (in addition to `E2_alt q = 1.985 < 2.0`), while in `s9` `E2_s9 q = 1.699 < 2.0`. In `>= 3.74 ms`, `#03` failed `alt` on clarity (`D1_alt q = 1.591`, `E1_alt q = 1.434`) and `#63` hit the search edge in `alt` (`D1_alt = 9.98 ms`, `q = 1.000`).

## Track-level audit, counterexample, and PR `#3794` geometry ceiling

Every `< 3.74 ms` direct-cohort track (`#44`, `#41`, `#52`), the second `< 3.74 ms` `compat_2h` track (`#29`), key near-misses (`#10`, `#35`, `#12`), and both `>= 3.74 ms` 4-half matches (`#03`, `#63`):

| Row | Dep / UTC | Class | `n` / `dur` | `dt ± drift` (ms) | `D1 / D2` (ms `[q]`) | `E1 / E2` (ms `[q]`) | Outcome | `T-3794` (`nom` / `14.5` / `20 m`) |
| --- | --- | --- | ---: | ---: | --- | --- | --- | --- |
| `#44` | `ladd_d_03` `2009-07-28 07:10` | foraging | 181 / 136.4 s | `36.1 ± 2.0` | `3.56 [8.17] / 3.52 [5.58]` | `3.56 [4.88] / 3.54 [2.19]` | **`matched_4h`** (`p2=4.03/4.05`, `sf=1`, fails `alt`) | `F / F / T` (`h=10 m`) |
| `#41` | `ladd_d_03` `2009-05-23 00:10` | mixed | 122 / 159.4 s | `39.2 ± 5.0` | `3.70 [6.01] / 3.66 [4.20]` | `3.76 [1.46] / 7.84 [3.37]` | **`disagreed_other`** (counterexample; `compat_2h` high miss) | `F / F / F` |
| `#52` | `saipan_a_03` `2012-07-27 20:42` | mixed | 391 / 298.3 s | `71.4 ± 16.9` | `3.60 [2.25] / 3.70 [2.28]` | `3.62 [1.68] / 5.36 [0.65]` | `echo_unclear` (`alt E1=3.60 [4.00]`) | `F / F / T` |
| `#29` | `wake_s_03` `2011-05-01 11:40` | mixed | 42 / 113.2 s | `38.7 ± 3.3` | `2.88 [4.44] / 3.88 [1.33]` | `7.74 [1.31] / 2.92 [2.31]` | non-cohort (`D2 q<2`; `compat_2h` `D1–E2` match) | — |
| `#10` | `kingman_a_01` `2012-01-17 12:17` | mixed | 341 / 297.2 s | `39.5 ± 21.9` | `3.74 [1.50] / 3.70 [3.01]` | `4.04 [1.29] / 3.76 [3.30]` | non-cohort (`D1, E1 q<2`; same-half `D2–E2` only) | — |
| `#35` | `palmyra_ns_08` `2009-10-28 07:40` | foraging | 44 / 70.4 s | `100.4 ± 2.7` | `3.42 [2.01] / 3.56 [1.58]` | `9.96 [1.29] / 7.36 [1.24]` | non-cohort (`direct_only_ab` `q>=1.5`) | — |
| `#12` | `kingman_a_01` `2012-01-17 12:47` | mixed | 115 / 188.2 s | `85.6 ± 38.4` | `3.76 [4.75] / 3.82 [4.50]` | `3.58 [1.29] / 2.70 [1.22]` | `echo_unclear` (`>=3.74` boundary) | `F / F / T` |
| `#03` | `ladd_d_03` `2009-08-01 12:00` | foraging | 64 / 59.9 s | `75.1 ± 6.5` | `6.38 [7.89] / 6.38 [6.36]` | `6.38 [6.94] / 6.40 [7.91]` | `matched_4h` (`>=3.74` positive ctrl) | `F / T / T` (`h=10 m`) |
| `#63` | `phr_b_11` `2017-12-16 07:29` | foraging | 63 / 120.7 s | `133.1 ± 9.0` | `8.90 [2.15] / 8.94 [3.55]` | `8.94 [2.92] / 8.92 [3.09]` | `matched_4h` (`>=3.74` positive ctrl) | `F / T / T` (dual `{10,14.5}`) |

1. **Individual counterexample (`#41`, `ladd_d_03`, `2009-05-23T00:10:00Z`).** Direct halves show a strong, narrow `< 3.74 ms` IPI (`3.700 ms [q=6.01]`, `3.660 ms [q=4.20]`, replicated in `alt` `3.72 / 3.66 ms` and `s9` `3.70 / 3.66 ms`). Half 1's echo peaks weakly near direct (`3.760 ms [q=1.46]`), but Half 2's echo peaks cleanly at **`7.840 ms [q=3.37]`** (replicated in `alt` `7.58 ms [q=2.98]` and `s9` `7.80 ms [q=2.92]`), `4.18 ms` above `D2` and far outside the stationary seabed shift (`+0.657 ms`). Whether caused by a second larger whale entering Half 2's echo window or a `p0-p2` double-lag peak (`~2 × 3.7 ms + shift`), it cleanly fails 4-half agreement (`disagreed_other`).
2. **PR `#3794` moving-bottom ceiling at `h_bot = 10.0 m`.** Even the single blind `< 3.74 ms` 4-half match (`#44`, `D = 3.56/3.52 ms`, `E = 3.56/3.54 ms`, `p2 = 4.03/4.05`, `sf = 1`) fails PR `#3794` at both `h = 10.0 m` and `h = 14.5 m` (passing only at `h = 20 m`), because its shallow surface-echo lag (`dt = 36.10 ± 2.00 ms` at `z_h = 1082 m`, `bot_shift_pred = 0.611 ms`) leaves a moving single-pulse seabed bounce geometrically feasible. Crucially, both `>= 3.74 ms` positive-control matches (`#03` at `dt = 75.1 ms`, `#63` at `dt = 133.1 ms` under dual `{10, 14.5} m`) also fail PR `#3794` at `h = 10.0 m`.

## Post-hoc scorer and method audit notes

- **Inclusive permutation fix (`score.py` / `check.py`).** In the initial frozen scorer, the cross-week derangement loop discarded the identity permutation (`dn == 0`), producing an artificial `perm_p = 0.001026` on the 2-track `>= 3.74 ms` positive control (`#03`, `#63`, where exact inclusive `p = 0.50`; the same artifact noted in [`discoveries/dual-viewpoint-ipi.md`](../../discoveries/dual-viewpoint-ipi.md)). Both `score.py` and `check.py` were updated post-hoc to score inclusive full permutations (never discarding identity) and emit `perm_p = null` whenever `len(e_pool) < 4`, plus fail closed (`FAILED_CLOSED`) if `processed.tsv` is empty, has duplicate/mismatched files vs. sibling `screen.tsv`, or disagrees with `len(tracks.tsv)`. No `< 3.74 ms` count or verdict changed (`UNDERPOWERED` before and after).
- **Seabed shift probe skirt overlap (`pipeline.py:724-728`).** The frozen seabed probe window `[iv[0] - 0.50, iv[1] + 0.50] ms` excludes `|lag - ipi| <= 0.35 ms` from the rival denominator `p_far` but not from the probe numerator `pm`. For small predicted shifts (`0.50–0.85 ms`, e.g., `#44` where `bot_shift_pred = 0.611 ms` places the probe lower edge at `3.67 ms`, `0.11 ms` from the `3.56 ms` peak), `e1_shift_d1_q = 2.74` captures the main IPI peak skirt and is not independent evidence of a seabed bounce. `pipeline.py` is preserved unmodified to keep `tracks.tsv` reproducible (`0` tracks scored `shifted_seabed` in this run); future reuse should exclude `|lag - ipi| <= 0.35 ms` from `pm`.
- **Non-brittle ledger test (`test_offline.py`).** Exact parity between frozen `blocked_dates.tsv` and live upstream ledgers was verified at pre-scoring freeze (`84140e3d9f` / `f87ceb76c1`), then relaxed post-hoc in `test_offline.py` to verify `blocked_dates.tsv` SHA-256, `t04_exclusions.tsv ±1 day` coverage, and `0` schedule overlaps so future PRs adding new dates to `main` do not break offline tests.

## Limits and next step

- **What this test rules out:** Simply growing tracks up to `300 s` and raising the per-deployment cap from `6` to `30` on broadband-screened `10 m`-off-bottom Pacific HARPs does **not** yield a powered, PR `#3794`-cleared blind confirmation of `< 3.74 ms` dual-path IPI.
- **What this test cannot rule out:** Genuine `< 3.74 ms` maternal/small-whale foraging or coda IPIs remain neither confirmed nor refuted (`1/2` 4-half match with `0` seabed shifts, `2/3` direct-conditioned cross-half `compat_2h`, `2/3` `q >= 1.5` echo agreement).
- **Next step:** Do not repeat broadband-screened single-hydrophone `10 m` HARP scans for `< 3.74 ms` confirmation. Instead, test `< 3.74 ms` caller-size IPI where moving-bottom geometry is directly broken: (1) multi-hydrophone or tagged dual-viewpoint recordings (e.g., Dominica DTAGs or synchronized arrays) and/or (2) single-click waveform IPI on `T-2994` (`#2994`) social codas or steep-angle (`dt >= 150 ms`) / tall-mooring (`h_bot >= 20 m`) encounters screened directly for paired surface echoes rather than raw click counts.

## Replay

Instant offline verification from committed derived tables without overwriting the committed reference (pure Python 3 stdlib, zero downloads):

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

Expected output: empty `diff`, `CHECK PASS (0 mismatches)`, `stratum_a_verdict = "UNDERPOWERED"`, `stratum_ab_verdict = "UNDERPOWERED"`, `n_processed_files = 127`, `n_stage_b_errors = 0`, `n_tracks_total = 66`, `noise_ab_fm.match_4h = 0`. See [`experiments/long-window-maternal-ipi/README.md`](../../experiments/long-window-maternal-ipi/README.md) for synthetic unit tests, full NOAA GCS re-extraction commands, and SHA-256 checksums.
