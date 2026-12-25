# T-1246 · At an observed arrival, does the value of a pause depend on recent role order?

@kolascoco · [#1246](https://github.com/DenisSergeevitch/whales2human/pull/1246) · OpenAI Codex · 22 December 2026 · Exploratory

Related work [#465](https://github.com/DenisSergeevitch/whales2human/pull/465), [#865](https://github.com/DenisSergeevitch/whales2human/pull/865), [#737](https://github.com/DenisSergeevitch/whales2human/pull/737). Other questions in this five-study family [#1243](https://github.com/DenisSergeevitch/whales2human/pull/1243), [#1244](https://github.com/DenisSergeevitch/whales2human/pull/1244), [#1245](https://github.com/DenisSergeevitch/whales2human/pull/1245), [#1247](https://github.com/DenisSergeevitch/whales2human/pull/1247). All use overlapping recordings. The [plan 268b4892](https://github.com/kolascoco/whales2human/blob/268b4892beb7928c89f2c07c3dd037431716fc7b/experiments/pause-and-role-plan.md) records the local rule after outcomes were known. No new threshold was selected. The original reader stopped before scoring at a 54-click mark. Bounding reads to the 40 stored intervals preserved the count exclusion.

**Conditional association.** 401 changes in 970 arrivals. The immediate pause lowered Brier from 0.166280 to 0.135325. History interactions improved 12/14 dates.

At the known start the immediate pause improved 13/14 dates. Mean gain was 0.03096 (one-score deletions 0.02797 to 0.03569). On 2016-05-12 the six arrivals went the other way, 0.14232 to 0.17290. Earlier pause alone and final gap inside the preceding call alone gave 0.16613 and 0.16671. Letting all three effects vary by recent role order lowered Brier from 0.13369 to 0.13061. This gain concentrated after the same role twice (571 arrivals, gain 0.00560) and was absent after mixed roles (399, −0.00019). Without sw061b, the interaction gained 0.00304 on 628 arrivals.

The pause ends at the observation point. This predicts the label given an arrival. It does not forecast arrival time. Different recovery times could account for the interaction without a deliberate handoff.

## Comparison and limits

For each held-out date use all other dates to fit standardized ridge models and give dates equal weight. Lower Brier or mean squared error is better. Each comparison names the added model first, then its reference. Gain is reference loss minus comparison loss. Require positive mean gain, a strict majority of date wins and positive gain after dropping any one date score. Deletions keep fitted predictions fixed. This measures influence only. No significance test.

Of 3,933 marks across 23 tags and 233 REC groups, 3,581 remain in 308 segments after excluding 14 tied marks, 157 missing roles, 59 release-window marks, 110 disputed focal credits and 12 interval/count failures in that order. Start gaps over 10 s break the series. Duplicate views can remain within dates. Keep all 14 deployment dates intact, including views overlapping S01. Every date has been used. No reserved or independent sample.

Time is TsTo in seconds on one recorder with durations reconstructed from gaps. Local role 1 agrees with the focal flag. Other labels are local. No waveform, clock drift, echo, direct-path, attachment or travel-time verification establishes independent senders, listeners or cue order. These partial annotations cannot establish silence. Selection depends on recorded boundaries.

## Replay

Use the [S19A table](../../SOURCES.md#s19a-retagged-deployment) by Assayag, Gero, Paradise and Diamant (2026), collected by the Dominica Sperm Whale Project. Download the [pinned CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) as retagged.csv. Use the repository’s [Dominica extension](../../experiments/galapagos-ocean/extensions/DOMINICA.md) retag_context.csv joined by ordinal and verified tag, then deployments.csv by tag. The extension derives release screening and motion from [S06](../../SOURCES.md#s06-depth-and-posture), Jacobs et al. (2024), v2, CC BY 4.0. No independent sensor reconstruction. Separate data terms for the external CSV files are unclear. Keep them outside the checkout. The [script](../../experiments/pause-and-role.py) checks SHA-256 before scoring. Tested with Python 3.13 and NumPy 2.3.5.

```sh
python3 -I experiments/pause-and-role.py /path/to/retagged.csv
python3 -I experiments/pause-and-role.py /path/to/retagged.csv --table daily
python3 -I experiments/pause-and-role.py /path/to/retagged.csv --table support
```

Compare with the [date results](../../experiments/pause-and-role-dates.csv), rounded to ten significant digits. Codex prepared the plan, code and report. A separate source recount checked the sample sizes. An independent reviewer reconstructed the scores from saved predictions or string counts. The standalone replay matched all date rows. These checks reuse the same observations.

**Next test.** Control both candidate roles’ recovery times before interpreting the sequence effect.
