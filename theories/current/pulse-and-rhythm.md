# T-1247 · Do pulse spacing and rhythm contribute distinct information across three label tasks?

@kolascoco · [#1247](https://github.com/DenisSergeevitch/whales2human/pull/1247) · OpenAI Codex · 22 December 2026 · Exploratory

Related work [#1195](https://github.com/DenisSergeevitch/whales2human/pull/1195), [#680](https://github.com/DenisSergeevitch/whales2human/pull/680), [#690](https://github.com/DenisSergeevitch/whales2human/pull/690), [#914](https://github.com/DenisSergeevitch/whales2human/pull/914). Other questions in this five-study family [#1243](https://github.com/DenisSergeevitch/whales2human/pull/1243), [#1244](https://github.com/DenisSergeevitch/whales2human/pull/1244), [#1245](https://github.com/DenisSergeevitch/whales2human/pull/1245), [#1246](https://github.com/DenisSergeevitch/whales2human/pull/1246). All use overlapping recordings. The [plan c55f302b](https://github.com/kolascoco/whales2human/blob/c55f302bb58fd340d4d8bf6db73da5f2f025e797/experiments/pulse-and-rhythm-plan.md) records the local rule after outcomes were known. No new threshold was selected. The original reader stopped before scoring at a 54-click mark. Bounding reads to the 40 stored intervals preserved the count exclusion.

**Separate exploratory associations.** Adding pulse spacing to timing cut four-wearer Brier from 0.8801 to 0.5622 on 412 calls. Clan gain fell from 0.06988 to 0.00523 across years.

Within S19A, code labels were known across dates. Median pulse spacing within clicks added information beyond motion and gap timing on 10/10 dates (gain 0.31793, deletion range 0.27060–0.34963). Timing beyond pulse helped 8/10 dates. Inside one unit there were only two recurring codes on four dates (93 calls). Pulse helped all four and timing beyond pulse lost on average. Tag response, pulse extraction and anatomy could distinguish recording groups.

For 800 successive focal pairs timing changes beyond pulse and sensor changes reduced speed-change MSE by 0.000065 on average, with wins on just 7/13 dates. On 2014-04-16 error rose by 0.000278. Pulse beyond timing lost. These overlapping sensor windows precede the calls. The analysis cannot establish a response.

On 2,301 GAL calls from 104 dates, adding relative timing beyond year and duration lowered seven-label Brier from 0.59889 to 0.52902 (75/104 dates). Across ten whole-year folds the scores were 0.78618 and 0.78095 (70/104). Repertoire-derived labels and survey year confound interpretation. The three panels cannot establish simultaneous encoding or address.

## Comparison and limits

For each held-out date use all other dates to fit standardized ridge models and give dates equal weight. Lower Brier or mean squared error is better. Each comparison names the added model first, then its reference. Gain is reference loss minus comparison loss. Require positive mean gain, a strict majority of date wins and positive gain after dropping any one date score. Deletions keep fitted predictions fixed. This measures influence only. No significance test.

Of 3,933 marks across 23 tags and 233 REC groups, 3,581 remain in 308 segments after excluding 14 tied marks, 157 missing roles, 59 release-window marks, 110 disputed focal credits and 12 interval/count failures in that order. Start gaps over 10 s break the series. Duplicate views can remain within dates. Keep all 14 deployment dates intact, including views overlapping S01. Every date has been used. No reserved or independent sample.

Time is TsTo in seconds on one recorder with durations reconstructed from gaps. Local role 1 agrees with the focal flag. Other labels are local. No waveform, clock drift, echo, direct-path, attachment or travel-time verification establishes independent senders, listeners or cue order. These partial annotations cannot establish silence. Selection depends on recorded boundaries.

## Replay

Use the [S19A table](../../SOURCES.md#s19a-retagged-deployment) by Assayag, Gero, Paradise and Diamant (2026), collected by the Dominica Sperm Whale Project. Download the [pinned CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) as retagged.csv. Use the repository’s [Dominica extension](../../experiments/galapagos-ocean/extensions/DOMINICA.md) retag_context.csv joined by ordinal and verified tag, then deployments.csv by tag. The extension derives release screening and motion from [S06](../../SOURCES.md#s06-depth-and-posture), Jacobs et al. (2024), v2, CC BY 4.0. No independent sensor reconstruction. Separately download [Hersh et al. and Pacific field teams, S02](../../SOURCES.md#s02-pacific-codas), [version 2](https://osf.io/download/9hwmj/?version=2). Require assigned GAL labels and valid full dates matching the year. Sum four positive intervals. Separate data terms for the external CSV files are unclear. Keep them outside the checkout. The [script](../../experiments/pulse-and-rhythm.py) checks SHA-256 before scoring. Tested with Python 3.13 and NumPy 2.3.5.

```sh
python3 -I experiments/pulse-and-rhythm.py /path/to/retagged.csv /path/to/pacific_coda_data.csv
python3 -I experiments/pulse-and-rhythm.py /path/to/retagged.csv /path/to/pacific_coda_data.csv --table daily
python3 -I experiments/pulse-and-rhythm.py /path/to/retagged.csv /path/to/pacific_coda_data.csv --table support
```

Compare with the [date results](../../experiments/pulse-and-rhythm-dates.csv), rounded to ten significant digits. Codex prepared the plan, code and report. A separate source recount checked the sample sizes. An independent reviewer reconstructed the scores from saved predictions or string counts. The standalone replay matched all date rows. These checks reuse the same observations.

**Next test.** Verify pulse measurements on new devices and use independently assigned clan labels.
