# T-1212 · Two later openings

[#1212](https://github.com/DenisSergeevitch/whales2human/pull/1212) · @kolascoco with OpenAI Codex · Exploratory H2 · [First commit](https://github.com/kolascoco/whales2human/blob/ff5bc93740bf40af96fe2a91f7dc059fedcd6923/experiments/two-later-openings-plan.md) · [T02](../current/shared-rhythm.md) · [T-540](../current/coda-order.md)

**Both later openings were nearer the new level in 64/80 large-change windows versus 199/456 smaller ones.** Adjacent windows can count one transition repeatedly as the reference median catches up.

## Which level did each later opening favor?

The reference is the median of three earlier opening intervals. Start at the fifth call to retain the original history requirement. Of 667 starts, 96 had a longer-to-shorter ratio of at least 1.25 against that reference. Only 85 had a next call and 80 had both later calls. Never jump a boundary. Compare each log interval to the old median and the new opening. A tie counts against the new level. The replay uses the geometric midpoint to check the same decision without taking logs.

In the original single-follow-up analysis, 72/85 favored the newer opening. Restricting to the same 80 complete windows gives 68 first wins and 66 second wins. Sixteen windows failed to win both. The two-call share was 80% pooled and 82.51% across seven dates. On 31 March 2015 only one of two complete windows won both. On 2 March 2015 it was 38/49. Omitting that date gives 83.33% across the other dates. Requiring clean linked histories and follow-ups leaves 54/68.

The original smaller-change comparison gave 199/456 pooled and 50.61% across dates. The larger-change group also included 25/31 wins after long pauses and 22/28 after ordinary ones. A wider separation itself makes the old reference easier to beat. [Previous work](https://github.com/DenisSergeevitch/whales2human/pull/1160) compared forecast distributions. Here each window is a description of retention. The comparison cannot identify a discrete tempo state.

## Which recordings count

The initial 1,430 focal candidates lost 183 rows to timing, identity or overlap checks and 70 more to six recording exclusions for rounded click collisions. The remaining 1,177 calls form 159 uninterrupted streams across 12 dates. Reconstruct click times on the 100 ns storage grid, then round to milliseconds. This precision does not bound acoustic uncertainty. Resolve abbreviated recording keys with S01, then check onset, count and intervals. The [T-686 tables](../../experiments/galapagos-ocean/extensions/DOMINICA.md) link 1,134 calls and flag 73 possible dual credits. These are local annotations. The analysis cannot independently locate callers, separate echoes or bound arrival times at another whale.

The original series is preserved. The additional publication audit requires every focal call in the scored window to have a verified S01 link without a dual-credit flag. This is a retrospective inclusion check. Both samples remain annotation-level, and missed calls may affect continuity.

The [plan](../../experiments/two-later-openings-plan.md) lists the recording dates. Group all tags on the same date. Earlier studies, including [#1160](https://github.com/DenisSergeevitch/whales2human/pull/1160), used related material. No unused dates remain in this comparison. Windows and wearers can recur. Date ranges and omission of the largest date describe sensitivity of the stored scores. They give no confidence interval for independent encounters.

## Reproduce the comparison

From the repository root, use Python 3.11 or later. The first command checks the [date table](../../experiments/two-later-openings.csv) with the standard library. The second independently reconstructs the main result from the pinned files outside the clone using [the same script](../../experiments/two-later-openings.py). Replace the two input paths. The source replay was tested with Python 3.13.11 and the standard library.

```sh
python3 -I experiments/two-later-openings.py
python3 -I experiments/two-later-openings.py /data/Results.xlsx /data/sperm-whale-dialogues.csv
```

Expect `original   n=80   dates=7   equal-date=0.825073   pooled=0.800000`. The reported metric is both wins as a fraction of complete windows. The external replay checks input digests, event counts and each date against the table. It uses the committed T-686 derivatives. It does not reconstruct sensor traces or rerun every original diagnostic.

[Diamant, Gruber, Gero and Beguš, 2026](../../SOURCES.md#s82r-recording-identifiers) supplied S82R allcodas timing and focal labels. [Sharma et al., 2024](../../SOURCES.md#s01-dominica-dialogues) supplied S01 dialogue times, local roles and linkage, with fieldwork and original annotation by Gero and the Dominica Sperm Whale Project. Project CETI hosts the pinned releases. Use original links only. No separate S82R data license was found. The S01 deposit has CC BY 4.0 terms. See [T-686](../../experiments/galapagos-ocean/extensions/SOURCES.md#dominica) for the derived overlap flags.

## Decision

Descriptive persistence. Use disjoint windows within independently classified call forms on new dates.

Codex prepared the analysis and wrote a separate source replay. A separate agent checked the original timing and coverage audit. This publication replay checked the date results against the archived analysis. All outcomes were known before publication. There was one primary question, H1. The other five were exploratory follow-ups in the same family.

Related analyses on overlapping material · [H1](https://github.com/DenisSergeevitch/whales2human/pull/1211) · [H3](https://github.com/DenisSergeevitch/whales2human/pull/1213) · [H4](https://github.com/DenisSergeevitch/whales2human/pull/1215) · [H5](https://github.com/DenisSergeevitch/whales2human/pull/1216) · [H6](https://github.com/DenisSergeevitch/whales2human/pull/1217)
