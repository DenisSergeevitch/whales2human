# Cross-ocean replication and place/unit/contamination audit of same-date near-collisions (T-2020)

## Question and closest work

Does the same-date `<= 2 ms` coda near-collision excess reported in [T-2020](../../theories/current/s02-collision.md) ([plan](../s02-duplicate-collision-plan.md), [#2020](https://github.com/DenisSergeevitch/whales2human/pull/2020)) on S02 Pacific codas replicate across three independent ocean-basin coda catalogues (Mediterranean `S782M`, Dominica `S01`, and Galápagos `S03`), and how much of any same-date excess is explained by recording location, social unit, individual identity, or contamination flags?

In T-2020, conditioning S02 on `(clan_name, coda_type, nclicks, 0.01s duration_bin)` yielded an observed same-date near-collision rate of 5.667% vs 3.554% under panel-wise date-label permutation (+2.114 pp, `p = 0.0001`). A post-hoc sensitivity adding `loc` to the panel key reduced the matched-sample excess by about five-sixths, from 1.347 pp to 0.224 pp (`p = 0.0002`), leaving a small residual. Closest prior work also includes [T-1844](../../tools/corpus-hygiene.md) (first-retained 2 ms duplicate screen) and [T-1662](../../experiments/table-overlap.md) (cross-table overlap).

Strongest competing explanations for same-date near-collision excess:
1. **Place, social-unit, and individual composition confounding**: codas recorded on the same date come from the same region (`loc`), social unit (`socunit` / `Unit`), or individual whale (`IDN`), whose characteristic interval timing clusters within `<= 2 ms` even without copying or annotation error.
2. **Rounding/printing precision and contamination**: 3-decimal-place (1 ms) rounding in `S782M` and `S01` makes a `<= 2 ms` tolerance span only ~2 rounding steps, whereas `S03` prints 7–8 decimal places; in `S782M`, rows flagged `codacontam == "contam"` may inflate or alter collision rates relative to `clean` rows.
3. **Genuine short-term acoustic repetition or vocal convergence** within an encounter, which cannot be separated from duplicate annotation without independent audio-level provenance.

A near-collision means every corresponding ICI differs by at most 0.002 s inclusive. It does not prove that either row is a duplicate or annotation error.

## Data, checksums, independence, and rights

All three external inputs remain outside Git; only derived counts and summary JSON are published. Neither script nor report may contain local filesystem paths.

| Source ID | Filename | Pinned SHA-256 | Ledger & terms |
| --- | --- | --- | --- |
| `S782M` | `data_MedSpermWhales_AnalysedCodas.csv` | `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71` | [S782M Mediterranean dialects](../../SOURCES.md#s782m-mediterranean-dialects) (Hersh et al. 2026; OSF CC BY-SA 4.0) |
| `S01` | `DominicaCodas.csv` | `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45` | [S01 Dominica dialogues](../../SOURCES.md#s01-dominica-dialogues) (Gero & DSWP / Sharma et al. 2024; no standalone dataset license, link only) |
| `S03` | `codasp.galapagos.20260423.csv` | `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d` | [S03 Galapagos codas](../../SOURCES.md#s03-galapagos-codas) (Beguš 2026; no standalone dataset license, link only) |

**Independence:** These three catalogues come from different basins and/or field seasons than S02 Pacific v2 (Mediterranean 2003–2018, Dominica 2005–2016, Galápagos 2023). Per [SOURCES.md](../../SOURCES.md#s01-dominica-dialogues), `DominicaCodas.csv` is capped at 10 clicks (`ICI1..ICI9`) and its 2005–2010 rows are not in time order; neither affects unordered same-date pair counts over 3–10 click codas. No scoring code was written or executed before this plan was frozen. Only column headers, date formats, and categorical value inventories were checked to specify exact parsing rules.

## Frozen row admission and parsing rules

Read each CSV as UTF-8 (`utf-8-sig`), parsing all fields as text and preserving original row order. Define `BAD_LABELS = {"", "na", "#n/a", "noise", "-noise"}` (case-insensitive after `.strip()`).

1. **Date normalization to ISO `YYYY-MM-DD`** (exclusion reason `"date"`):
   - `S782M`: parse trimmed `date` as `M/D/YYYY` (exact calendar date); verify `year`, `month`, `day` integer fields match when present.
   - `S01`: parse trimmed `Date` as `DD/MM/YYYY` (exact calendar date).
   - `S03`: parse trimmed `date` as `YYYYMMDD` (8 digits, exact calendar date).
2. **Required categorical labels** (exclusion reason `"labels"`):
   - `S782M`: trimmed `codatype` must not be in `BAD_LABELS`. For `S782M_PLUS_LOC` and `S782M_PLUS_LOC_UNIT`, trimmed `loc` must not be in `BAD_LABELS`. For `S782M_PLUS_LOC_UNIT`, trimmed `socunit` is included verbatim (empty string `""` is retained as `""` for `BAL` rows where `socunit` is unrecorded, so `S782M_PLUS_LOC_UNIT` nests cleanly inside `S782M_PLUS_LOC`; an additional `HEL`-only comparison restricts to rows with non-empty `socunit` not in `BAD_LABELS`). For the contamination split, trimmed lowercased `codacontam` must be `"clean"` or `"contam"`.
   - `S01`: trimmed `Clan` and `CodaType` must not be in `BAD_LABELS`. For `S01_PLUS_UNIT` and `S01_PLUS_UNIT_IDN`, trimmed `Unit` must not be in `BAD_LABELS`. For `S01_PLUS_UNIT_IDN`, trimmed `IDN` must be non-empty (retaining `"0"` as its own unassigned group on the full sample; an additional identified-only comparison restricts to `IDN != "0"`).
   - `S03`: no categorical label column exists in the schema.
3. **Click count (`nclicks`)** (exclusion reason `"nclicks"`):
   - `S782M` (`nclicks`) and `S01` (`nClicks`): exact integer in `3..10` inclusive (matching T-2020).
   - `S03`: count leading non-empty columns among `ICI1..ICI25`; reject if any non-empty ICI appears after an empty one; set `nclicks = 1 + count`; require `3 <= nclicks <= 10`.
4. **Inter-click intervals and duration bin** (exclusion reasons `"ici"`, `"duration"`):
   - Every `ICI1` through `ICI(nclicks - 1)` must parse as a finite `Decimal` `>= Decimal("0.015")` seconds.
   - `duration = sum(ICIs, Decimal(0))` must be finite.
   - `duration_bin = int((duration / Decimal("0.01")).quantize(Decimal("1"), rounding=ROUND_HALF_UP))` (0.01 s bin, half up, identical to T-2020).

## Frozen panel specifications

For every specification, a conditioning panel is retained iff it contains `>= 2` distinct dates and at least one date with `>= 2` rows. Across retained panels, at least 5 distinct qualifying dates (each contributing `>= 1` within-date eligible pair) are required; otherwise the specification is scored `INCONCLUSIVE`.

### Primary specifications
- `S782M_BASE`: `(codatype, nclicks, duration_bin)`
- `S782M_PLUS_LOC`: `(codatype, nclicks, duration_bin, loc)`
- `S782M_PLUS_LOC_UNIT`: `(codatype, nclicks, duration_bin, loc, socunit)`
- `S782M_CLEAN_BASE`: `S782M_BASE` restricted to `codacontam == "clean"`
- `S782M_CLEAN_PLUS_LOC`: `S782M_PLUS_LOC` restricted to `codacontam == "clean"`
- `S782M_CLEAN_PLUS_LOC_UNIT`: `S782M_PLUS_LOC_UNIT` restricted to `codacontam == "clean"`
- `S782M_CONTAM_BASE`: `S782M_BASE` restricted to `codacontam == "contam"`
- `S01_BASE`: `(Clan, CodaType, nClicks, duration_bin)`
- `S01_PLUS_UNIT`: `(Clan, CodaType, nClicks, duration_bin, Unit)`
- `S01_PLUS_UNIT_IDN`: `(Clan, CodaType, nClicks, duration_bin, Unit, IDN)`
- `S03_BASE`: `(nclicks, duration_bin)`

### Matched-sample nesting audits (isolating null-composition shift on identical observed pairs)
Following T-2020's post-hoc matched-sample method, on the exact row set retained by a finer panel key we also merge panels back to the coarser key(s) so that the observed near-collision count and eligible pair denominator remain identical while only the null expectation changes:
- `S782M_MATCHED_LOC`: rows retained by `S782M_PLUS_LOC`, comparing `PLUS_LOC` vs merged `BASE`.
- `S782M_MATCHED_LOC_UNIT`: rows retained by `S782M_PLUS_LOC_UNIT`, comparing `PLUS_LOC_UNIT` vs merged `PLUS_LOC` and merged `BASE`.
- `S782M_HEL_UNIT`: `S782M` rows with non-empty `socunit` (`HEL`), comparing `(codatype, nclicks, duration_bin, socunit)` vs merged `(codatype, nclicks, duration_bin)` on the retained `HEL` unit-panel rows.
- `S01_MATCHED_UNIT`: rows retained by `S01_PLUS_UNIT`, comparing `PLUS_UNIT` vs merged `BASE`.
- `S01_MATCHED_UNIT_IDN`: rows retained by `S01_PLUS_UNIT_IDN`, comparing `PLUS_UNIT_IDN` vs merged `PLUS_UNIT` and merged `BASE`.
- `S01_KNOWN_IDN`: `S01` rows with `IDN != "0"`, comparing `(Clan, CodaType, nClicks, duration_bin, Unit, IDN)` vs merged `PLUS_UNIT` and merged `BASE` on the retained known-IDN rows.

We also record the distribution of maximum printed decimal places per admitted row (trailing zeros counted, as in T-2020) for each corpus.

## Statistic, exact null mean, and permutation test

Identical to T-2020:
- Unit: unordered pair of rows sharing a retained conditioning panel and ISO date.
- Near-collision predicate: `all(abs(a - b) <= Decimal("0.002") for a, b in zip(v_i, v_j))`.
- Observed rate: `hits / denom`, pooled over retained panels.
- Exact permutation expectation: in each retained panel with `N` rows, date counts `c_d`, and `E` candidate near-vector pairs, every near-pair has probability `q = sum_d(c_d * (c_d - 1)) / (N * (N - 1))` of receiving the same permuted date; `exact_null_mean = sum_p(E_p * q_p) / denom`.
- Monte Carlo panel-wise date-label permutation test: for each specification independently, initialize `rng = random.Random(20261225)` and run `999` draws. In each draw, iterate over retained panels that have `>= 1` candidate near-vector pair in lexicographic panel-key order, copy the panel's source-order date list, call `rng.shuffle(shuffled)`, count same-date near-pairs, and divide by the fixed `denom`.
- One-sided p-value: `p = (1 + count(null_rate >= observed_rate)) / 1000` (minimum reportable `p = 0.001`).
- Excess in percentage points: `excess_pp = 100 * (observed_rate - exact_null_mean)` (with Monte Carlo mean excess `100 * (observed_rate - mc_null_mean)` also reported).
- Leave-one-date-out sensitivity: for every primary specification that passes the support gate, recompute observed rate and `exact_null_mean` after omitting each qualifying date one at a time, reporting `min_lodo_excess_pp`, `max_lodo_excess_pp`, and the largest single-date share of near-collision pairs.

## Pre-registered verdict rule

1. **Per-corpus `BASE` replication criterion**: a corpus (`S782M_BASE`, `S01_BASE`, `S03_BASE`) replicates T-2020 iff:
   - it passes the `>= 5` qualifying-date support gate,
   - `excess_pp > 0` and one-sided permutation `p <= 0.01`, and
   - exact leave-one-date-out excess stays positive for every omitted date (`min_lodo_excess_pp > 0`).
2. **Conditioning attenuation criterion**: on the matched-sample pair set (identical observed pairs and denominator), adding `loc`, `socunit`, `Unit`, or `IDN` represents **substantial attenuation** if it reduces `excess_pp` by `>= 50%` or renders `p > 0.01` / `excess_pp <= 0`. A **robust residual** requires `excess_pp > 0`, `p <= 0.01`, and `min_lodo_excess_pp > 0` under the finest available conditioning (`S782M_PLUS_LOC_UNIT`, `S01_PLUS_UNIT_IDN`).
3. **Overall verdict and destination**:
   - `REPLICATED_WITH_RESIDUAL` (`theories/current/near-collision-cross-ocean.md`): `>= 2` of 3 corpora replicate at `BASE`, AND at least one structured corpus (`S782M` or `S01`) retains a robust residual after its finest conditioning.
   - `REPLICATED_CONFOUNDED_BY_STRUCTURE` (`theories/current/near-collision-cross-ocean.md`): `>= 2` of 3 corpora replicate at `BASE`, AND finest conditioning eliminates or substantially attenuates (`>= 50%` matched-sample reduction or `p > 0.01`) the excess across all structured corpora that replicated at `BASE`.
   - `PARTIAL_REPLICATION` (`theories/current/near-collision-cross-ocean.md`): exactly 1 of 3 corpora replicates at `BASE`.
   - `FAILED_REPLICATION` (`theories/failed/near-collision-cross-ocean.md`): 0 of 3 corpora replicate at `BASE`.

## Planned replay and verification

```sh
python3 -I experiments/near-collision-cross-ocean/score.py \
  --s782m "$D/S782M/data_MedSpermWhales_AnalysedCodas.csv" \
  --s01 "$D/S01/DominicaCodas.csv" \
  --s03 "$D/S03/codasp.galapagos.20260423.csv" \
  --out experiments/near-collision-cross-ocean/results.json

python3 -I experiments/near-collision-cross-ocean/check.py \
  --s782m "$D/S782M/data_MedSpermWhales_AnalysedCodas.csv" \
  --s01 "$D/S01/DominicaCodas.csv" \
  --s03 "$D/S03/codasp.galapagos.20260423.csv" \
  --results experiments/near-collision-cross-ocean/results.json
```

Both scripts use Python standard library only and verify all three pinned SHA-256 digests before parsing. `check.py` imports nothing from `score.py`, independently parses the CSVs, rebuilds all panels, exact null means, permutation draws (seed `20261225`, 999 reps), and leave-one-date-out bounds, and prints `CHECK PASS` only on exact match.
