# T-5029 · Two-ocean test of coda-to-hunt onset (`SRHGOM` Gulf and `SPIPAN200` Pacific): NOT_HELD

**Verdict: `NOT_HELD` in both oceans** (frozen pre-registration Commit 1 [`d8f76414af`](https://github.com/DenisSergeevitch/whales2human/commit/d8f76414af56ba050d6b46dda5f0242a76568902), [Draft PR #5029](https://github.com/DenisSergeevitch/whales2human/pull/5029), zero rules changed, `232/232` windows streamed with `0` failures). `assets/progress.json` is **unchanged** (`7/28 = 25%`).

- **Gulf of Mexico ([SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings), `181` 6-h windows, `52` `<= 2`-day encs):** **`NOT_HELD` — and strongly opposite sign.** In the `3–30 s` after a silent coda bout, a solitary steady hunting train began in **`3 of 92` (`3.3%`)** cases versus **`7.39` (`8.0%`)** usual at shifted silent places (excess **`-4.8 pp`**, 95% CI **`[-9.6, -0.4] pp`**, frozen 1-sided `p_shift = 0.9987`, `p_turn = 0.9143`, **`3/16`** encounters pos/neg, eye-verified **`1/30`** vs `2.08`). The upper bound of the 95% CI (`-0.44 pp`) cleanly excludes both Dominica's tag-transferred `+5.0 pp` benchmark and Blake Escarpment's `+4.2 pp` point estimate.
- **Pacific Islands ([SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality), `51` 6-h windows, `19` `<= 2`-day encs):** **`NOT_HELD` (underpowered: `21 < 40` silent calls).** Steady hunting trains began in **`3 of 21` (`14.3%`)** cases versus **`2.26` (`10.8%`)** usual (excess **`+3.5 pp`**, 95% CI **`[-2.7, +12.8] pp`**, `p_shift = 0.3745`, `p_turn = 0.1023`, `2/3` encounters pos/neg).
- **Important single-hydrophone caveat:** Without directional separation, `SRHGOM` and `SPIPAN200` pool all nearby whales (`median 2,212` and `1,485` primary clicks per `360 s` window; `95.5%` and `86.2%` of inter-click gaps `< 0.4 s`), so single-hydrophone steady-train detection saturates in the busiest half of windows (Gulf Q3+Q4: `1/48` vs `0.66` expected) and `Q3` pooled IPI yielded `0` pairs. Post-hoc checks confirm the Gulf deficit is **not** confined to busy windows or one deployment (`18/18` leave-one-deployment-out estimates negative, `Q1+Q2` quiet half: `2/44` vs `6.74` expected).

**Owner:** `@kirill-developer` with Antigravity · **PR:** [#5029](https://github.com/DenisSergeevitch/whales2human/pull/5029) · **Stage:** 3 (`CALLER`, unchanged at `1/4`) · **Data:** zero raw audio saved or committed; derived tables only in [experiments/caller-hunts-two-oceans/](../../experiments/caller-hunts-two-oceans/README.md).

---

## Frozen primary results

Closest prior tests: [T-4223](caller-hunts.md) (`11/64 = 17.2%` vs `8.3 = 13.0%`, `+4.2 pp`, `p = 0.098`, `p_turn = 0.043` on Blake Escarpment `SADEON`; `19/106 = 17.9%` vs `2.5` exploratory on Dominica `S19A`/`S429C`), [T-2152](coda-then-hunt.md) (Azores `13` vs `8.49`, `p = 0.074`), and [T-4386](../../discoveries/down-after-a-call.md) (`6–18 min` echo slopes on `SRHGOM`).

| Ocean | Test | Silent calls | `<= 2`-day encs | Hits | Usual | Excess rate | 95% CI | `p_shift` (1-sided) | `p_turn` | Encs (`+/-`) | Verdict |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| **Gulf** (`SRHGOM`) | **`Q1` bout** | `92` | `52` | **`3`** | **`7.3940`** | **`-0.0478`** | **`[-0.0961, -0.0044]`** | `0.9987` | `0.9143` | `3 / 16` | **`NOT_HELD`** |
| **Gulf** (`SRHGOM`) | `eye` subset | `30` | `23` | `1` | `2.0805` | `-0.0360` | `[-0.0806, +0.0067]` | `0.9234` | `0.8801` | `1 / 9` | `FAIL` |
| **Gulf** (`SRHGOM`) | `Q2` causal | `130` | `57` | `6` | `11.6402` | `-0.0434` | `[-0.0838, -0.0103]` | `0.9978` | `0.7693` | `5 / 18` | `NO_READING` |
| **Pacific** (`SPIPAN200`) | **`Q1` bout** | `21` | `19` | **`3`** | **`2.2625`** | **`+0.0351`** | **`[-0.0274, +0.1283]`** | `0.3745` | `0.1023` | `2 / 3` | **`NOT_HELD`** |
| **Pacific** (`SPIPAN200`) | `eye` subset | `2` | `2` | `0` | `0.0969` | `-0.0485` | `[-0.0969, +0.0000]` | `1.0000` | `0.3133` | `0 / 1` | `< 10` (n/a) |
| **Pacific** (`SPIPAN200`) | `Q2` causal | `29` | `22` | `3` | `3.5736` | `-0.0198` | `[-0.0780, +0.0329]` | `0.8574` | `0.9038` | `2 / 6` | `NO_READING` |

- **`Q3` IPI caller-identity lock:** `0` paired bouts in both oceans (all `6` `Q1` hits had pooled single-hydrophone `MAD > 0.15 ms` on either the coda or the hunting window).
- **`Q4` faint prior-train audit (`12 dB`):** **`0 / 3`** Gulf hits and **`0 / 3`** Pacific hits had a `12 dB` faint regular train present in `[a - 45, z + 3]`.
- **Gate details:** Gulf LOO min remaining share `0.6978` (of the negative total), `p_enc_sign = 0.999636` (1-sided `>`), `obs_D = -3.4817`. Pacific LOO min share `0.1606`, `p_enc_sign = 0.8125`, `obs_D = +1.9461`.

---

## Mirror-image reversal & post-hoc mechanism audit

Full output in [posthoc.txt](../../experiments/caller-hunts-two-oceans/posthoc.txt) (**post-hoc diagnostic only; frozen verdicts above are unchanged**).

### 1. Forward vs. reverse (`3–30 s` after vs. `3–30 s` before)
| Ocean | Test | FWD (`3–30 s` after) | REV (`3–30 s` before) |
| --- | --- | --- | --- |
| **Gulf** | `Q1` bout | `3/92 (3.26%)` vs `7.39 (8.04%)`, diff **`-4.39`** (`p_shift_2s = 0.0238`, `enc 3+/16-` `p_sign_2s = 0.0044`) | `8/103 (7.77%)` vs `8.91 (8.65%)`, diff **`-0.91`** |
| **Gulf** | `Q2` causal | `6/130 (4.62%)` vs `11.64 (8.95%)`, diff **`-5.64`** (`p_shift_2s = 0.0226`, `enc 5+/18-` `p_sign_2s = 0.0106`) | `12/135 (8.89%)` vs `15.16 (11.23%)`, diff **`-3.16`** |
| **Pacific** | `Q1` bout | `3/21 (14.29%)` vs `2.26 (10.77%)`, diff **`+0.74`** (`p_shift_2s = 0.7490`) | `2/18 (11.11%)` vs `3.21 (17.83%)`, diff **`-1.21`** |
| **Pacific** | `Q2` causal | `3/29 (10.34%)` vs `3.57 (12.32%)`, diff **`-0.57`** (`p_shift_2s = 0.9850`) | `5/23 (21.74%)` vs `3.85 (16.75%)`, diff **`+1.15`** |

In the Gulf, the deficit is **much stronger forward (`-4.39`) than reverse (`-0.91`)**, ruling out a purely symmetric `ALONE = 0.60 s` coda-finder artifact around the call.

### 2. Gulf crowding vs. genuine post-coda pause (`[z + 3, z + 30]`)
Comparing the `92` real silent Gulf bouts against `2,472` valid circularly shifted silent places:
- Mean primary click rate: **`11.77` vs `12.42` clicks/s** (`-0.66`, slightly *quieter* after real codas).
- Share of inter-click gaps `< 0.4 s`: **`0.9548` vs `0.9574`** (`-0.0027`, essentially identical).
- Share of `15 s` windows with `>= 6` collapsed clicks: **`0.9267` vs `0.8943`** (`+0.0324`).
- Share of `15 s` windows with `>= 6` regular `0.4–2.0 s` intervals: **`0.0121` vs `0.0136`** (`-0.0015`).

### 3. Gulf deployment stability & click-density quartiles
- **Leave-one-deployment-out (`18` deployments):** excess rate stays inside **`[-0.0595, -0.0339]`** (**`18/18` negative**). Only `dep01_s3` (`1/2` vs `0.964`) and `dep01_s6` (`1/5` vs `0.219`) were positive.
- **Click-count quartiles (`n_clicks_prim` per `360 s` window):**
  - `Q1 [47, 2,057]`: **`1/22 (4.5%)` vs `2.352 (10.7%)`** (diff `-1.352`)
  - `Q2 [2,057, 4,142]`: **`1/22 (4.5%)` vs `4.385 (19.9%)`** (diff **`-3.385`**)
  - `Q3 [4,142, 5,625]`: `0/22` vs `0.255` (diff `-0.255`, saturated)
  - `Q4 [5,625, 9,496]`: `1/26` vs `0.402` (diff `+0.598`, saturated)

Thus the Gulf negative result is carried by the **quieter half** (`Q1+Q2`: `2/44` vs `6.74`, `p` much stronger there than in saturated `Q3+Q4`), and is consistent with [T-4386](../../discoveries/down-after-a-call.md) (`SRHGOM` codas happen during surface rests, `6–18 min` before diving) and [T-2139](coda-then-stays.md) (surface codas predict *"not yet"* over the next 2 minutes). Because a single hydrophone cannot isolate the caller from companions or surface-active groups, this does **not** prove the caller suppresses its own hunting; it cleanly shows that **pooled whole-hydrophone `SRHGOM` recordings reject `T-4223`'s `+4–5 pp` / Dominica's `+15.6 pp` `3–30 s` post-coda hunting-onset prediction**.

### 4. Dual-IPI example (`G6_187`)
On `G6_187` (`dep04_s6`, `G2_082`, `wait = 3.38 s`), the `16` retained coda-bout clicks contained two distinct pulse-spacing modes (`~3.47 ms` × 8 and `~4.15 ms` × 2), and the subsequent hunting train (`11` clicks) locked tightly onto **`4.160 ms` (`MAD = 0.005 ms`, `9/11` clicks)**. Our frozen single-mode `MAD <= 0.15 ms` rule rightly abstained (`0` pairs). Future caller-lock work should use **per-click multi-modal IPI clustering** rather than a single bout-wide median.

---

## Independent verification

- [recount.py](../../experiments/caller-hunts-two-oceans/recount.py) (zero imports from `score.py`, plain Python loops) verified both offline (`results.csv` + `shift_profiles.json.gz` → `summary.json`) and click-to-window (`window_clicks.jsonl` → all `232` windows' `Q1`/`eye`/`Q2`/`Q4` counts); output recorded in [recount.txt](../../experiments/caller-hunts-two-oceans/recount.txt).
- [test_known.py](../../experiments/caller-hunts-two-oceans/test_known.py) passed all `5` synthetic tests in `20.09 s` prior to streaming any real audio (zero-lookahead `Q2`, `3.5%` null FP rate across `200` studies, planted recovery, `3.50/5.20 ms` IPI accuracy, and fast-coda/multipath collapse).
- Frozen Commit 1 files (`plan.md`, `score.py`, `test_known.py`, `manifest.csv`) are unchanged from [`d8f76414af`](https://github.com/DenisSergeevitch/whales2human/commit/d8f76414af56ba050d6b46dda5f0242a76568902).

## What would settle it

1. **Test the negative (`-4.8 pp`) Gulf finding as a new pre-registered hypothesis** on an **independent directional array** (where multi-whale click crowding does not saturate `0.4–2.0 s` tracking — e.g., Ocean Networks Canada 4-phone boxes or future `SADEON`/`S-AEON` pulse-verified codas), explicitly asking whether codas predict a **transient pause / delayed hunt onset** (`3–30 s` and `30–120 s`) beyond shared dive-cycle phase.
2. **Use multi-modal IPI clustering** (not a single bout-wide median) when linking a coda bout containing multiple whales (like `G6_187`) to a single subsequent hunting whale.

## Credits & sources

- **Gulf of Mexico:** [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) — BOEM, Cornell University, and WHOI (2023), `doi:10.25921/5zsb-7z22`. Call manifests reused from `T-2871` (`experiments/gulf-fast-start/`) and `T-4386` (`experiments/group-turns/`).
- **Pacific Islands:** [SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality) — NOAA PIFSC, `doi:10.25921/69ge-bc95`. Call manifest and exact durations reused from `T-2994` (`experiments/deep-callers/`).
- **Comparison benchmark:** [T-4223](caller-hunts.md) (`@sergey-nechaev`), [T-2152](coda-then-hunt.md) (`@ponikarovskii`), [T-4386](../../discoveries/down-after-a-call.md) (`@Tenischev`).
