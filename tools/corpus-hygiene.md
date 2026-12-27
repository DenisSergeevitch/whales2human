# Read-only corpus hygiene pre-screen (`S19A`, `S02`, `S01` dialogues, `S01` `DominicaCodas`, `S782M`, `S03`)

T-1844 · [#1844](https://github.com/DenisSergeevitch/whales2human/pull/1844) · @lebedevilya with Antigravity · 2026-12-23

## Why this exists

Multiple past `whales2human` reviews caught silent data-hygiene bugs in the most reused coda tables:
- **`S19A` Hebrew month strings (`#1290`):** 1,935 of 3,933 rows store Hebrew month names in `Date` (e.g. `31-מרץ-2015` on `sw090a` vs `31-03-2015` on `sw090b`). Grouping cross-tag duplicate screens by raw `Date` instead of tag-day (`Tag[:-1]`) silently misses cross-tag duplicates (390 rows missed across all `nClicks >= 2` ICI matches `<= 2 ms`: 682 rows in 368 pairs by tag-day vs 292 rows in 171 pairs by raw `Date`).
- **`S02` malformed dates, `#N/A` labels, short ICIs, and near-duplicates (`#1291`, `#1377`):** 36 non-ISO/invalid calendar dates, 682 missing/`#N/A` clans, 808 missing/unclassified types, 80 bad/short `< 15 ms` ICIs, and 1,121 within-`(date, clan, nclicks)` `<= 2 ms` near-duplicates across 24,237 rows. **682 of the 1,121 say little about copies.** They stand among 2,276 rows of 1992 and 1993 whose gaps were measured in steps of 12.5 ms, and such calls often look equal by chance ([T-3399](../experiments/pacific-steps/README.md)). The tool counts them on their own. That just as many rows have no clan is chance, none of those is coarse.
- **`S01` `sperm-whale-dialogues.csv` (`--corpus s01`):** validates required `REC`, `TsTo`, `Whale`, `nClicks`, and `ICI1..` columns; flags 30 bad/short `< 15 ms` ICIs and 30 within-`(REC, nClicks)` `<= 2 ms` near-duplicates across 3,840 rows.
- **`S01` `DominicaCodas.csv` (`--corpus s01-codas`, `#1427`, `#1815`, `#1854`):** pinned SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`; validates calendar dates and flags mixed date formats (**6,797** `dd/mm/yyyy` and **1,922** `dd-mm-yyyy` rows, which caused 1,794 rows to be silently dropped in an early revision of `#1854`), **600** `*-NOISE` (`1-NOISE`..`10-NOISE`) unclassified rows, and 43 bad/short `< 15 ms` ICIs across 8,719 rows.
- **`S782M` `data_MedSpermWhales_AnalysedCodas.csv` (`--corpus s782m`, `#2124`):** pinned SHA-256 `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`; across 5,291 rows flags **412** contaminated (`codacontam != clean`) rows, **5** bad/short `< 15 ms` ICI rows, **2** `|sum(ICI) - duration| > 5 ms` mismatches, and **106** within-`(date, loc, nclicks)` `<= 2 ms` near-duplicates. Only 28 of these 106 are a coda marked twice, the other 78 are different calls that look alike, and 5 second marks are missed: take the list of [T-3340](../experiments/mediterranean-repeats/README.md).
- **`S03` `codasp.galapagos.20260423.csv` (`--corpus s03`):** pinned SHA-256 `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d`; across 687 rows validates `YYYYMMDD` calendar dates, contiguous `ICI1..ICI25` columns, and `codadur` vs `sum(ICI)`, and flags **11** bad/short `< 15 ms` ICI rows, **313** unclassified `autovbycoda` (`?`) rows, and **5** within-`(date, nclicks)` `<= 2 ms` near-duplicates.

`tools/check_corpus_hygiene.py` is a read-only, Python 3.11+ standard-library pre-screen that reports these counts and optionally enforces pinned SHA-256 hashes (`--verify-sha`) before an analysis script runs.

**Did older programs fall into the date trap?** [T-2793](../experiments/one-day-two-names/README.md) ([#2793](https://github.com/DenisSergeevitch/whales2human/pull/2793), 25 December 2026) ran the published ones again with one name for each day. A number depends on it in five studies, no verdict does.

## Usage

```sh
# Offline synthetic test suite (no external data required)
python3 -I tools/test_corpus_hygiene.py

# Live read-only audits against external datasets stored outside git ($D)
python3 -I tools/check_corpus_hygiene.py --corpus s19a      "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" --verify-sha
python3 -I tools/check_corpus_hygiene.py --corpus s02       "$D/S02/pacific_coda_data.csv" --verify-sha
python3 -I tools/check_corpus_hygiene.py --corpus s01       "$D/S01/sperm-whale-dialogues.csv" --verify-sha
python3 -I tools/check_corpus_hygiene.py --corpus s01-codas "$D/S01/DominicaCodas.csv" --verify-sha
python3 -I tools/check_corpus_hygiene.py --corpus s782m     "$D/S782M/data_MedSpermWhales_AnalysedCodas.csv" --verify-sha
python3 -I tools/check_corpus_hygiene.py --corpus s03       "$D/S03/codasp.galapagos.20260423.csv" --verify-sha
```
