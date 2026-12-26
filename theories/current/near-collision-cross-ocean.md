# Cross-ocean replication and place/unit/contamination audit of same-date near-collisions (T-2020)

NEW · @lebedevilya with Antigravity · 2026-12-25 (post-hoc duplicate & distance-profile audit added after scoring, 2026-12-26)

**Verdict:** `REPLICATED_WITH_RESIDUAL` under the frozen rule (2/3 corpora replicate at `BASE`: `S782M` = True, `S01` = True, `S03` = False), **but post-hoc duplicate auditing shows the `p <= 0.01` residual under finest conditioning stands on `S01` (2005–2012) alone:** once the 19 exact-duplicate Balearic rows in `S782M` count once (`equal_rows_once`, added after scoring), `S782M_PLUS_LOC_UNIT` drops to +0.549 pp (`p = 0.019 > 0.01`, and +0.336 pp, `p = 0.092` at `<= 0.25 ms` dedup), leaving **no robust `S782M` residual at `p <= 0.01`**; meanwhile `S01_PLUS_UNIT_IDN` remains significant under both exact-row (+0.361 pp, `p = 0.001`) and `<= 0.25 ms` (+0.330 pp, `p = 0.002`) deduplication.

## Question

Does the same-date `<= 2 ms` coda near-collision excess reported in [T-2020](s02-collision.md) ([#2020](https://github.com/DenisSergeevitch/whales2human/pull/2020)) on S02 Pacific codas replicate across three independent ocean-basin coda catalogues — Mediterranean [S782M](../../SOURCES.md#s782m-mediterranean-dialects), Eastern Caribbean [S01](../../SOURCES.md#s01-dominica-dialogues), and Galápagos 2023 [S03](../../SOURCES.md#s03-galapagos-codas) — and how much of the excess is accounted for by location (`loc`), social unit (`socunit` / `Unit`), individual identity (`IDN`), or contamination (`codacontam`)?

As in T-2020, a near-collision means every corresponding inter-click interval (ICI) differs by at most 0.002 s inclusive. It is a catalogue collision audit and does not establish that either row is a copy, false mark, or annotation error.

## Pre-registered protocol and inputs

The selection rules, panel keys, 999 panel-wise date-label permutations (fixed seed `20261225`), exact permutation expectation, leave-one-date-out bounds, and verdict rule were frozen in [plan.md](../../experiments/near-collision-cross-ocean/plan.md) at standalone commit `ab9c49189` (`ab9c4918989fdfcffd43692aea30d887cb82c60f`) before any scoring code was written or executed. All three CSVs were verified against pinned SHA-256 digests and kept outside Git:

| Source | File | Pinned SHA-256 | Total rows | Admitted | Excluded | Max ICI decimal places (admitted) |
| --- | --- | --- | ---: | ---: | --- | --- |
| [S782M](../../SOURCES.md#s782m-mediterranean-dialects) | `data_MedSpermWhales_AnalysedCodas.csv` | `67148f6eed6d8373…` | 5,291 | 5,286 | `{'ici': 5}` | 2 dp: 2, 3 dp: 1,240, 5 dp: 46, 6 dp: 847, 7 dp: 2,828, 8 dp: 33, 9 dp: 290 |
| [S01](../../SOURCES.md#s01-dominica-dialogues) | `DominicaCodas.csv` | `53dd44fbfb0040da…` | 8,719 | 6,766 | `{'date': 1922, 'ici': 19, 'nclicks': 12}` | 2 dp: 1, 3 dp: 2,118, 4 dp: 2,798, 6 dp: 45, 7 dp: 1,804 |
| [S03](../../SOURCES.md#s03-galapagos-codas) | `codasp.galapagos.20260423.csv` | `7836c5e6c051927f…` | 687 | 652 | `{'ici': 7, 'nclicks': 28}` | 7 dp: 9, 8 dp: 402, 9 dp: 241 |

## Primary pre-registered results

| Specification | Retained rows | Panels | Dates | Near / Eligible pairs | Observed | Exact null | Excess | One-sided `p` | LODO excess range (pp) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `S782M_BASE` | 3,762 | 312 | 88 | 114 / 3,137 | 3.634% | 2.363% | +1.271 pp | `0.001` | [+1.016, +1.428] |
| `S782M_PLUS_LOC` | 3,560 | 316 | 87 | 110 / 3,104 | 3.544% | 2.413% | +1.130 pp | `0.001` | [+0.909, +1.332] |
| `S782M_PLUS_LOC_UNIT` | 2,715 | 274 | 76 | 98 / 2,706 | 3.622% | 2.719% | +0.902 pp | `0.002` | [+0.695, +1.208] |
| `S782M_CLEAN_BASE` | 3,538 | 293 | 87 | 112 / 2,983 | 3.755% | 2.533% | +1.221 pp | `0.001` | [+0.979, +1.388] |
| `S782M_CLEAN_PLUS_LOC` | 3,355 | 296 | 86 | 108 / 2,952 | 3.659% | 2.566% | +1.093 pp | `0.001` | [+0.856, +1.294] |
| `S782M_CLEAN_PLUS_LOC_UNIT` | 2,569 | 260 | 74 | 97 / 2,568 | 3.777% | 2.919% | +0.858 pp | `0.002` | [+0.661, +1.188] |
| `S782M_CONTAM_BASE` | 24 | 6 | 7 | 1 / 7 | 14.286% | 8.163% | +6.122 pp | `0.482` | [-3.968, +9.921] |
| `S01_BASE` | 5,516 | 307 | 86 | 108 / 12,876 | 0.839% | 0.327% | +0.511 pp | `0.001` | [+0.448, +0.684] |
| `S01_PLUS_UNIT` | 3,998 | 454 | 85 | 100 / 9,779 | 1.023% | 0.685% | +0.338 pp | `0.001` | [+0.298, +0.476] |
| `S01_PLUS_UNIT_IDN` | 2,957 | 415 | 82 | 80 / 6,095 | 1.313% | 0.940% | +0.372 pp | `0.001` | [+0.318, +0.461] |
| `S03_BASE` | 204 | 42 | 21 | 4 / 112 | 3.571% | 1.689% | +1.882 pp | `0.034` | [+1.026, +2.342] |

### Key findings from the primary specifications

1. **Cross-ocean replication at `BASE` (2/3 pass the pre-registered `p <= 0.01` & LODO `> 0` gate, with `S782M` strongly inflated by exact Balearic duplicates):** Under the frozen rules, `S782M_BASE` gives 114/3,137 (3.634% vs 2.363% exact null, **+1.271 pp**, `p = 0.001`, LODO `[+1.016, +1.428]` pp; top date `2007-08-03` holds 14.0% of hits), and `S782M_PLUS_LOC_UNIT` gives +0.902 pp (`p = 0.002`). However, post-hoc duplicate auditing (added after scoring, below) shows that `S782M` contains **19 exact-duplicate Balearic rows** — codas 121–134 repeated as 135–148 on `2004-07-31` (previously noted in [T-44](../../discoveries/balearic-pace.md) / [#44](https://github.com/DenisSergeevitch/whales2human/pull/44) and audited in [T-2244](../../experiments/discovery-numbers/README.md) / [#2244](https://github.com/DenisSergeevitch/whales2human/pull/2244)), plus 5 other exact-interval Balearic pairs (269/278, 270/279 on `2004-08-01`; 947/1030, 953/1034, 1006/1035 on `2005-07-19`) — and 7 additional `<= 0.15 ms` pairs. Once those 19 exact-duplicate rows count once, `S782M_PLUS_LOC_UNIT` drops to +0.549 pp (`p = 0.019 > 0.01`, and +0.336 pp, `p = 0.092` at `<= 0.25 ms` dedup), so `S782M` has **no robust residual at `p <= 0.01`**, and the `p <= 0.01` residual stands on `S01` (2005–2012) alone. `S01_BASE` replicates cleanly (108/12,876, 0.839% vs 0.327%, **+0.511 pp**, `p = 0.001`, LODO `[+0.448, +0.684]` pp; top date `2010-02-03` holds 13.9% of hits). `S03_BASE` (high-precision 7–9 decimal places, small sample of 112 pairs across 21 dates) is positive in the same direction (4/112, 3.571% vs 1.689%, **+1.882 pp**, LODO `[+1.026, +2.342]` pp), but `p = 0.034` does not clear the pre-registered `p <= 0.01` threshold.
2. **Contamination (`clean` vs `contam`) in `S782M` does not drive the excess:** Restricting `S782M` to `codacontam == "clean"` (4,878 rows) leaves the raw excess virtually unchanged: `S782M_CLEAN_BASE` gives **+1.221 pp** (`p = 0.001`) and `S782M_CLEAN_PLUS_LOC_UNIT` gives **+0.858 pp** (`p = 0.002`). The `contam` subset (`S782M_CONTAM_BASE`, 408 admitted rows) yields only 1/7 pairs (`p = 0.482`).

## Matched-sample place, social-unit, and identity audits

To separate panel-key conditioning from row-attrition effects, each finer panel's retained rows were merged back into the coarser key(s) on the exact same row set:

| Matched audit | Fine spec excess (`p`) | Merged intermediate (`p`) | Merged `BASE` (`p`) | Attenuation vs `BASE` | Same pair set? |
| --- | --- | --- | --- | ---: | --- |
| `S782M_MATCHED_LOC` (3,560 rows) | +1.130 pp (`0.001`) | — | +1.133 pp (`0.001`) | 0.2% | False |
| `S782M_MATCHED_LOC_UNIT` (2,715 rows) | +0.902 pp (`0.002`) | `LOC`: +1.139 pp (`0.001`) | +1.139 pp (`0.001`) | 20.7% | False |
| `S782M_HEL_UNIT` (`HEL` only, 542 rows) | +0.124 pp (`0.454`) | — | +0.891 pp (`0.157`) | **86.1%** | False |
| `S01_MATCHED_UNIT` (3,998 rows) | +0.338 pp (`0.001`) | — | +0.607 pp (`0.001`) | **44.3%** | False |
| `S01_MATCHED_UNIT_IDN` (2,957 rows) | +0.372 pp (`0.001`) | `UNIT`: +0.400 pp (`0.001`) | +0.758 pp (`0.001`) | **50.9%** | False |
| `S01_KNOWN_IDN` (`IDN != "0"`, 827 rows) | +0.827 pp (`0.011`) | `UNIT`: +0.756 pp (`0.010`) | +0.945 pp (`0.001`) | 12.5% | False |

### What the place/unit/identity decomposition shows

- **In `S782M`, `loc` (`BAL` vs `HEL`) barely shifts the raw excess** (+1.133 pp -> +1.130 pp, 0.2% attenuation), because `codatype` already separates most Balearic and Hellenic panels. Within `HEL` (`S782M_HEL_UNIT`, 57/837 pairs), conditioning on `socunit` cuts the matched-row excess by **86.1%** (from +0.891 pp to +0.124 pp, `p = 0.454`, LODO `[-0.421, +1.086]` pp), mirroring T-2020's five-sixths attenuation in `S02`. Crucially, the apparent pooled `S782M_PLUS_LOC_UNIT` residual (+0.902 pp, `p = 0.002`) is **not** simply an artefact of unlabelled Balearic social units: **all 19 exact-duplicate rows in `S782M` are Balearic (`BAL`)**, and once they are counted once (see post-hoc duplicate audit below), `S782M_PLUS_LOC_UNIT` falls below the `p <= 0.01` gate (+0.549 pp, `p = 0.019`; and +0.336 pp, `p = 0.092` at `<= 0.25 ms` dedup).
- **In `S01`, conditioning on `Unit` and `IDN` cuts the matched-row excess roughly in half, and a robust within-unit and within-whale residual survives both conditioning and deduplication:** adding `Unit` cuts the matched-row excess by **44.3%** (+0.607 pp -> +0.338 pp, `p = 0.001`), and adding `Unit + IDN` cuts it by **50.9%** (+0.758 pp -> +0.372 pp, `p = 0.001`, LODO `[+0.318, +0.461]` pp). Even restricted exclusively to identified individuals (`IDN != "0"`, `S01_KNOWN_IDN`), same-date same-whale codas show 20/1022 near-collisions (1.957% vs 1.130%, **+0.827 pp**, `p = 0.011`, LODO `[+0.533, +1.054]` pp).

## Post-hoc duplicate and distance-profile audits (added after scoring)

In response to scientific review, we audited exact and near-zero same-date duplicates and measured the multi-threshold `L_infinity` distance profile without the 10 ms duration bin (all stored under `"posthoc"` in [results.json](../../experiments/near-collision-cross-ocean/results.json) and independently verified by `check.py`; frozen primary counts above are unchanged):

- **Exact & `<= 0.15 ms` duplicate inventory in `S782M`:** `S782M` contains **19 exact-duplicate rows**, all in `BAL` (`2004-07-31`: 14 rows, codas 121–134 repeated as 135–148, previously documented in [T-44](../../discoveries/balearic-pace.md) / [T-2244](../../experiments/discovery-numbers/README.md); `2004-08-01`: 2 rows, codas 269/278 and 270/279; `2005-07-19`: 3 rows, codas 947/1030, 953/1034, and 1006/1035), plus **7 non-zero `<= 0.15 ms` pairs** (including `3087–3089` / `3090–3092` and `3093/3095` on `2021-06-08` in `BAL`, `2971/2976` on `2019-05-15` in `BAL`, and `6100/6101`, `5869/5917` in `HEL`; no additional pairs fall between `0.15` and `0.25 ms`).

### Post-hoc deduplication audit (added after scoring, 999 permutations)

Deduplicating within each `(date, panel_key)` in file order so exact-equal rows (`equal_rows_once`) or `<= 0.25 ms` rows (`within_0.25ms_once`) count once removes the `p <= 0.01` residual in `S782M_PLUS_LOC_UNIT` while leaving `S01_PLUS_UNIT_IDN` significant:

| Specification | Dedup rule | Rows removed | Retained rows | Near / Eligible pairs | Observed | Exact null | Excess | One-sided `p` | LODO excess range (pp) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `S782M_BASE` | `equal_rows_once` | 19 | 3,724 | 99 / 3,113 | 3.180% | 2.307% | +0.873 pp | `0.002` | [+0.637, +1.003] |
| `S782M_PLUS_LOC` | `equal_rows_once` | 19 | 3,533 | 98 / 3,083 | 3.179% | 2.354% | +0.824 pp | `0.001` | [+0.583, +0.984] |
| `S782M_PLUS_LOC_UNIT` | `equal_rows_once` | 19 | 2,688 | 86 / 2,685 | 3.203% | 2.654% | +0.549 pp | `0.019` | [+0.416, +0.832] |
| `S01_BASE` | `equal_rows_once` | 2 | 5,514 | 106 / 12,870 | 0.824% | 0.327% | +0.497 pp | `0.001` | [+0.432, +0.664] |
| `S01_PLUS_UNIT_IDN` | `equal_rows_once` | 1 | 2,954 | 79 / 6,094 | 1.296% | 0.935% | +0.361 pp | `0.001` | [+0.306, +0.448] |
| `S782M_BASE` | `within_0.25ms_once` | 26 | 3,715 | 91 / 3,086 | 2.949% | 2.287% | +0.662 pp | `0.007` | [+0.411, +0.785] |
| `S782M_PLUS_LOC` | `within_0.25ms_once` | 26 | 3,524 | 90 / 3,056 | 2.945% | 2.334% | +0.611 pp | `0.020` | [+0.353, +0.764] |
| `S782M_PLUS_LOC_UNIT` | `within_0.25ms_once` | 26 | 2,682 | 79 / 2,659 | 2.971% | 2.635% | +0.336 pp | `0.092` | [+0.195, +0.605] |
| `S01_BASE` | `within_0.25ms_once` | 7 | 5,509 | 99 / 12,832 | 0.772% | 0.323% | +0.448 pp | `0.001` | [+0.380, +0.607] |
| `S01_PLUS_UNIT_IDN` | `within_0.25ms_once` | 3 | 2,953 | 76 / 6,085 | 1.249% | 0.919% | +0.330 pp | `0.002` | [+0.289, +0.410] |

### Post-hoc multi-threshold distance profile without 10 ms duration bin (added after scoring)

Comparing observed same-date pair counts against exact panel-wise permutation expectations across `0.25, 1, 2, 4, 8, 16, 24 ms` (without the 10 ms duration bin) separates duplicate spikes from smooth same-day timing similarity. `S782M` exhibits a sharp zero-distance duplicate spike (`14.50x` at `<= 0.25 ms` for `form+clicks`, `5.88x` for `+loc+unit`) followed by a flat plateau (`1.33x`–`1.62x`) from `2` to `24 ms`, whereas `S01` (2005–2012) rises smoothly toward small differences (`+unit+idn`: `1.09x` at `24 ms` -> `1.21x` at `8 ms` -> `1.41x` at `2 ms` -> `1.70x` at `1 ms` -> `2.68x` at `0.25 ms`):

| Panel definition (no 10 ms duration bin) | Eligible pairs | `<= 0.25 ms` | `<= 1 ms` | `<= 2 ms` | `<= 4 ms` | `<= 8 ms` | `<= 16 ms` | `<= 24 ms` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `S782M` (`codatype + nclicks`) | 63,797 | 14.50x (26) | 4.26x (50) | 2.01x (143) | 1.62x (664) | 1.49x (2,522) | 1.46x (8,042) | 1.40x (14,925) |
| `S782M` (`+ loc + socunit`) | 59,547 | 5.88x (26) | 2.60x (49) | 1.58x (129) | 1.38x (598) | 1.38x (2,248) | 1.39x (7,307) | 1.33x (13,732) |
| `S01` 2005–2012 (`Clan + CodaType + nClicks`) | 398,525 | 13.04x (7) | 3.60x (38) | 2.71x (141) | 2.19x (852) | 1.76x (5,399) | 1.46x (26,230) | 1.38x (56,544) |
| `S01` 2005–2012 (`+ Unit + IDN`) | 219,296 | 2.68x (3) | 1.70x (29) | 1.41x (115) | 1.32x (718) | 1.21x (4,293) | 1.12x (18,980) | 1.09x (38,471) |

*Cell format: `observed / exact_expected` ratio (`observed` same-date pairs).*

## Post-hoc date-format sensitivity on `S01` (discovered after scoring)

During post-scoring exclusion inspection, we discovered that `DominicaCodas.csv` encodes 2005–2012 dates as `DD/MM/YYYY` (slashes) but 2014–2016 dates as `DD-MM-YYYY` (hyphens, 13 dates, 1,922 rows). Under the frozen `plan.md` slash-only rule, those 1,922 rows were excluded as `"date"`. Rather than altering the frozen primary counts, we report the all-dates reading (`DD/MM/YYYY` and `DD-MM-YYYY`, 8,670 admitted rows, excluded `{'ici': 34, 'nclicks': 15}`) alongside the primary results; the conclusion is unchanged and even stronger:

| Post-hoc `S01` sensitivity | Retained rows | Panels | Dates | Near / Eligible pairs | Observed | Exact null | Excess | One-sided `p` | LODO excess range (pp) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `S01_ALL_DATES_BASE` | 7,280 | 358 | 95 | 492 / 22,150 | 2.221% | 0.478% | +1.743 pp | `0.001` | [+1.334, +2.208] |
| `S01_ALL_DATES_PLUS_UNIT` | 5,729 | 583 | 93 | 262 / 18,052 | 1.451% | 0.925% | +0.526 pp | `0.001` | [+0.351, +0.680] |
| `S01_ALL_DATES_PLUS_UNIT_IDN` | 4,271 | 577 | 91 | 122 / 9,574 | 1.274% | 0.884% | +0.390 pp | `0.001` | [+0.356, +0.444] |

## Limits and next test

- **No audio or annotation-provenance ground truth:** Even within a single identified whale (`S01_KNOWN_IDN`), a `<= 2 ms` same-date excess cannot distinguish genuine short-term rhythmic repetition (a whale repeating its own timing closely within one bout) from double-marked codas or rounding-grid clustering.
- **Balearic duplicates and missing unit labels in `S782M`:** All 19 exact-duplicate rows in `S782M` are in `BAL`, and `socunit` is only recorded in `HEL`. Once exact duplicates are counted once, `S782M_PLUS_LOC_UNIT` no longer clears `p <= 0.01`, so `S782M` provides no independent residual beyond social-unit structure and duplicate rows.
- **Precision and power in `S03`:** `S03` has 7–9 decimal places (avoiding 1 ms grid coarsening) and shows a positive excess (+1.882 pp, `p = 0.034`), but with only 112 eligible pairs it is underpowered at `alpha = 0.01`.
- **Next test:** Audit same-date, same-whale (`S01_KNOWN_IDN` and `S19A` DTAG) `<= 2 ms` near-collision pairs against coda onset timestamps (`TsTo`) and audio clips to separate same-timestamp double annotations (`dt < 2 s`) from distinct repeated performances separated in time (`dt >= 5 s`).

## Reproduction

Frozen plan: [plan.md](../../experiments/near-collision-cross-ocean/plan.md) (commit `ab9c49189`). Scoring script: [score.py](../../experiments/near-collision-cross-ocean/score.py). Independent verifier (zero imports from `score.py`, exact picosecond integer grid, brute-force pairwise scan): [check.py](../../experiments/near-collision-cross-ocean/check.py) (`CHECK PASS`). Derived results: [results.json](../../experiments/near-collision-cross-ocean/results.json). Report generator: [make_report.py](../../experiments/near-collision-cross-ocean/make_report.py). Commands: [experiments/README.md](../../experiments/README.md#cross-ocean-replication-of-t-2020-same-date-near-collisions).
