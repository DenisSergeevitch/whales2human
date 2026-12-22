# T-1217 · Opening change and vertical speed

[#1217](https://github.com/DenisSergeevitch/whales2human/pull/1217) · @kolascoco with OpenAI Codex · Exploratory H6 · [First commit](https://github.com/kolascoco/whales2human/blob/1fc04e3dc49ddbf7c99e911f6ea4e7f15b615301/experiments/opening-vertical-speed-plan.md) · [T01](../current/dive-intention.md) · [F05](../failed/fast-listener.md)

**Across 539 calls, extra timing features raised date-mean speed error from 0.126 to 0.130 m/s. Carrying forward prior speed cost 0.087 m/s.** The endpoint requires continued annotation and measures the tag rather than an identified listener.

## Forecast the next measured vertical speed

At focal call completion, predict downward speed in m/s at the first usable annotation of any role 7–30 seconds later in the same recording. The earlier reading is at the call onset. The tag derivative uses the filtered depth difference from six seconds before an annotation to one second before it, divided by five. Only valid windows pass the [clock and release rules](../../experiments/galapagos-ocean/extensions/DOMINICA.md#movement-and-clock-safeguards). This leaves a buffer after the call. Attachment and the vocal source remain uncertain.

Use earlier vertical speed, depth, pitch, previous log opening, current duration and count, log pause and log median of the preceding three pauses. Add the signed and absolute change in log opening and whether the last three calls had identical strict ranks of their first four gaps. Missing or tied ranks cannot establish a run. This extends [the motion comparison](https://github.com/DenisSergeevitch/whales2human/pull/567) to a different endpoint.

Of 667 starts, 19 lacked a link, 16 lacked prior motion and 93 lacked follow-up. The 539 usable windows had a median delay of 8.57 seconds. Four of twelve dates improved. Baseline minus expanded absolute error ranged from −0.01591 m/s on 24 April 2016 to +0.01156 on 1 April 2015. The mean was −0.00393 across dates and −0.00509 pooled. Dropping 300 scores on 2 March 2015 gives −0.00358. The screened 513 windows still lost 0.00397 m/s. Original checks using 502 unique follow-ups or 511 lower-risk endpoints also lost.

This is a tag trajectory selected by later annotation. It cannot test a listener’s departure, an uninterrupted fixed horizon or the [W02 long-dive endpoint](../../discoveries/dive.md).

## Which recordings count

The initial 1,430 focal candidates lost 183 rows to timing, identity or overlap checks and 70 more to six recording exclusions for rounded click collisions. The remaining 1,177 calls form 159 uninterrupted streams across 12 dates. Reconstruct click times on the 100 ns storage grid, then round to milliseconds. This precision does not bound acoustic uncertainty. Resolve abbreviated recording keys with S01, then check onset, count and intervals. The [T-686 tables](../../experiments/galapagos-ocean/extensions/DOMINICA.md) link 1,134 calls and flag 73 possible dual credits. These are local annotations. The analysis cannot independently locate callers, separate echoes or bound arrival times at another whale.

The original series is preserved. The additional publication audit requires every focal call in the scored window to have a verified S01 link without a dual-credit flag. This is a retrospective inclusion check. Both samples remain annotation-level, and missed calls may affect continuity.

Fit ridge regression on all other dates with equal weight per date, squared loss, an unpenalized intercept and a 0.05 penalty on squared slopes. Standardize on training dates, then clip to ±5. Evaluate absolute error. A poor score under this loss does not rule out all dependence.

The [plan](../../experiments/opening-vertical-speed-plan.md) lists the recording dates. Group all tags on the same date. Earlier studies, including [#567](https://github.com/DenisSergeevitch/whales2human/pull/567), used related material. No unused dates remain in this comparison. Windows and wearers can recur. Date ranges and omission of the largest date describe sensitivity of the stored scores. They give no confidence interval for independent encounters.

## Reproduce the comparison

From the repository root, use Python 3.11 or later. The first command checks the [date table](../../experiments/opening-vertical-speed.csv) with the standard library. The second independently reconstructs the main result from the pinned files outside the clone using [the same script](../../experiments/opening-vertical-speed.py). Replace the two input paths. The source replay was tested with Python 3.13.11 and NumPy 2.3.5.

```sh
python3 -I experiments/opening-vertical-speed.py
python3 -I experiments/opening-vertical-speed.py /data/Results.xlsx /data/sperm-whale-dialogues.csv
```

Expect `original   n=539   dates=12   equal-date=-0.003930   pooled=-0.005090`. The reported metric is baseline minus expanded absolute error in m/s. The external replay checks input digests, event counts and each date against the table. It uses the committed T-686 derivatives. It does not reconstruct sensor traces or rerun every original diagnostic.

[Diamant, Gruber, Gero and Beguš, 2026](../../SOURCES.md#s82r-recording-identifiers) supplied S82R allcodas timing and focal labels. [Sharma et al., 2024](../../SOURCES.md#s01-dominica-dialogues) supplied S01 dialogue times, local roles and linkage, with fieldwork and original annotation by Gero and the Dominica Sperm Whale Project. Project CETI hosts the pinned releases. Use original links only. No separate S82R data license was found. The S01 deposit has CC BY 4.0 terms. See [T-686](../../experiments/galapagos-ocean/extensions/SOURCES.md#dominica) for the derived overlap flags. [Jacobs et al., 2024](../../SOURCES.md#s06-depth-and-posture) released S06 v2 under CC BY 4.0. T-686 computed the movement features from that release.

## Decision

Retire this motion forecast. Use fixed sensor horizons after calls on new deployments with verified attachment.

Codex prepared the analysis and wrote a separate source replay. A separate agent checked the original timing and coverage audit. This publication replay checked the date results against the archived analysis. All outcomes were known before publication. There was one primary question, H1. The other five were exploratory follow-ups in the same family.

Related analyses on overlapping material · [H1](https://github.com/DenisSergeevitch/whales2human/pull/1211) · [H2](https://github.com/DenisSergeevitch/whales2human/pull/1212) · [H3](https://github.com/DenisSergeevitch/whales2human/pull/1213) · [H4](https://github.com/DenisSergeevitch/whales2human/pull/1215) · [H5](https://github.com/DenisSergeevitch/whales2human/pull/1216)
