# T-3944 follow-up · Faint click trains precede apparent beginnings on two more seafloor recorders, and directional beamformer masking plus loudness selection explain the companion-present drop

**When a hunting sperm whale seems to start clicking on a seafloor recorder, it was usually already clicking faintly — and the apparent drop when another whale is nearby is an artifact of loudness selection and direction pull, not evidence that whales start clicking anew in company.** Running the frozen faint-train search of [T-3944](already-clicking.md) on two untouched 16 kHz deployments confirms pre-clicking before **57.4% (52.3 to 63.6%)** of 502 apparent beginnings at Blake Escarpment a year later (`BLE2019-705`, zero date overlap) and **59.2% (50.3 to 67.3%)** of 241 beginnings at Savannah Deep 330 km north (`SAV2018-509`). The table-only rule (`loud >= 18 dB` and `before60 == 0`) transfers at `BLE2019-705` (**26.4%** vs **69.8%**) but fails its 35% ceiling at `SAV2018-509` (**45.7%** all, **42.4%** excluding noise drops). An unconfounded paired planting experiment on `BLE2019-705` (`125` hosts, `15` weeks) resolves T-3944's open companion puzzle: an active companion `15°` away cuts `5.8 dB` planted-train recovery by **−30.4 pp (−43.5 to −16.5 pp)** relative to `90°`, driven **87% (`41/47` misses)** by broadband direction-pull (`off > 5.0°`) rather than click masking. Together with beginner loudness (`+1.4 dB` louder in company), directional masking shrinks the companion-minus-solo gap from **−18.4 pp (−36.5 to −1.1 pp)** to **−4.6 pp (−21.8 to +13.7 pp)**, and companions `≥ 45°` away match loudness-matched solo beginnings (**+0.8 pp, −17.9 to +14.3 pp**). Finally, the hourly hum seen on `BLE2018-384` is **absent on `BLE2019-705`** (`1/502 = 0.2%`) but **present on `SAV2018-509`** (`51/241 = 21.2%`, all 51 in the `:41` slot, drifting `+49 s` over 256 days), showing a 2018–2019 lander instrument fault rather than a site sound.

2026-12-28 · `@angryarabianman` (with Antigravity) · branch `research/already-clicking-second-recorders` · PR pending · [Frozen plan](../../experiments/already-clicking-replication/plan.md) (`3c897ff4`, committed before any `BLE2019-705` or `SAV2018-509` audio was downloaded) · [Replay & checksums](../../experiments/already-clicking-replication/README.md) · [Summary output](../../experiments/already-clicking-replication/results/summary.txt) · Parent: [T-3944](already-clicking.md) ([#3944](https://github.com/DenisSergeevitch/whales2human/pull/3944)) · Stage `HEAR` / methodological guard for `LISTENER` (no progress check changed).

![Three panels. A: Background-adjusted faint-train share before apparent beginnings is 48% on BLE2018-384 (T-3944 even), 57.4% on BLE2019-705, and 59.2% on SAV2018-509; the table-only rule (loud >= 18 dB and before60 = 0) gives 26%, 26.4%, and 45.7% (above the 35% cap on SAV2018-509). B: Paired unconfounded planted-train detection on BLE2019-705 (n = 125) drops from 89.6% at 90 degrees from an active companion to 59.1% at 15 degrees (-30.4 pp), with 87% of 15-degree misses caused by SRP direction pull (off > 5 degrees). C: On BLE2019-705, the raw companion-minus-solo faint-train gap (-18.4 pp) shrinks to -11.9 pp after loudness standardization, -4.6 pp after loudness and masking adjustment, and +0.8 pp for companions at least 45 degrees away.](../../experiments/already-clicking-replication/replication_and_masking.png)

## Why this matters for listener studies

When testing whether a hunting whale reacts to a neighbour that "begins to click", a table onset cannot be treated as a real acoustic start if the whale was already clicking softly while turned away from the recorder. [T-3944](already-clicking.md) established this on a single 2018–2019 lander (`BLE2018-384`), but left two critical open questions:

1. **Does the result transfer to other landers and sites**, and can researchers trust T-3944's table-only filter (`loud >= 18 dB` and `before60 == 0`) without opening raw sound?
2. **Why did beginnings with an active companion (`listeners >= 1`) show fewer faint trains before them (`33%` vs `57%` on `BLE2018-384`)?** T-3944 explicitly left open whether whales in company genuinely start clicking anew more often (`H_behav`), or whether the companion's clicks hide real faint trains (`H_mask`). If `H_behav` were true, companion beginnings would be cleaner than solo beginnings; if `H_mask` is true, companion beginnings are *less* clean than the beamformer reports.

## Closest result, encounter independence, and frozen tests

- **Closest result:** [T-3944](already-clicking.md) (`BLE2018-384`, 2018-11-07 to 2019-11-12, 1,272 beginnings).
- **Shared encounters:** **Zero** on `BLE2019-705` (2019-11-26 to 2020-11-25, separate `AMAR705` lander; `tracks.py` sets `START = 20191115`, excluding the early-November 2019 overlap with `BLE2018-384`). On `SAV2018-509` (2018-11-30 to 2019-08-13, Savannah Deep, ~330 km north, `AMAR509`), 15 of 36 calendar dates overlap `BLE2018-384` across sites; both the full deployment (24 weeks) and the 21 non-overlapping dates (17 weeks, `n = 158`) are reported.
- **Frozen plan:** Every threshold, seed (`20261228`), bootstrap rule (4,000 whole-week draws), and pass/fail criterion was committed in [`plan.md`](../../experiments/already-clicking-replication/plan.md) (`3c897ff4`) before downloading a single audio file.

## Pre-registered results (P1–P5b)

### 1. Replication (`P1`), cross-site transfer (`P3`), table-only rule (`P2`), and hourly hum (`P4`)

| Metric (95% whole-week CI) | `BLE2018-384` (T-3944 even, ref.) | `BLE2019-705` (new year & unit) | `SAV2018-509` (Savannah Deep, 330 km N) | Verdict |
| --- | ---: | ---: | ---: | --- |
| Beginnings (weeks, recs) | 841 (23, 469) | **502 (32, 321)** | **241 (24, 154)** | |
| Clean-host calibration `5.8 dB` / empty | 85% / 9% (`n = 150`) | **93.3% / 7.3%** (`n = 150`) | **85.0% / 11.7%** (`n = 120`) | Calibration strong |
| Raw faint train before (`<= 5°`) | 56% (49–60%) | **62.0% (56.5–67.9%)** | **63.5% (54.8–71.0%)** | |
| Near 12°/16° background (`b`) | 14.0% (11–16%) | **10.6% (6.7–13.6%)** | **10.5% (6.8–13.6%)** | |
| **Background-adjusted `(F - b)/(1 - b)`** | 48% (41–54%) | **57.4% (52.3–63.6%)** | **59.2% (50.3–67.3%)** | **P1 & P3 PASS** |
| Leave-one-week-out range (adj.) | — | `55.8% to 59.0%` | `57.4% to 61.6%` | No single week carries it |
| Non-overlapping dates with `BLE2018-384` | — | 502/502 (all) | **63.4% (54.2–72.8%)** (`n = 158`, 17 wks) | **P3 PASSES strictly** |
| **Same whale by rhythm (of found)** | 75% (62–93%) | **80.6% (63.0–99.4%)** (`259/311`) | **110.8% (79.6–150.9%)** (`117/153`) | **P1 & P3 PASS** |
| Same whale by rhythm (of all) | 42% (34–51%) | **49.9% (39.8–60.0%)** | **70.3% (48.8–95.1%)** | |
| **P2 Rule (`loud >= 18 & before60 == 0`)** | 26% vs 62% (`n = 152`) | **26.4% (18.8–36.7%)** vs 69.8% (`n = 91`), gap **+43.5 pp** | **45.7% (29.0–57.1%)** vs 67.7% (`n = 46`), gap **+22.0 pp** | **PASSES BLE, FAILS 35% cap at SAV** |
| P2 Rule, no-noise only | 22% vs 65% (`n = 124`) | **26.4%** vs 70.0% (`n = 91`), gap **+43.6 pp** | **42.4% (25.0–53.7%)** vs 71.3% (`n = 33`), gap **+28.9 pp** | Same split verdict |
| **P4 Noise-drop (`noisy_s >= 10`)** | 139/841 (16.5%); 233/1,272 (18.3%) | **1/502 = 0.2% (0.0–0.8%)** | **51/241 = 21.2% (12.7–28.6%)** (`51/51` at `:41`) | **Not site-wide; 2018–19 lander hum** |

Notes on **P2** and **P3**:
- On `SAV2018-509`, the rhythm ratio exceeds 100% (`110.8%`) because the within-loud-train cut reference (`cut = +0.36`) had slightly more missed clicks than the faint-to-loud boundary (`x = +0.42`, `swap = -0.14`); its 95% weekly CI lower bound is `79.6%`, far above the `30%` pass threshold.
- On `SAV2018-509`, T-3944's table-only rule still sharply reduces pre-clicking (`+22.0 pp` all, `+28.9 pp` no-noise), but leaves **42–46%** of retained beginnings with a faint train before them — failing the pre-registered `< 35%` ceiling. Table-only filtering cannot be assumed uniformly clean across sites without sound checks.

### 2. Unconfounded paired angular masking (`P5a`) on `BLE2019-705`

For every unique `BLE2019-705` recording with a `listeners >= 1` beginning (`125` hosts across `15` weeks, `0` skipped), we planted **the exact same different-date donor train** into quiet control directions (`<= 3` table clicks within `6°`, `>= 15°` from the real beginner, `>= 20°` from any other tracked whale) at exact angular offsets $\delta \in \{15^\circ, 20^\circ, 30^\circ, 60^\circ, 90^\circ\}$ from the nearest active companion whale:

| Offset $\delta$ from active companion | Hosts (`BLE2019-705`) | Empty control (`None`) | Planted `5.8 dB` found | `5.8 dB` paired diff vs `90°` (95% wk CI) | `5.8 dB` misses: SRP `off_pulled` / `score_low` | `5.8 dB` `rest` veto of `F > 2.5` clicks | Planted `2.8 dB` found | `2.8 dB` paired diff vs `90°` (95% wk CI) |
| ---: | ---: | ---: | ---: | ---: | :---: | ---: | ---: | ---: |
| **15°** | 116 | 5.2% | **59.5%** | **−30.4 pp (−43.5 to −16.5 pp)** | **41 / 6** | 6.0% | **22.4%** | **−13.9 pp (−22.9 to −4.3 pp)** |
| **20°** | 122 | 3.3% | **82.8%** | −6.6 pp (−15.4 to +3.1 pp) | 11 / 10 | 5.9% | **23.0%** | **−14.0 pp (−21.6 to −3.7 pp)** |
| **30°** | 122 | 12.3% | **85.2%** | −4.1 pp (−10.7 to +3.0 pp) | 12 / 6 | 5.5% | **32.8%** | −4.1 pp (−9.9 to +0.9 pp) |
| **60°** | 124 | 14.5% | **89.5%** | +0.8 pp (−4.2 to +6.6 pp) | 3 / 10 | 6.0% | **37.1%** | +0.8 pp (−5.4 to +8.2 pp) |
| **90°** | 124 | 13.7% | **88.7%** | reference (`89.6%` on `15°` pairs) | 6 / 8 | 6.3% | **36.3%** | reference (`36.5%` on `15°` pairs) |

**P5a PASSES decisively** (LOWO range for `15° vs 90°` at `5.8 dB`: `−33.0 to −23.7 pp`; every single week negative). Crucially, the click-level mechanism log reveals **why** masking occurs:
- It is **not** primarily the `rest >= 2.5 * floor` click veto (which stays flat at `5.5–6.3%` across all angles).
- At `15°`, **41 of 47 misses (`87.2%`)** at `5.8 dB` (and `53` misses at `2.8 dB`) still passed `score >= 3.6`, but the broadband SRP direction check (`points()`) got **pulled `> 5.0°` off-target toward the louder companion**.
- The same pull suppresses even empty-control detections at `15°–20°` (`5.2%` and `3.3%` vs `13.7%` at `90°`, paired diff `−10.7 pp [−18.6, −3.9 pp]` at `20°`).
- Higher overall click clutter compounds the `15°` pull: at `5.8 dB`, `15°` recovery drops from `73.5%` (`< 150` clicks on all sides, `n = 34`) to `53.7%` (`>= 150` clicks, `n = 82`), whereas `90°` stays flat (`91.2%` vs `87.8%`).
- `SAV2018-509` (`24` hosts, `10` weeks) shows the same directional pattern at `2.8 dB` (`15° vs 90°`: `−18.2 pp [−33.3, 0.0 pp]`; `20° vs 90°`: `−13.0 pp [−26.3, 0.0 pp]`) and on empty controls (`20° vs 90°`: `−21.7 pp [−37.0, −6.2 pp]`).

### 3. Decomposing the companion-present drop (`P5b`) on `BLE2019-705`

`BLE2019-705` cleanly replicates T-3944's raw companion deficit (no-noise): **50.3%** (`n = 179`, 15 wks) with an active companion vs **68.6%** (`n = 322`, 32 wks) solo (**−18.4 pp [−36.5, −1.1 pp]**; background-adjusted **−23.5 pp [−39.2, −6.8 pp]**). Adjusting step by step removes the gap:

| Comparison on `BLE2019-705` (no-noise) | Companion | Solo | Companion − Solo (95% weekly CI) |
| --- | ---: | ---: | ---: |
| **Raw faint-train share** | 50.3% (`n = 179`, med `16.8 dB`) | 68.6% (`n = 322`, med `15.4 dB`) | **−18.4 pp (−36.5 to −1.1 pp)** |
| **Loudness-standardized** (5 frozen bins `[0,14)..[22,99)`) | — | — | **−11.9 pp (−27.0 to +1.9 pp)** |
| **Masking-adjusted** (`eff_A_comp = 76.4%`, `A_solo = 92.6%`) | 58.0% (38.8–80.5%) | 71.3% (66.5–75.2%) | −13.3 pp (−33.9 to +9.8 pp) |
| **Loudness-standardized + masking-adjusted** | — | — | **−4.6 pp (−21.8 to +13.7 pp)** |
| **Far companions only (`nearest >= 45°`, `n = 45`, 11 wks)** | 64.4% (raw) | 68.6% (raw) | raw −4.2 pp (−26.2 to +11.7 pp); **loud-std +0.8 pp (−17.9 to +14.3 pp)** |

Among the `179` companion beginnings on `BLE2019-705`, **100 (`55.9%`)** lie within `< 25°` of a tracked whale (median `22.1°`), and real faint-train detection tracks angular separation monotonically (`[0, 25°)`: `44.0%`, `[25, 45°)`: `50.0%`, `[45, 90°)`: `63.6%`, `[90, 181°)`: `65.2%`), mirroring `BLE2018-384` (`37.3% -> 47.3% -> 58.1% -> 71.0%`). Within matched `clicks_all_sides` strata (`[0, 50)`, `[50, 150)`, `[150, 400)`), companion and solo rates agree within `−4.6` to `+2.9 pp`.

**P5b verdict (by the frozen rule):** **Loudness selection plus directional beamformer masking explain the observed companion-present drop** (`−4.6 pp [−21.8, +13.7 pp]` combined residual; `+0.8 pp [−17.9, +14.3 pp]` for loudness-matched companions `>= 45°` away). There is no support for `H_behav` ("whales start clicking anew more often in company"), though the residual interval does not exclude a modest (~10–15 pp) behavioral difference.

## Post-hoc diagnostics (labelled exploratory, no vote)

1. **Direct confirmation of SRP direction pull on real whale beginnings:** On `BLE2019-705` (no-noise), the share of real beginnings passing `score >= 3.6` is virtually identical for `solo` (`84.2%`, `271/322`) and `comp < 25°` (`81.0%`, `81/100`), while the share rejected specifically by `off > 5.0°` jumps from **`15.5%` (`50/322`)** in `solo` and **`17.8%` (`8/45`)** in `comp >= 45°` to **`37.0%` (`37/100`)** in `comp < 25°` (`66.1%` of all misses). `SAV2018-509` shows the same jump: `9.4%` (`15/159`) in `solo` vs **`44.4%` (`4/9`)** in `comp < 25°` and `6.7%` (`1/15`) in `comp >= 45°`. This confirms on real whales the exact `off_pulled` failure mode caught by our planted experiment.
2. **New known fault — hourly drifting hum on `SAV2018-509`:** All `51/51` `after_noise` beginnings on `SAV2018-509` (`42` unique recordings) fall in the `:41:41Z` hourly recording slot (`0/81` at `:01`, `0/32` at `:21`). The noise jump (median `+15.8 dB` in `2–7.6 kHz`) ended at **`369–371 s`** (`47:51` past the hour) on `2018-11-30` and drifted steadily later to **`417–419 s`** (`48:40` past the hour) on `2019-08-13` — `+49 s` over `256` days (`~+0.19 s/day`, `~2.2 ppm`), matching `BLE2018-384`'s `+56 s` over `321` days (`~2.0 ppm`) on the same 2018–2019 ADEON deployment cycle. Added as `lander-hum-sav` in [`tools/known-faults.csv`](../../tools/known-faults.csv).

## Independent verification

1. **Standalone stdlib recount (`recount.py`):** Independently recomputed all counts, raw and background-adjusted shares, rhythm continuity ratios, table-only rule gaps, noise-drop counts, loudness-standardized companion gaps, calibration rates, and paired angular masking contrasts directly from the saved `.csv.gz` tables on both deployments: **exact pass (`tol = 1e-9`)**.
2. **Independent raw-audio beamformer check (`second_check.py`):** Re-scored 40 randomly sampled raw audio slices (`20` `BLE2019-705`, `20` `SAV2018-509`; `10` found + `10` not found per recorder) using the separate float64 + `np.convolve` + prefix-max DP implementation of [`second.py`](../../experiments/turn-to-starter/second/second.py): **40/40 exact decision agreement**, `max |Δscore| = 0.00`, `max |Δoff| = 0.0°`.

## Limits and next step

- **No listener response tested:** This study audits apparent acoustic onsets and beamformer masking; it does not test whether one whale responds to another.
- **Residual behavioral uncertainty:** While loudness selection and directional masking reduce the companion-minus-solo gap to `−4.6 pp` (`+0.8 pp` at `>= 45°`), the 15-week companion sample yields wide CIs (`−21.8 to +13.7 pp`), so a modest (~10–15 pp) behavioral onset difference is not ruled out.
- **Masking correction uses `5.8 dB` sensitivity:** Real faint trains span a range of SNRs including near `2.8 dB` (where `20°` also loses `−14.0 pp`), so the `5.8 dB` masking correction is conservative for the faintest trains.
- **Implication for future onset-based listener tests:** Do not treat "no faint train detected" next to an active companion (`< 25°`) as a verified silence without either widening/correcting SRP direction pull (e.g., nulling or subtracting the loud companion's clicks before SRP) or verifying onset on a second spaced receiver or synchronized tag.

## Sources and credit

- **Sound recordings:** [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) — ADEON 4-channel bottom-lander 16 kHz FLAC recordings (`BLE2019-705` / `AMAR705` and `SAV2018-509` / `AMAR509`), University of New Hampshire and JASCO Applied Sciences, archived publicly by NOAA NCEI. No raw audio is published here.
- **Single-click tables:** [T-2986](../../tools/whale-minutes.md) (`@lemonleks`, [#2986](https://github.com/DenisSergeevitch/whales2human/pull/2986)) derived from SADEON using the detector of `@abarsegov`.
- **Frozen faint-train method:** [T-3944](already-clicking.md) (`@codeproger`, [#3944](https://github.com/DenisSergeevitch/whales2human/pull/3944)).
