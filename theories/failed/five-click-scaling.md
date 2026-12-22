# T-1213 · Five-click scaling

[#1213](https://github.com/DenisSergeevitch/whales2human/pull/1213) · @kolascoco with OpenAI Codex · Exploratory H3 · [First commit](https://github.com/kolascoco/whales2human/blob/1ec9ac860455f8b3621e14185b0a02abc34ccc6d/experiments/five-click-scaling-plan.md) · [T02](../current/shared-rhythm.md) · [T-540](../current/coda-order.md)

**Only 1/41 large opening changes satisfied the scaling rule. Six of 38 rankable pairs kept their gap order.** Changing call form, rank ties and measurement resolution all affect the test.

## Test a change of speed across the whole call

Take every adjacent pair of complete five-click focal annotations, including early positions. Of 758 pairs, 41 had a first-gap ratio of at least 1.25 between longer and shorter intervals. Orient each pair toward the longer first gap. Require both duration and the sum of gaps two through four to increase by a factor of at least 1.25. Require unchanged strict gap order and at most 0.05 total variation between normalized gap shares (half the sum of absolute differences). A tied rank cannot demonstrate scaling.

The remaining three gaps together moved in the same direction in 30/41, but direction alone is a weak test. Three pairs had unavailable ranks. The original smaller-change group kept its order in 367/655 rankable pairs. The strict rule passed in 1/41 overall, or 4.17% averaging eight dates equally. Its one success came on 31 March 2015 (1/3). On 2 March it passed 0/20. Dropping that date gives 4.76%. All 41 pairs survived the stricter linkage screen.

At 0.1 ms the original sensitivity found 2/42 and at 2 ms it found 1/42. The [repeat study](https://github.com/DenisSergeevitch/whales2human/pull/595) used order alone. Here a change concentrated in one gap can fail even if order survives. This tolerance is a demanding operational definition, and its failure leaves more flexible tempo changes open.

## Which recordings count

The initial 1,430 focal candidates lost 183 rows to timing, identity or overlap checks and 70 more to six recording exclusions for rounded click collisions. The remaining 1,177 calls form 159 uninterrupted streams across 12 dates. Reconstruct click times on the 100 ns storage grid, then round to milliseconds. This precision does not bound acoustic uncertainty. Resolve abbreviated recording keys with S01, then check onset, count and intervals. The [T-686 tables](../../experiments/galapagos-ocean/extensions/DOMINICA.md) link 1,134 calls and flag 73 possible dual credits. These are local annotations. The analysis cannot independently locate callers, separate echoes or bound arrival times at another whale.

The original series is preserved. The additional publication audit requires every focal call in the scored window to have a verified S01 link without a dual-credit flag. This is a retrospective inclusion check. Both samples remain annotation-level, and missed calls may affect continuity.

The [plan](../../experiments/five-click-scaling-plan.md) lists the recording dates. Group all tags on the same date. Earlier studies, including [#595](https://github.com/DenisSergeevitch/whales2human/pull/595), used related material. No unused dates remain in this comparison. Windows and wearers can recur. Date ranges and omission of the largest date describe sensitivity of the stored scores. They give no confidence interval for independent encounters.

## Reproduce the comparison

From the repository root, use Python 3.11 or later. The first command checks the [date table](../../experiments/five-click-scaling.csv) with the standard library. The second independently reconstructs the main result from the pinned files outside the clone using [the same script](../../experiments/five-click-scaling.py). Replace the two input paths. The source replay was tested with Python 3.13.11 and the standard library.

```sh
python3 -I experiments/five-click-scaling.py
python3 -I experiments/five-click-scaling.py /data/Results.xlsx /data/sperm-whale-dialogues.csv
```

Expect `original   n=41   dates=8   equal-date=0.041667   pooled=0.024390`. The reported metric is strict scaling as a fraction of large changes. The external replay checks input digests, event counts and each date against the table. It uses the committed T-686 derivatives. It does not reconstruct sensor traces or rerun every original diagnostic.

[Diamant, Gruber, Gero and Beguš, 2026](../../SOURCES.md#s82r-recording-identifiers) supplied S82R allcodas timing and focal labels. [Sharma et al., 2024](../../SOURCES.md#s01-dominica-dialogues) supplied S01 dialogue times, local roles and linkage, with fieldwork and original annotation by Gero and the Dominica Sperm Whale Project. Project CETI hosts the pinned releases. Use original links only. No separate S82R data license was found. The S01 deposit has CC BY 4.0 terms. See [T-686](../../experiments/galapagos-ocean/extensions/SOURCES.md#dominica) for the derived overlap flags.

## Decision

Retire simple uniform scaling as the usual explanation. Check rescaling within call forms labeled without the first interval.

Codex prepared the analysis and wrote a separate source replay. A separate agent checked the original timing and coverage audit. This publication replay checked the date results against the archived analysis. All outcomes were known before publication. There was one primary question, H1. The other five were exploratory follow-ups in the same family.

Related analyses on overlapping material · [H1](https://github.com/DenisSergeevitch/whales2human/pull/1211) · [H2](https://github.com/DenisSergeevitch/whales2human/pull/1212) · [H4](https://github.com/DenisSergeevitch/whales2human/pull/1215) · [H5](https://github.com/DenisSergeevitch/whales2human/pull/1216) · [H6](https://github.com/DenisSergeevitch/whales2human/pull/1217)
