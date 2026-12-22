# T01 · Public multi-tag archive audit against the paired-data gate (2026-12-22)

[T01 · Dive intentions](dive-intention.md) · [Paired-data gate](paired-data.md) · @svetamorag (with Antigravity agent) · [#1476](https://github.com/DenisSergeevitch/whales2human/pull/1476) · 2026-12-22 · exploratory inventory audit (no outcomes scored)

**Zero of 16 audited public multi-tag and comparison archive groups currently pass the nine-gate [paired-data.md](paired-data.md) checklist for an independent T01 dive-departure listener test.** Running the repository's [blinded inventory checker](../../tools/check_pair_inventory.py) over all 16 public groups yields **`groups 16 candidates 0`**, with every group failing `source_verified` (16/16), `both_tempos` (16/16), and `prior_coverage` (16/16). In particular:

1. **Project CETI 2024 ([S590Z](../../SOURCES.md#s590z-dominica-feeding-buzzes)/[S600Z](../../SOURCES.md#s600z-dominica-movement)/[S704C](../../SOURCES.md#s704c-ceti-coverage)) has zero shallow windows, zero codas, and zero cross-tag clocks.** Every row in `ceti2024/buzz_features.csv` (336 rows, 13 units) lies at `depth_mean_m >= 414.72 m`, and every row in `dswp/buzz_events.csv` (3,686 rows, 34 deployments) lies at `avg_depth_m >= 323.50 m`. Its public `DATA_POLICY.md` excludes raw audio, raw sensor streams, absolute timestamps, and identity crosswalks.
2. **Retagged Dominica 2014–2016 ([S19A](../../SOURCES.md#s19a-retagged-deployment)) adds zero newly anchored multi-tag pairs beyond [S01](../../SOURCES.md#s01-dominica-dialogues).** Across all 8 annotated multi-tag dates (`106`, `114`, `119`, `078`, `090`, `091`, `100`, `133`), `S19A` anchors the exact same 5 tag pairs as `S01` (`119a/b`, `078a/c`, `090a/b`, `091a/b`, `133a/b`), all already spent ([paired descent](paired-descent.md), [surface pairs](surface-pairs.md), [paired stay](../failed/paired-stay.md)). Four additional [S06](../../SOURCES.md#s06-depth-and-posture) v2 sensor files on multi-tag dates (`sw15_061a`, `sw15_061c`, `sw15_090c`, `sw16_115a`) have zero annotated codas in both `S01` and `S19A`.
3. **Norway 2005, 2017, and 2019 ([S148M](../../SOURCES.md#s148m-norwegian-minute-records), [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags), [S300A](../../SOURCES.md#s300a-buzz-arrival-audit)) have zero coda annotations, 1-minute resolution, and spent dates.** Pure-stdlib decoding of all 26,165 `S148M` and 17,710 `S160W` minute rows confirms 5 and 11 overlapping tag pairs respectively (302 and 226 simultaneous `<= 10 m` overlap minutes on distinct-animal pairs), with **0 coda columns**, **1** shallow-overlap buzz minute in `S148M`, **0** shallow-overlap buzz minutes in `S160W`, and **0** shallow (`<= 10 m`) buzz trains in `S300A` (9,391 trains, 0 codas). All seven distinct-animal dates were previously scored for minute-level dive-start following in [T-373](dive-phase.md).
4. **All other multi-tag archives and 2024–2026 public repositories lack either simultaneous overlaps, social coda marks, continuous listener posture/depth, or public raw files.** No behavioral outcomes were fitted or scored; T01 remains open and the translation progress bar does not move.

[Frozen plan](../../experiments/paired-dive-audit/plan.md) · [Replay and commands](../../experiments/paired-dive-audit/README.md) · [Pinned SHA-256s](../../experiments/paired-dive-audit/inputs.sha256) · [Audit script](../../experiments/paired-dive-audit/audit.py) · [Zero-shared-code verifier](../../experiments/paired-dive-audit/check.py)

## Blinded nine-gate inventory summary

Passing the 16 opaque-key archive groups emitted by `audit.py` directly to `python3 -I tools/check_pair_inventory.py` gives:

- **Groups:** 16 · **Candidates:** **0**
- **Failing/unknown gate counts across the 16 groups:** `source_verified`: 16, `both_tempos`: 16, `prior_coverage`: 16, `clock_bounded`: 15, `motion_a`: 13, `motion_b`: 13, `followup_coverage`: 13, `fresh`: 5, `split_checked`: 1.

## Complete archive-by-archive audit (2026-12-22)

Every downloadable file was verified against its SHA-256 digest in [inputs.sha256](../../experiments/paired-dive-audit/inputs.sha256) (and canonical `S06` v2 manifest digest `769e16d8c193a5ab82d3004b9a880777e56e1402488bd10e760ad606040b0c6d`) before counting.

| Group ID | Archive and source IDs | Dates / region | Simultaneous pairs in public release | Shallow (`<= 10 m`) overlap / coverage | Acoustic cue availability | Failing `paired-data.md` gates (`no` / `unknown`) |
| --- | --- | --- | --- | --- | --- | --- |
| `grp_01_dom1416` | Dominica DTAGs ([S01](../../SOURCES.md#s01-dominica-dialogues), [S19A](../../SOURCES.md#s19a-retagged-deployment), [S06](../../SOURCES.md#s06-depth-and-posture) v2) | 2014–2016 (14 dates, 10 multi-tag in S06) | 5 anchored pairs (`119a/b`, `078a/c`, `090a/b`, `091a/b`, `133a/b`) in both S01 and S19A | Only 6 shallow level windows (1 fast, 5 slow), 0 departures, 0 matched dates ([PR #502](surface-pairs.md)) | 5-click codas present; 4 extra S06 tags (`061a/c`, `090c`, `115a`) have 0 annotated codas | `fresh`, `source_verified`, `clock_bounded`, `both_tempos`, `prior_coverage` |
| `grp_02_dom18arr` | Dominica vertical array ([S06](../../SOURCES.md#s06-depth-and-posture) v2 WAVs) | 2018-04-13 (30 WAVs) | 0 tag pairs (5-hydrophone cable array only; [T-1218](vertical-line.md)) | No animal-borne depth/pitch trace | Raw array WAVs (no paired tag motion) | `fresh`, `source_verified`, `both_tempos`, `motion_a`, `motion_b`, `prior_coverage`, `followup_coverage` |
| `grp_03_ceti2024` | DSWP + CETI 2024 foraging ([S590Z](../../SOURCES.md#s590z-dominica-feeding-buzzes), [S600Z](../../SOURCES.md#s600z-dominica-movement), [S601Z](../../SOURCES.md#s601z-dominica-movement), [S704C](../../SOURCES.md#s704c-ceti-coverage)) | 2014–2018 (34 dep.) & 2024 (13 units) | 0 cross-tag pairs (pseudonymous IDs, relative dive time only, no UTC clocks) | **0** rows `<= 10 m` or `<= 50 m` (min depth **323.50 m** DSWP; **414.72 m** CETI 2024) | Deep foraging buzzes only (`0` coda columns; raw audio/sensors excluded by `DATA_POLICY.md`) | `split_checked`, `source_verified`, `clock_bounded`, `both_tempos`, `motion_a`, `motion_b`, `prior_coverage`, `followup_coverage` |
| `grp_04_nor0517` | Norway 2005 & 2017 ([S148M](../../SOURCES.md#s148m-norwegian-minute-records), [S300A](../../SOURCES.md#s300a-buzz-arrival-audit)) | 2005-07-18, 2017-07-01, 2017-07-05 | 5 overlapping pairs (`199a/b/c`, `182a/b`, `186a/b`; 2 in S300A: `182a/b`, `186a/b`) | 302 both-shallow (`<= 10 m`) minute bins (229 `Baseline`); 1-min resolution | `0` codas; only `RC_prop`/`nBUZZ` (1 shallow-overlap buzz min in S148M; 0 shallow buzzes in S300A) | `fresh`, `source_verified`, `clock_bounded`, `both_tempos`, `prior_coverage` |
| `grp_05_nor2019` | Norway 2019 ([S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)) | 2019-08-29 to 2019-09-16 | 11 overlapping pairs (4 distinct spent pairs; 2 same-animal `248a/b`, `250a/b`; 3 sensor-failed `255d`; 3 distant `254a`) | 226 both-shallow (`<= 10 m`) minute bins on 4 distinct pairs (191 baseline); 1-min resolution | `0` codas, `0` RC columns, `0` shallow-overlap buzzes across all 11 pairs | `fresh`, `source_verified`, `clock_bounded`, `both_tempos`, `prior_coverage` |
| `grp_06_s429c` | Multi-site click catalogue ([S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) / [S300T](../../SOURCES.md#s300t-time-and-depth-at-clicks)) | 2002–2021 across 7 regions (118 tags) | 22 multi-tag same-day groups (`Azores` 3, `Delaware` 2, `Dominica` 9 incl. `sw18_140a/b`, `GoM` 5, `Kaikoura` 1, `Med` 2) | No continuous depth/pitch (depth `z` exists only at detected clicks) | Echolocation clicks only (`0` coda labels; [T-488](coda-clock.md) recovered 0/956 four-click codas) | `source_verified`, `clock_bounded`, `both_tempos`, `motion_a`, `motion_b`, `prior_coverage`, `followup_coverage` |
| `grp_07_azpang` | Azores PANGAEA ([S340A](../../SOURCES.md#s340a-azores-dive-segments)) | 2017–2020 (12 & 11 IDs) | **0** overlapping pairs (0/66 in `PANGAEA.964726`; 0/55 in `PANGAEA.968456`) | Disjoint dates; 30–300 s binned dive metrics only | Buzz counts per bin/dive only (`0` codas) | `source_verified`, `clock_bounded`, `both_tempos`, `motion_a`, `motion_b`, `prior_coverage`, `followup_coverage` |
| `grp_08_az2010` | Azores 2010 theses ([S300Z](../../SOURCES.md#s300z-azores-overlap-and-short-depth-bins), [S365O](../../SOURCES.md#s365o-azores-arrival-angles)) | 2010-08-10 (`pm10_222a/b`), 2010-08-16 (`pm10_228a/b`) | 2 simultaneous social pairs documented in PDF plots | Plotted profiles exist; raw pressure/pitch traces not publicly released | Social codas plotted in PDF figures; no public timestamped coda/audio files | `source_verified`, `clock_bounded`, `both_tempos`, `motion_a`, `motion_b`, `prior_coverage`, `followup_coverage` |
| `grp_09_azburs` | Azores OSF body-condition & glide ([S-PAIR-RECORDS](../../SOURCES.md#s-pair-records-deployment-inventories)) | 2021–2022 (`BUH2X`) | 4 same-day label pairs (`sw21_230a/b`, `232a/b`, `sw22_201a/b`, `234a/b`) | No time series (47 individual glide rows, 90 body-condition rows) | No acoustic records (`0` codas) | `source_verified`, `clock_bounded`, `both_tempos`, `motion_a`, `motion_b`, `prior_coverage`, `followup_coverage` |
| `grp_10_gom0203` | Gulf of Mexico SWSS ([S174G](../../SOURCES.md#s174g-gulf-trio), [S344L](../../SOURCES.md#s344l-three-tag-distances), [S344J](../../SOURCES.md#s344j-simultaneous-tags), [S1020D](../../SOURCES.md#s1020d-second-by-second-profile)) | 2002-08-27 (`239a/b`), 2002-09-11 (`254a/b/c`), 2003-06-14 (`165a/b`) | 3 overlapping encounters (738 min on `254b/c`, 987 min on `165a/b`); spent on click/buzz tests | Only PDF plots (`S174G`/`S344L`) & 1 Hz depth on `254c` alone (`S1020D`); airgun exposures | Creak symbols on PDF charts & click-at-depth in `S429C`; no public coda/pitch streams | `fresh`, `source_verified`, `clock_bounded`, `both_tempos`, `motion_a`, `motion_b`, `prior_coverage`, `followup_coverage` |
| `grp_11_del2003` | North Atlantic R/V Delaware ([S300C](../../SOURCES.md#s300c-which-tags-overlapped), [S300D](../../SOURCES.md#s300d-atlantic-archives-and-azores-tags)) | Jul 2003 (`197a/b`, `201a/b`, `202a/b`, `206a/c`) | 4 nominal overlapping pairs (~9 to ~154 min) in report PDF | Report raster figures only; WHOAS 1 Hz depth handles gated by human verification | No public coda/audio/pitch streams (only click-at-depth in `S429C`) | `source_verified`, `clock_bounded`, `both_tempos`, `motion_a`, `motion_b`, `prior_coverage`, `followup_coverage` |
| `grp_12_nz2013` | Kaikōura, New Zealand ([S-PAIR-RECORDS](../../SOURCES.md#s-pair-records-deployment-inventories), Guerra 2017 + `S429C`) | 2013-03-02 (`pm13_061a/b`) | 1 overlapping pair (~363 min nominal; [T-39](paired-records.md)) | No public continuous surface depth or pitch | Foraging males; click-at-depth in `S429C` only (`0` codas) | `source_verified`, `clock_bounded`, `both_tempos`, `motion_a`, `motion_b`, `prior_coverage`, `followup_coverage` |
| `grp_13_ak2007` | Alaska SEASWAP ([S1230A](../../SOURCES.md#s1230a-alaska-tag-overlaps)) | 2007-07-18 & 2007-07-20 | 7 overlapping intervals (65–1,126 nominal min) in dissertation PDF | PDF dive plots only (1 Hz probes, depredating males near fishing vessels) | Creak rates in PDF only; no public tag files, codas, or paired clocks | `source_verified`, `clock_bounded`, `both_tempos`, `motion_a`, `motion_b`, `prior_coverage`, `followup_coverage` |
| `grp_14_jp1314` | Nemuro Strait ([S1230J](../../SOURCES.md#s1230j-nemuro-tag-schedule)) | 2013-07-23, 2013-07-27, 2014-07-16 | **0** overlapping pairs (3 separate dates) | Single-tag deployments only | No simultaneous listener | `source_verified`, `clock_bounded`, `both_tempos`, `motion_a`, `motion_b`, `prior_coverage`, `followup_coverage` |
| `grp_15_va2025` | Virginia VACAPES ([S300E](../../SOURCES.md#s300e-virginia-pair)) | 2025 (`pm25_127a` / `HDRVAPm155`) | 1 reported pair in annual report PDF | No public tag files; missing depth calibration on one device | Report summary only; no public coda or sensor streams | `source_verified`, `clock_bounded`, `both_tempos`, `motion_a`, `motion_b`, `prior_coverage`, `followup_coverage` |
| `grp_16_vidarr` | Video & passive/towed arrays (Mauritius [S147M](../../SOURCES.md#s147m-mauritius)/[S130](../../SOURCES.md#s130-mauritius-sparring)/[S-MAU-APP](../../SOURCES.md#s-mau-app-adult-codas-and-approaches-in-mauritius), Bahamas [S185B](../../SOURCES.md#s185b-bahamas-tracks), ADEON [SAON](../../SOURCES.md#saon-adeon-onsets), CETI Avatars [S987A](../../SOURCES.md#s987a-dominica-bearings-and-fluke-positions)) | 2002–2024 | Multi-whale audio/video or hydrophone bearings | No animal-borne depth/pitch tags on listener B (loss of visibility cannot establish a 30 m dive) | Codas in Mauritius video; echolocation clicks in arrays; no paired listener movement tag | `source_verified`, `clock_bounded`, `both_tempos`, `motion_a`, `motion_b`, `prior_coverage`, `followup_coverage` |

## Quantitative details from pinned files

### 1. Dominica `S19A` vs `S01` cross-tag coda linking

Using the exact modal 4-gap rule (`|gap_a - gap_b| < 2 ms` on ICIs 1–4, unique modal 1 s offset bin with `>= 5` matches) across all 8 annotated multi-tag dates (`106`, `114`, `119`, `078`, `090`, `091`, `100`, `133`) confirms that `S19A` (3,933 rows, 23 tags) adds zero new anchored tag pairs beyond `S01` (3,840 rows, 22 tags):

| Tag pair | S01 `>= 5`-click rows (a / b) | S01 modal offset (s) / links | S19A `>= 5`-click rows (a / b) | S19A modal offset (s) / links | Anchored (`>= 5`, unique)? |
| --- | ---: | ---: | ---: | ---: | :---: |
| `106a-106b` | 79 / 43 | — / 0 | 77 / 42 | — / 0 | no |
| `114a-114b` | 0 / 50 | — / 0 | 0 / 50 | — / 0 | no |
| `119a-119b` | 93 / 92 | −1,870 / 74 | 93 / 91 | −1,870 / 73 | yes (spent) |
| `078a-078b` | 182 / 10 | — / 0 | 179 / 9 | — / 0 | no |
| `078a-078c` | 182 / 59 | −2,467 / 11 | 179 / 58 | −2,467 / 10 | yes (spent) |
| `078b-078c` | 10 / 59 | −1,243 / 4 | 9 / 58 | −1,243 / 4 | no (`< 5`) |
| `090a-090b` | 332 / 294 | −1,450 / 188 | 332 / 293 | −1,450 / 183 | yes (spent) |
| `091a-091b` | 118 / 130 | −2,000 / 60 | 118 / 128 | −2,000 / 60 | yes (spent, all deep) |
| `100a-100b` | 47 / 172 | −10,047 / 1 (tied) | 47 / 172 | −10,047 / 1 (tied) | no (tied at 1) |
| `133a-133b` | 52 / 157 | −7,556 / 9 | 52 / 157 | −109 / 9 | yes (spent, all deep/slow, blank `Focal` on `133b`) |

Four additional `S06` v2 sensor files on multi-tag dates (`sw15_061a`, `sw15_061c`, `sw15_090c`, `sw16_115a`) have zero annotated codas in both `S01` and `S19A`, preventing coda-based clock alignment or arrival checks without raw audio.

### 2. Norway `S148M` & `S160W` simultaneous shallow (`<= 10 m`) overlaps

Pure-stdlib XDR decoding of `mtab` across `S148M` (26,165 rows, 28 tags) and `S160W` (17,710 rows, 17 tags) verifies continuous 60 s grids on every tag and measures simultaneous shallow (`depth_first <= 10 m`) overlap minutes by nearest overlapping minute:

| Archive | Tag pair | Overlap (min) | Both `<= 10 m` (min) | Both `<= 10 m` baseline | Shallow buzz min | Shallow RC min | Classification |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| S148M | `sw05_199a` × `sw05_199b` | 799.00 | 55 | 55 | 1 | 12 | spent distinct pair |
| S148M | `sw05_199a` × `sw05_199c` | 772.00 | 85 | 85 | 0 | 10 | spent distinct pair |
| S148M | `sw05_199b` × `sw05_199c` | 665.05 | 74 | 74 | 0 | 2 | spent distinct pair |
| S148M | `sw17_182a` × `sw17_182b` | 742.69 | 68 | 9 | 0 | 13 | spent distinct pair |
| S148M | `sw17_186a` × `sw17_186b` | 723.88 | 20 | 6 | 0 | 4 | spent distinct pair |
| S160W | `sw19_241a` × `sw19_241b` | 1,254.00 | 190 | 163 | 0 | — | spent distinct pair |
| S160W | `sw19_244a` × `sw19_245a` | 632.10 | 8 | 0 | 0 | — | spent distinct pair |
| S160W | `sw19_248a` × `sw19_248b` | 563.00 | 99 | 0 | 0 | — | same animal (`S164F`) |
| S160W | `sw19_250a` × `sw19_250b` | 1,145.41 | 227 | 0 | 0 | — | same animal (`S164F`) |
| S160W | `sw19_254a` × `sw19_255b` | 418.28 | 2 | 2 | 0 | — | distant experiment (`254a`) |
| S160W | `sw19_254a` × `sw19_255c` | 366.00 | 0 | 0 | 0 | — | distant experiment (`254a`) |
| S160W | `sw19_254a` × `sw19_255d` | 260.00 | 4 | 0 | 0 | — | depth sensor failure (`255d`) |
| S160W | `sw19_255b` × `sw19_255c` | 492.00 | 0 | 0 | 0 | — | spent distinct pair |
| S160W | `sw19_255b` × `sw19_255d` | 260.00 | 5 | 5 | 0 | — | depth sensor failure (`255d`) |
| S160W | `sw19_255c` × `sw19_255d` | 260.00 | 14 | 12 | 0 | — | depth sensor failure (`255d`) |
| S160W | `sw19_259a` × `sw19_259b` | 299.60 | 28 | 28 | 0 | — | spent distinct pair |

Neither table contains coda annotations, sub-minute timestamps, or cross-tag acoustic arrival verification.

### 3. Live public catalog snapshot (2026-12-22)

Live API checks on 2026-12-22 across Zenodo (`type=dataset`, 6 hits), Dryad (`"sperm whale"`, 32 hits), DataCite 2024–2026 (`resource-type-id=dataset`, 25 hits), OSF `9T6QU` (Dabkowski & Beguš 2025 coda vowel tables `codasp.csv`/`codamd.csv`, reusing Dominica 2014–2016) and `BUH2X` (Burslem et al. 2025), and Figshare collection `8383586` (Beguš et al. 2026) returned **zero** new public paired-tag coda-and-movement releases. Public catalog searches cannot prove that unindexed or private datasets do not exist.

## Independent verification

An independent zero-shared-code script ([check.py](../../experiments/paired-dive-audit/check.py)) re-verifies all 17 SHA-256 digests from [inputs.sha256](../../experiments/paired-dive-audit/inputs.sha256), re-decodes both RData files with an independent recursive XDR decoder, re-runs Dominica 4-gap matching in exact `Decimal` arithmetic, re-scans all Norway overlaps via linear sweep, re-checks `S600Z`, `S300A`, `S429C`, and `S340A`, and executes `tools/check_pair_inventory.py` directly on the emitted blinded CSV. Every hash, count, overlap duration, shallow-overlap total, modal link count, and inventory summary agrees 100%.

## Highest-leverage data targets to unlock T01

Because **zero** public archives currently clear the [paired-data.md](paired-data.md) gate, unlocking Stage 4 (Listener) for T01 requires steward collaboration using the unsent blinded inventory protocol in [paired-data.md](paired-data.md#draft-request-to-a-data-steward-unsent). Ranked by structural fit:

1. **Azores 2010 social pairs `pm10_222a/b` and `pm10_228a/b` ([S300Z](../../SOURCES.md#s300z-azores-overlap-and-short-depth-bins)/[S365O](../../SOURCES.md#s365o-azores-arrival-angles)):** Confirmed simultaneous DTAGs on social whales with both codas and continuous depth on two fresh dates; raw sensor traces, clock bounds, and coda timestamp tables are not yet public.
2. **Project CETI 2024+ multi-tag deployments ([S147C](../../SOURCES.md#s147c-logger)/[S600Z](../../SOURCES.md#s600z-dominica-movement)):** Synchronized multi-sensor tags with 25 Hz kinematics and audio; public releases so far contain only deep foraging buzz summaries (`>= 414.72 m`) without codas or absolute clocks.
3. **Dominica 2018 pair `sw18_140a/b` ([S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)/[S04](../../SOURCES.md#s04-may-recordings)/[T-749](two-tag-labels.md)):** Public coda worksheets and audio clips exist on `2018-05-20`, but calibrated paired pressure/pitch traces and verified source localization are missing.
