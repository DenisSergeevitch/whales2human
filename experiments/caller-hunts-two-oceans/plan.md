# Plan · T-5020 · Two-ocean replication of coda-to-hunt onset (`SRHGOM` + `SPIPAN200`) with IPI caller lock

**Status:** Frozen Commit 1 (pre-registration, **zero real audio windows scored**).
**Owner:** `@kirill-developer` with Antigravity.
**Branch:** `research/caller-hunts-two-oceans` (cut from `upstream/main` at `30c93cb614`).
**Closest prior result & shared encounters:** Directly tests [T-4223](../../theories/failed/caller-hunts.md) (`11/64` vs `8.3`, `p = 0.098`, `p_turn = 0.043` on Blake Escarpment `SADEON`; `19/106` vs `2.5` exploratory on Dominica `S19A`/`S429C`), [T-2152](../../theories/failed/coda-then-hunt.md) (Azores `13` vs `8.49`, `p = 0.074`), and [T-4386](../../discoveries/down-after-a-call.md) (`6–18 min` echo-line slopes on `SRHGOM`). Reuses the `SRHGOM` and `SPIPAN200` call-time manifests (zero overlap with Dominica `S19A`/`S429C`, Azores `S300Z`, or Blake Escarpment `SADEON`; **never** scored for `3–30 s` coda-to-hunt onset before). What distinguishes caller-initiated hunting from a 9-minute shared dive-cycle phase or a companion starting to hunt is the joint test of (1) sharp `3–30 s` post-coda onset vs. `3–30 s` mirror-image reversal (`p_turn`), (2) strictly causal `z_row + 3 s` forecast (`Q2`), and (3) exact `2.0–9.0 ms` inter-pulse interval (`IPI`, body-size proxy) matching between the coda and the subsequent hunting train (`Q3`).

---

## 1. Blind Manifest (zero outcomes inspected)

Generated deterministically from pinned repo CSVs on `30c93cb614` (`experiments/caller-hunts-two-oceans/manifest.csv`, SHA-256 `ebc9611a9f482401b49f603760c92ad726547692f8e175a37fe63ac5d8cd819d`).

### Input CSV SHA-256 digests
- `experiments/gulf-fast-start/calls.csv`: `d121f06b5e96898b7c2b0bf4d6a972b4ccc4081c4c5b67104ee80acbbd6423cc`
- `experiments/gulf-fast-start/recordings.csv`: `4616871ae55c77f954e9f2d076b41762d03f16b6c6cc94c7ff51c901759ba775`
- `experiments/gulf-fast-start/looks.csv`: `a86e933c455118025df74261a0f78c9fdef81803cd66dee1a1d6c408a09c804d`
- `experiments/gulf-fast-start/whole-looks.csv`: `5593e2e85f124ce23644149a0f3e5aca0ff2a7a88c7c33a639417b5b8cbebc36`
- `experiments/group-turns/calls.csv`: `b8ba955eeb68fd1244d65129e46c29a69c041f49db7d5038a52917c264c16b4b`
- `experiments/group-turns/recordings.csv`: `d617ee1acaaa62b56c97ae19b4538cfe2202b197cc5632e331264ed89133bc7e`
- `experiments/group-turns/looks.csv`: `522f94f291286da561c97d5e5b2b05f2cdf749732308e0ccedd5c7ad7d837c5f`
- `experiments/deep-callers/every-call.csv`: `85f24e9c670e40f4f7bb0b9dbc314be15674262ea1eac2e50b89ac6fed47b581`
- `experiments/deep-callers/whole.csv`: `1bcbe55d1454cc1f5c84b1e0051a23259c6234305754e15e704b950b6917aa63` (exact Pacific coda `gaps`, 1,770/1,770 join by `(deployment, file, round(start, 2))`)
- `experiments/deep-callers/recordings.csv`: `84e5ecd72ecb15b318768d9ef5a221ecef1b418ec4c79bae313695b29e4a95c0`

### Window selection (strictly zero-bias)
- Rows are clustered into **coda bouts** within each `(deployment, file)`: consecutive rows with `< 60.0 s` gap from prior bout end merge into one bout (`Q1`).
- Bouts are grouped into **6-hour encounters** per deployment (`gap >= 6 h` starts a new encounter). For cross-deployment statistical uncertainty and bootstrap resampling, UTC dates `<= 2` days apart within each ocean form one **`<= 2`-day encounter** (`encounter_2d`).
- **One fixed `360 s` window per 6-hour encounter:** take the **chronologically first** bout whose midpoint falls inside `[180.0, file_len - 180.0] s` (`file_len = 3600 s` for `SRHGOM`, `2250 s` for `SPIPAN200`). Window is `[max(0, center - 180), min(file_len, ws + 360)] s`. **NO clutter filtering** and **NO outcome peeking**.
- All coda bouts/rows inside `[win_start + 45.0, win_end - 45.0] s` are scored identically. Eye-verified `'not'` rows from `deep-callers/every-call.csv` are excluded prior to window selection.

| Ocean | Source archive | 6-h windows | `<= 2`-day encs | Deployments | Bouts in win | Rows in win | Eye-verified windows |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **Gulf** | [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) (`197,368 Hz`) | `181` | `79` | `18` | `201` | `559` | `79` |
| **Pacific** | [SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality) (`200,000 Hz`) | `51` | `44` | `5` | `58` | `100` | `17` |
| **Total** | Both oceans | `232` | `123` | `23` | `259` | `659` | `96` |

Audio is streamed strictly in memory via HTTP byte ranges + FLAC frame sync + `ffmpeg -f flac -i pipe:0 -f f32le -ac 1 pipe:1`. **Zero raw audio is saved to disk or committed.**

---

## 2. Click Detection & Multipath Collapse

Uses 64-bit float64 sliding-window energy matching `gulf-mended` (fixing `whale.py`'s 32-bit accumulation bug):
1. Decimate by `Q = 4` (`49,342 Hz` Gulf / `50,000 Hz` Pacific) using a 56-tap Kaiser(`beta=6`) FIR low-pass at `20.5 kHz`.
2. Apply 4th-order Butterworth high-pass at `2.5 kHz` (`sosfilt`).
3. Compute 10-sample (`~0.20 ms`) `float64` sliding-window mean energy `e`. Estimate noise floor in `1028`-bin steps (~`0.25 s`) using the median over `±4` blocks.
4. Detect local peaks (`±4 ms` refractory) above:
   - **`18.0 dB`** SNR (`primary` clicks for `Q1`, `Q2`, `Q3`).
   - **`12.0 dB`** SNR (`faint` clicks for `Q4` audit only).
5. **Sperm-whale colour gate** (on full-rate `512`-sample Hann FFT centered at each peak): `colour_db = max(E[25-40 kHz], E[40-60 kHz]) - max(E[6-10 kHz], E[10-16 kHz])`. Retain clicks with `colour_db <= -4.0 dB` (rejecting high-frequency dolphins/beaked whales).
6. **Multipath copy collapse:** drop any click arriving `<= 0.12 s` after the preceding retained click **strictly inside steady-window regular-interval counting** (matching `T-4223` Rules 5–6), preserving uncollapsed `4 ms`-refractory peaks for causal slow-click checks and `Q3` fast-coda IPI extraction.
7. **Call-click exclusion:** clicks inside `[row_start - 0.01 s, row_end + 0.12 s]` belong to that coda row and are excluded from hunting counts (in `Q2`, strictly only for rows already ended by the forecast time).

---

## 3. Exact Frozen Tests (`Q1`–`Q4`)

All timestamps in a window are shifted to local `[0.0, 360.0) s`.

### `Q1` · Bout look-back (`T-4223` Rule 1)
- **Steady hunting window:** a `15 s` window starting at whole second `s` containing `>= 6` **regular intervals** (`0.4 < med_11 < 2.0 s` and `|gap - med_11| < 0.25 * med_11`, where `med_11` is the median of the interval and up to 5 neighbors on each side).
- **Out of silence** for bout `[a, z]`: NO steady `15 s` window wholly inside `[a - 45, z + 3]`, AND NO **slow click** (non-excluded click with no other non-excluded click within `(0.12, 0.40] s` before or after it among clicks `< z + 3.0`) inside `[z, z + 3.0)`.
- **Hunt begins:** at least one steady `15 s` window starts in `[z + 3, z + 30]` (with all known row clicks excluded).
- **Mirror image (`p_turn`):** exact time reversal `t -> 360 - t` (a hunt *ended* in `[a - 45, a - 3]` while `[a - 3, z + 30]` is silent and `[a - 3, a)` has no slow click). For each `<= 2`-day encounter, compute `D_e = (hunts_fwd - usual_fwd) - (hunts_rev - usual_rev)`. One-sided sign-flip permutation test (`9,999` draws, seed `[5020, 2]`).
- **Circular shift (`p_shift`):** shift all silent calls of a window together by `s in 0..359` whole seconds with the click train wrapped modulo `360.0 s`. Keep shifts where every call remains out of silence. `usual` = mean hunts across valid shifts. `p_shift` = share of `9,999` per-window shift draws (seed `[5020, 0]`) + observed achieving `>=` observed total hunts.
- **Uncertainty:** `2,000`-draw bootstrap over `<= 2`-day encounters (`seed [5020, 3]`) for 95% CI on excess `sum(hunts - usual) / sum(silent_calls)`. Also report leave-one-encounter-out minimum remaining excess share and one-sided encounter sign test `p_enc_sign`.

### `Q2` · Strictly causal per-row forecast (`T-4223` Rule 2)
- Each coda row in chronological order of `row_end` receives a forecast at `z_row + 3.0 s` unless it starts `< 30.0 s` after the last click of an earlier forecast row.
- **Zero lookahead:** eligibility uses strictly clicks with `t < z_row + 3.0` and rows with `row_end <= z_row`. Unfinished rows' clicks remain IN as ordinary clicks. Same slow-click veto, mirror-image reversal, circular shift (`seed [5020, 1]`), and bootstrap.

### `Q3` · IPI caller-identity lock (whole-hydrophone caller proof)
- For each primary click peak in the full-rate `2.5 kHz` high-passed waveform, take `[-2.0 ms, +12.0 ms]`, compute the Hilbert envelope, and compute the normalized zero-mean autocorrelation over lags `[2.0, 9.0] ms`.
- Peak `SNR = (peak - median_bg) / max(1.4826 * MAD_bg, 1e-9)` where `bg` excludes `±0.3 ms` around the peak.
- Keep clicks with `SNR >= 3.0`. A coda bout or hunting train (`[z + 3, z + 30]` first steady window) yields a valid `IPI` if it has `>= 3` retained clicks with `MAD(IPI) <= 0.15 ms`; its value is the median IPI.
- **Caller match:** `|IPI_hunt - IPI_coda| <= 0.15 ms`. Tested against `10,000` cross-encounter permutations pairing each bout's coda IPI with random hunting-train IPIs from other `<= 2`-day encounters (seed `[5020, 4]`).

### `Q4` · Faint prior-train audit (`T-3944` check)
- For every `Q1` hit (`hunt begins`), re-run the steady-window silence check on the **`12.0 dB`** faint-click stream (still colour-gated `<= -4.0 dB`) over `[a - 45, z + 3]`. Report the fraction of hits that had a faint regular train already present prior to the coda.

---

## 4. Frozen Decision Gates

Evaluated **independently** in each ocean (`gulf` and `pacific`):
- **`HELD` for `Q1`** requires **ALL** of:
  1. `n_silent_calls >= 40` and `n_encounters_2d >= 10`.
  2. `p_shift <= 0.05`.
  3. Encounter-bootstrap 95% CI lower bound `> 0.0`.
  4. Leave-one-encounter-out (removing any single `<= 2`-day encounter) retains `>= 50%` of observed excess.
  5. Mirror-image reversal `p_turn <= 0.05`.
  6. Eye-verified subset (`has_eye_call == 1`) retains `>= 50%` of the excess rate (if `>= 10` silent eye-verified calls exist; otherwise marked `NOT_POWERED` and reported separately).
- **`Q2` reading** is granted only if `Q1` is `HELD`; otherwise reported descriptively as `NO_READING`.
- **`TRANSFERRED` (cross-ocean)** requires `Q1` `HELD` in **both** `SRHGOM` (Gulf) and `SPIPAN200` (Pacific).
- **`CALLER_VERIFIED`** additionally requires `Q3` IPI match rate significantly above cross-encounter permutation null (`p_ipi <= 0.05`, `n_paired_ipi >= 10`).

*Note:* An independent second scorer (`recount.py`, zero shared code with `score.py`) will verify every count from derived click/bout tables before final PR submission. `assets/progress.json` is **not** modified in Commit 1.
