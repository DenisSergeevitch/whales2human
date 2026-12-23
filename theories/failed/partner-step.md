# T-1215 · Partner timing

[#1215](https://github.com/DenisSergeevitch/whales2human/pull/1215) · @kolascoco with OpenAI Codex · Exploratory H4 · [First commit](https://github.com/kolascoco/whales2human/blob/f3387e743a008bb3489db9a33009842a8fe9f3b0/experiments/partner-step-plan.md) · [T02](../current/shared-rhythm.md) · [Inside the opening](../failed/inside-opening.md)

**Across 413 exchanges, adding the other role’s change and pause raised mean absolute log error from 0.1416 to 0.1463. Copying scored 0.1084.** Common activity and retrospective role assignments prevent a listener claim.

## Predict the next opening at B’s first click

For target role B, predict the log ratio of the new opening to B’s previous opening. Use B’s previous log opening, previous signed change, log pause, annotation count in the preceding five seconds and log delay since A ended. Add the other role’s signed log change and log pause. This differs from [the 65-triplet test](https://github.com/DenisSergeevitch/whales2human/pull/1161), which changed which interval was identified as the opening.

Lower absolute error is better. Baseline minus expanded error was −0.004639 across dates and −0.001277 pooled. Only three of twelve dates improved. Gains ranged from −0.042290 on 24 April 2014 (one target) to +0.005324 on 19 March 2015 (27 targets). Dropping the 176 scores from 2 March 2015 gives −0.005033. The copying forecast used zero log change.

The original checks found losses in both alternating (210) and overlapping (203) starts. Adding A’s preceding repetition also lost on 307 usable histories. The real timing narrowly beat a cyclic shift within the same recording and role on 381 targets and a same-tag other-recording match on 344, by about 0.0018 each. Both subsets still favored the baseline. Substitutes could come from later times, so those comparisons are offline diagnostics.

## Which recordings count

The initial 1,430 focal candidates lost 183 rows to timing, identity or overlap checks and 70 more to six recording exclusions for rounded click collisions. The remaining 1,177 calls form 159 uninterrupted streams across 12 dates. Reconstruct click times on the 100 ns storage grid, then round to milliseconds. This precision does not bound acoustic uncertainty. Resolve abbreviated recording keys with S01, then check onset, count and intervals. The [T-686 tables](../../experiments/galapagos-ocean/extensions/DOMINICA.md) link 1,134 calls and flag 73 possible dual credits. These are local annotations. The analysis cannot independently locate callers, separate echoes or bound arrival times at another whale.

For the two-role comparison use S01 seconds and the stricter credit flags. Among 3,088 role 1 or 2 starts, exclude 1,159 short histories, 768 with the wrong order, 462 incomplete or tied arrivals, 14 delays over ten seconds and 272 failed continuity or quality checks. Do not bridge third roles or ambiguous marks. Require consecutive accepted focal records. The latest A starts after the previous B starts and finishes strictly before B on this recorder. Earlier A and B histories are complete when scoring B. Shared bouts, unobserved activity, prior motion and propagation remain unresolved. Abstain on all identified-recipient claims.

Fit ridge regression on all other dates with equal weight per date, squared loss, an unpenalized intercept and a 0.05 penalty on squared slopes. Standardize on training dates, then clip to ±5. Evaluate absolute error. A poor score under this loss does not rule out all dependence.

The [plan](../../experiments/partner-step-plan.md) lists the recording dates. Group all tags on the same date. Earlier studies, including [#1161](https://github.com/DenisSergeevitch/whales2human/pull/1161), used related material. No unused dates remain in this comparison. Windows and wearers can recur. Date ranges and omission of the largest date describe sensitivity of the stored scores. They give no confidence interval for independent encounters.

## Reproduce the comparison

From the repository root, use Python 3.11 or later. The first command checks the [date table](../../experiments/partner-step.csv) with the standard library. The second independently reconstructs the main result from the pinned files outside the clone using [the same script](../../experiments/partner-step.py). Replace the two input paths. The source replay was tested with Python 3.13.11 and NumPy 2.3.5.

```sh
python3 -I experiments/partner-step.py
python3 -I experiments/partner-step.py /data/Results.xlsx /data/sperm-whale-dialogues.csv
```

Expect `original   n=413   dates=12   equal-date=-0.004639   pooled=-0.001277`. The reported metric is baseline minus partner absolute log error. The external replay checks input digests, event counts and each date against the table. It uses the committed T-686 derivatives. It does not reconstruct sensor traces or rerun every original diagnostic.

[Diamant, Gruber, Gero and Beguš, 2026](../../SOURCES.md#s82r-recording-identifiers) supplied S82R allcodas timing and focal labels. [Sharma et al., 2024](../../SOURCES.md#s01-dominica-dialogues) supplied S01 dialogue times, local roles and linkage, with fieldwork and original annotation by Gero and the Dominica Sperm Whale Project. Project CETI hosts the pinned releases. Use original links only. No separate S82R data license was found. The S01 deposit has CC BY 4.0 terms. See [T-686](../../experiments/galapagos-ocean/extensions/SOURCES.md#dominica) for the derived overlap flags.

[T-1264](partner-loss-audit.md) refit this comparison with absolute loss on S01 rows alone. The partner terms still did not pass.

## Decision

Retire this partner forecast. Test a fixed update on new synchronized recordings with independent caller locations.

Codex prepared the analysis and wrote a separate source replay. A separate agent checked the original timing and coverage audit. This publication replay checked the date results against the archived analysis. All outcomes were known before publication. There was one primary question, H1. The other five were exploratory follow-ups in the same family.

Related analyses on overlapping material · [H1](https://github.com/DenisSergeevitch/whales2human/pull/1211) · [H2](https://github.com/DenisSergeevitch/whales2human/pull/1212) · [H3](https://github.com/DenisSergeevitch/whales2human/pull/1213) · [H5](https://github.com/DenisSergeevitch/whales2human/pull/1216) · [H6](https://github.com/DenisSergeevitch/whales2human/pull/1217)
