# T-1211 · Pause after a run

[#1211](https://github.com/DenisSergeevitch/whales2human/pull/1211) · @kolascoco with OpenAI Codex · Exploratory H1 · [First commit](https://github.com/kolascoco/whales2human/blob/53d86ee2c0bf310008ce6bd8d44d3ab5af62c39c/experiments/pause-after-repeats-plan.md) · [T02](../current/shared-rhythm.md) · [T-540](../current/coda-order.md)

**Across 667 starts the interaction between repetition and a long pause scored 1.2739 against 1.2873 bits per opening for separate terms.** Pooling reverses the sign and only two dates support matching on elapsed time.

## What the pause added

The opening runs from click one to click two. For each fifth or later start, compare the pause since the previous final click to the median of the prior three pauses. A run means the same strict order of the first four intervals in the last three calls. A short call or tie makes the run unavailable. We kept these 124 histories with a missingness flag. Of 187 runs, 33 ended in a long pause on seven dates. The earlier [pause study](https://github.com/DenisSergeevitch/whales2human/pull/1159) examined timing around pauses. Here the question is what a run adds at onset.

Predict the log opening with a Student t distribution with four degrees of freedom centered at the last log opening. Fit log scale from recent level, variation, signed step, previous count, duration and opening share, median and current pauses, their log ratio, long flag (ratio ≥1.5), missingness and run. Add only the product of long and run. Train with date-weighted negative log likelihood and a 0.05 squared-slope penalty. Standardize on training dates and clip at five standard deviations.

Higher log density is better. The interaction helped on 5/12 dates. Its date-average gain was −0.013433 bits, ranging from −0.045869 on 31 March 2015 to +0.025909 on 2 March 2015. Pooling gave +0.004477. The latter date supplied 326 starts. Dropping its scores gives −0.017010. The original full deletion refits all lost, despite positive spread coefficients. The original sensitivity dropping the commonest prior order gave +0.00034. The stricter attribution replay still lost 0.012673 bits across 609 starts. In the initial independent implementation one fold differed by 0.00000105 bits. Matching the original floating-point evaluation of the variance and likelihood resolved that numerical discrepancy without changing the comparison.

In the original diagnostics the next rank repeated after 13/30 rankable long-pause runs versus 75/109 ordinary ones (ratio 0.8–1.25). Only three nonoverlapping pairs on two dates matched on wearer label and elapsed time within 10%. The planned minimum was three dates. Relative pause length remains confounded with elapsed time.

## Which recordings count

The initial 1,430 focal candidates lost 183 rows to timing, identity or overlap checks and 70 more to six recording exclusions for rounded click collisions. The remaining 1,177 calls form 159 uninterrupted streams across 12 dates. Reconstruct click times on the 100 ns storage grid, then round to milliseconds. This precision does not bound acoustic uncertainty. Resolve abbreviated recording keys with S01, then check onset, count and intervals. The [T-686 tables](../../experiments/galapagos-ocean/extensions/DOMINICA.md) link 1,134 calls and flag 73 possible dual credits. These are local annotations. The analysis cannot independently locate callers, separate echoes or bound arrival times at another whale.

The original series is preserved. The additional publication audit requires every focal call in the scored window to have a verified S01 link without a dual-credit flag. This is a retrospective inclusion check. Both samples remain annotation-level, and missed calls may affect continuity.

The [plan](../../experiments/pause-after-repeats-plan.md) lists the recording dates. Group all tags on the same date. Earlier studies, including [#1159](https://github.com/DenisSergeevitch/whales2human/pull/1159), used related material. No unused dates remain in this comparison. Windows and wearers can recur. Date ranges and omission of the largest date describe sensitivity of the stored scores. They give no confidence interval for independent encounters.

## Reproduce the comparison

From the repository root, use Python 3.11 or later. The first command checks the [date table](../../experiments/pause-after-repeats.csv) with the standard library. The second independently reconstructs the main result from the pinned files outside the clone using [the same script](../../experiments/pause-after-repeats.py). Replace the two input paths. The source replay was tested with Python 3.13.11 and NumPy 2.3.5 and SciPy 1.16.3.

```sh
python3 -I experiments/pause-after-repeats.py
python3 -I experiments/pause-after-repeats.py /data/Results.xlsx /data/sperm-whale-dialogues.csv
```

Expect `original   n=667   dates=12   equal-date=-0.013433   pooled=0.004477`. The reported metric is interaction minus baseline in bits. The external replay checks input digests, event counts and each date against the table. It uses the committed T-686 derivatives. It does not reconstruct sensor traces or rerun every original diagnostic.

[Diamant, Gruber, Gero and Beguš, 2026](../../SOURCES.md#s82r-recording-identifiers) supplied S82R allcodas timing and focal labels. [Sharma et al., 2024](../../SOURCES.md#s01-dominica-dialogues) supplied S01 dialogue times, local roles and linkage, with fieldwork and original annotation by Gero and the Dominica Sperm Whale Project. Project CETI hosts the pinned releases. Use original links only. No separate S82R data license was found. The S01 deposit has CC BY 4.0 terms. See [T-686](../../experiments/galapagos-ocean/extensions/SOURCES.md#dominica) for the derived overlap flags.

## Decision

Retire the extra interaction. Test matched elapsed times across new dates with continuous coverage.

Codex prepared the analysis and wrote a separate source replay. A separate agent checked the original timing and coverage audit. This publication replay checked the date results against the archived analysis. All outcomes were known before publication. There was one primary question, H1. The other five were exploratory follow-ups in the same family.

Related analyses on overlapping material · [H2](https://github.com/DenisSergeevitch/whales2human/pull/1212) · [H3](https://github.com/DenisSergeevitch/whales2human/pull/1213) · [H4](https://github.com/DenisSergeevitch/whales2human/pull/1215) · [H5](https://github.com/DenisSergeevitch/whales2human/pull/1216) · [H6](https://github.com/DenisSergeevitch/whales2human/pull/1217)
