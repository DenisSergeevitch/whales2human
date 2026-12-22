# Predicting timing categories inside one wearer's annotated fragment

[Result](../../theories/current/prefix-order.md) · [Plan](plan.md) · [Earlier screen](screen-plan.md) · [Checks specified after coverage](checks-plan.md) · [Related work](related.md)

The earlier screen is a historical record. Its original within-turn command
belongs to a separate local analysis. Use the commands below on this branch.
The benchmark and the pre-score plan were recorded locally before publication.
The main code derives its fixed 25-label vocabulary from 2005–12 alone.
The checker independently recovers the identical set from the whole catalogue.

## Data and reuse

Credit Shane Gero and the Dominica Sperm Whale Project for the observations
and caller assignments. These overlapping releases describe the same collection.

| Ledger and team | Pinned source | Use |
| --- | --- | --- |
| [S01](../../SOURCES.md#s01-dominica-dialogues), Sharma et al. (2024) | 7228c8e, both CSVs | Full dialogue stream and local role. DominicaCodas supplies the common timing labels, individual and unit keys. Early rows 1–4930 contribute personal counts only |
| [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag et al. (2026) | aab40e2 | Every marked start, full IDN, name, tag, section, bout, count, intervals, focal label, pulse spacing and original timing class. No precomputed histories |
| [S58B](../../SOURCES.md#s58b-spectral-labels), Beguš et al. (2026) | be751b8 | Named focal and duration check in codamd. Extra pair, name and pause consistency check in focal metadata. No spectral outcomes |
| [S82R](../../SOURCES.md#s82r-recording-identifiers), Diamant et al. (2026) | 3c0fe9d | Verify early keys and timed neighbors, check 15 extra short marks. No noise model |

The S01 paper is CC BY 4.0. The S19A repository license specifies Apache 2.0,
its README mentions MIT. Separate terms for all the linked original tables
are unclear. Use the original links. No audio, source files or row exports
are included. See the ledger for DOIs, versions, terms and full credits.
Identity constraints follow [#71](../../theories/current/voice-marker.md),
[#207](../translator/README.md) and the [date rules](../README.md#which-recordings-count).

## Replay from the root of the checkout

Tested with CPython 3.12.16 and openpyxl 3.1.5. Use original bytes. The
five CSVs and workbook are verified by SHA-256. [First four hashes](screen-plan.md#replay-contract)
and [last two hashes](plan.md). Run assertions enabled. The checkout supplies
the #71 alignment method. The scripts make no network calls.

```sh
set -eu
D="$(mktemp -d)"
E=experiments/prefix-order
python3 -m venv "$D/env"
PY="$D/env/bin/python"
"$PY" -m pip install openpyxl==3.1.5
B=https://raw.githubusercontent.com
S="$B/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data"
V="$B/Project-CETI/coda-vowel-phonology/be751b8761c87813754dba10ad7068a9e71367c0"
curl -fLsS "$B/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv" -o "$D/retag.csv"
curl -fLsS "$S/sperm-whale-dialogues.csv" -o "$D/s01.csv"
curl -fLsS "$S/DominicaCodas.csv" -o "$D/old.csv"
curl -fLsS "$V/codamd.csv" -o "$D/codamd.csv"
curl -fLsS "$V/focal-coarticulation-metadata.csv" -o "$D/focal.csv"
curl -fLsS "$B/Project-CETI/Database-for-ship-noise/3c0fe9dc49c08c315995ae92e4de9045e07f2b82/Results.xlsx" -o "$D/s82.xlsx"
"$PY" -IB "$E/test.py"
"$PY" -IB "$E/benchmark.py" "$D"
"$PY" -IB "$E/analyze.py" "$D" "$D/out"
"$PY" -IB "$E/independent.py" "$D" "$D/check"
"$PY" -IB "$E/guards.py" "$D" "$D/out"
"$PY" -IB "$E/verify.py" "$D" "$D/out" "$D/check"
for table in "$E"/tables/*; do diff "$table" "$D/out/$(basename "$table")"; done
```

For this run the six original blobs came from git show at the full
commits above. No source notebooks were executed. Six synthetic tests,
533 eligible keys, 43 edges (37 strict), 23 main targets and one switch.
Independent Decimal timing and Fraction predictions agree on both edge
sets, errors and 784 individual ordinary or conditional losses within 1e-12.
No manual tuning or matching. The first synthetic pooled-history test
used only an unrelated preceding type and correctly produced a tie.
The fixture now uses a matching source with a different destination.
This changed no empirical calculation.

## Output guide

- [Source screen](tables/source_screen.csv) uses the first reason for exclusion.
  [Audit](tables/audit.json) adds the common vocabulary and break counts.
  [Historical](tables/historical.csv) shows the old personal sample.
  [Coverage](tables/coverage.csv) includes dates with zero scored transitions.
- [Daily losses](tables/dates.csv) include repeats, switches, and switch-only
  destination scores. The mean row gives one vote to each contributing day.
  Miss counts are totals for ordinary forecasts only. There is no
  top-choice score for a renormalized destination or an empty sample.
  An earlier local CSV displayed zeros in these cells. They are now blank.
  This presentation correction leaves every forecast and log loss unchanged. Personal A uses
  historical counts only in extended and strict. The timed panel uses the
  same S01 vocabulary without the early archive. Strict additionally requires
  a matching S58B pair. Pooled uses personal A and earlier edges of all
  wearers. All training observations precede the whole tested date.
- A uses personal frequencies. B adds prior type. D uses destination counts
  alone. R estimates repeat probability and distributes the rest as A would
  among different types. G uses prior type and pause. P adds ordinal. M is
  the equal-weight control. Two letters mean the first loss minus the second.
  Positive favors the second. Both counts cases with two prior ordinal classes
  in the relevant cell. Distinct counts cases where P and M differ.
- [Shuffle by date](tables/shuffle_dates.csv) includes absolute losses.
  [Randomization](tables/randomization.csv) gives the full order space, number
  of defined draws, central range and tie-inclusive upper fraction. Quantiles
  use zero-based floor(p × n). This is a reference distribution under the
  stated shuffles. It is unsuitable as a population confidence interval.
- [Influence](tables/influence.csv) drops dates from evaluation or removes a
  wearer and its training edges. [Full refits](tables/refit.csv) additionally
  remove each timed date from both training and testing. [Checks](tables/checks.csv)
  cover the historical and second-recorder challenges. [Guards](tables/guards.csv)
  counts missing clocks, matching views, and candidate interruptions with
  nominal, expanded and contracted clock windows. An aligned clock can lie
  outside the actual window. Bracketed requires both onsets between outer
  marks. A date can have both an aligned and an unaligned companion tag.
- Files beginning with private_ stay in the temporary directories and carry
  per-event locators, individual misses and disputed marks. Keep them there.
  Their clock check requires no waveform processing or manual decisions.
