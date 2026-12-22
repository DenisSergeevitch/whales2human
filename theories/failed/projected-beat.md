# T-1243 · Does the last interval of another role predict a focal start before any fresh cue?

@kolascoco · [#1243](https://github.com/DenisSergeevitch/whales2human/pull/1243) · OpenAI Codex · 22 December 2026 · Exploratory

Related work [#865](https://github.com/DenisSergeevitch/whales2human/pull/865), [#737](https://github.com/DenisSergeevitch/whales2human/pull/737), [#1027](https://github.com/DenisSergeevitch/whales2human/pull/1027). Other questions in this five-study family [#1244](https://github.com/DenisSergeevitch/whales2human/pull/1244), [#1245](https://github.com/DenisSergeevitch/whales2human/pull/1245), [#1246](https://github.com/DenisSergeevitch/whales2human/pull/1246), [#1247](https://github.com/DenisSergeevitch/whales2human/pull/1247). All use overlapping recordings. The [plan c76cda52](https://github.com/kolascoco/whales2human/blob/c76cda5249c8e46cc114f13b87ec0084699b09a9/experiments/projected-beat-plan.md) records the local rule after outcomes were known. No new threshold was selected. The original reader stopped before scoring at a 54-click mark. Bounding reads to the 40 stored intervals preserved the count exclusion.

**Retire this beat rule.** 454 focal-first bins in 3,037. Brier rose from 0.108373 to 0.108411 despite beating the delayed cue (0.108920).

The projected beat used the two most recent onsets of the latest other role, with no other onset in the preceding second. The comparison already knew elapsed time and the last period. A one-second delay preserved the history but displaced the predicted beat. The projected beat won on 10/14 dates against baseline, yet date-mean gain was −0.000038 (deleting one score at a time, −0.000218 to +0.000300). On 2014-04-24 it raised error by 0.00443 over 40 bins. Omitting sw061b and refitting gave −0.000041 across 1,923 bins.

The result constrains one extrapolation after a quiet annotated second. It cannot rule out shared activity, different periods or coordination within a second.

## Comparison and limits

For each held-out date use all other dates to fit standardized ridge models and give dates equal weight. Lower Brier or mean squared error is better. Each comparison names the added model first, then its reference. Gain is reference loss minus comparison loss. Require positive mean gain, a strict majority of date wins and positive gain after dropping any one date score. Deletions keep fitted predictions fixed. This measures influence only. No significance test.

Of 3,933 marks across 23 tags and 233 REC groups, 3,581 remain in 308 segments after excluding 14 tied marks, 157 missing roles, 59 release-window marks, 110 disputed focal credits and 12 interval/count failures in that order. Start gaps over 10 s break the series. Duplicate views can remain within dates. Keep all 14 deployment dates intact, including views overlapping S01. Every date has been used. No reserved or independent sample.

Time is TsTo in seconds on one recorder with durations reconstructed from gaps. Local role 1 agrees with the focal flag. Other labels are local. No waveform, clock drift, echo, direct-path, attachment or travel-time verification establishes independent senders, listeners or cue order. These partial annotations cannot establish silence. Selection depends on recorded boundaries.

## Replay

Use the [S19A table](../../SOURCES.md#s19a-retagged-deployment) by Assayag, Gero, Paradise and Diamant (2026), collected by the Dominica Sperm Whale Project. Download the [pinned CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) as retagged.csv. Use the repository’s [Dominica extension](../../experiments/galapagos-ocean/extensions/DOMINICA.md) retag_context.csv joined by ordinal and verified tag, then deployments.csv by tag. The extension derives release screening and motion from [S06](../../SOURCES.md#s06-depth-and-posture), Jacobs et al. (2024), v2, CC BY 4.0. No independent sensor reconstruction. Separate data terms for the external CSV files are unclear. Keep them outside the checkout. The [script](../../experiments/projected-beat.py) checks SHA-256 before scoring. Tested with Python 3.13 and NumPy 2.3.5.

```sh
python3 -I experiments/projected-beat.py /path/to/retagged.csv
python3 -I experiments/projected-beat.py /path/to/retagged.csv --table daily
python3 -I experiments/projected-beat.py /path/to/retagged.csv --table support
```

Compare with the [date results](../../experiments/projected-beat-dates.csv), rounded to ten significant digits. Codex prepared the plan, code and report. A separate source recount checked the sample sizes. An independent reviewer reconstructed the scores from saved predictions or string counts. The standalone replay matched all date rows. These checks reuse the same observations.

**Next test.** Test phase on continuously observed, independently localized tracks.
