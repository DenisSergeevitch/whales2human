# T-1245 · Do large changes in the first gap and the remaining rhythm persist together?

@kolascoco · [#1245](https://github.com/DenisSergeevitch/whales2human/pull/1245) · OpenAI Codex · 22 December 2026 · Exploratory

Related work [#1212](https://github.com/DenisSergeevitch/whales2human/pull/1212), [#1160](https://github.com/DenisSergeevitch/whales2human/pull/1160), [#1159](https://github.com/DenisSergeevitch/whales2human/pull/1159). Other questions in this five-study family [#1243](https://github.com/DenisSergeevitch/whales2human/pull/1243), [#1244](https://github.com/DenisSergeevitch/whales2human/pull/1244), [#1246](https://github.com/DenisSergeevitch/whales2human/pull/1246), [#1247](https://github.com/DenisSergeevitch/whales2human/pull/1247). All use overlapping recordings. The [plan 3c539d5c](https://github.com/kolascoco/whales2human/blob/3c539d5c139ad1e8ffbcbc06654d542705a816f9/experiments/linked-changes-plan.md) records the local rule after outcomes were known. No new threshold was selected. The original reader stopped before scoring at a 54-click mark. Bounding reads to the 40 stored intervals preserved the count exclusion.

**Inconclusive.** 7 joint changes against 2.21 rotated, 3 persistent against 0.21. Excess on only 4 and 3 of 13 dates.

There were 462 opportunities. Exclude 29 strings with only one opportunity from both sides of the comparison. Of 433 remaining in 79 strings, 412 changed neither feature, 15 changed the opening and 13 changed the tail. Of seven joint changes three lasted for both later calls. On 2015-03-26 one joint change failed to persist. Removing sw061b left 3 joint and 2 persistent changes in 294 opportunities.

The pooled expectations above average every nonidentity tail rotation in each string. For n opportunities with A opening and B tail flags and O aligned pairs, the shifted mean is (A × B − O)/(n − 1). Apply the same formula to surviving flags. Mean date excess was 0.00763 for joint changes and 0.00591 for persistent changes (deletion ranges 0.00430–0.00827 and 0.00243–0.00640). Most dates tied. Rotations may move a boundary effect. The table reports one minus each rate as loss. The earlier opening-only comparison did not require a tail change.

## Comparison and limits

Compare each eligible string with all its nonzero tail shifts. The date score is the observed rate minus the average shifted rate. Require positive mean gain, a strict majority of date wins and positive gain after dropping any one date score. Deletions keep fitted predictions fixed. This measures influence only. No significance test.

Of 3,933 marks across 23 tags and 233 REC groups, 3,581 remain in 308 segments after excluding 14 tied marks, 157 missing roles, 59 release-window marks, 110 disputed focal credits and 12 interval/count failures in that order. Start gaps over 10 s break the series. Duplicate views can remain within dates. Keep all 14 deployment dates intact, including views overlapping S01. Every date has been used. No reserved or independent sample.

Time is TsTo in seconds on one recorder with durations reconstructed from gaps. Local role 1 agrees with the focal flag. Other labels are local. No waveform, clock drift, echo, direct-path, attachment or travel-time verification establishes independent senders, listeners or cue order. These partial annotations cannot establish silence. Selection depends on recorded boundaries.

## Replay

Use the [S19A table](../../SOURCES.md#s19a-retagged-deployment) by Assayag, Gero, Paradise and Diamant (2026), collected by the Dominica Sperm Whale Project. Download the [pinned CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) as retagged.csv. Use the repository’s [Dominica extension](../../experiments/galapagos-ocean/extensions/DOMINICA.md) retag_context.csv joined by ordinal and verified tag, then deployments.csv by tag. The extension derives release screening and motion from [S06](../../SOURCES.md#s06-depth-and-posture), Jacobs et al. (2024), v2, CC BY 4.0. No independent sensor reconstruction. Separate data terms for the external CSV files are unclear. Keep them outside the checkout. The [script](../../experiments/linked-changes.py) checks SHA-256 before scoring. Tested with Python 3.13 and NumPy 2.3.5.

```sh
python3 -I experiments/linked-changes.py /path/to/retagged.csv
python3 -I experiments/linked-changes.py /path/to/retagged.csv --table daily
python3 -I experiments/linked-changes.py /path/to/retagged.csv --table support
python3 -I experiments/linked-changes.py /path/to/retagged.csv --table details
```

Compare with the [date results](../../experiments/linked-changes-dates.csv), rounded to ten significant digits. Codex prepared the plan, code and report. A separate source recount checked the sample sizes. An independent reviewer reconstructed the scores from saved predictions or string counts. The standalone replay matched all date rows. These checks reuse the same observations.

**Next test.** Collect longer focal strings with independent activity labels.
