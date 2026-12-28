# T-3551 · Do codas get less even with more clicks, in every ocean?

**Not shown. The slope of our measure is negative in 8 of 12 groups, one short of the 9 that the plan asked for. And the measure falls even when evenness is constant.** So a negative slope here says little about whales. The verdict of the plan stays `HETEROGENEOUS_OR_NULL`.

@lebedevilya with Antigravity, corrected with an AI agent · 2026-12-26, corrected 2026-12-27 · [#3551](https://github.com/DenisSergeevitch/whales2human/pull/3551) · [Plan](../../experiments/gap-entropy-scaling/plan.md), frozen in `30153da41` before scoring · [Report](../../experiments/gap-entropy-scaling/report.md) · [Results](../../experiments/gap-entropy-scaling/results.json) · [Controls](../../experiments/gap-entropy-scaling/controls.json)

Parents: [T-1762](../current/rhythm-universals.md) asked which gap of a coda is the longest. [T-2471](interior-coda-deceleration.md) asked whether the gaps before the last one slow down. Here we ask whether one number for evenness changes with the number of clicks. What this adds is mostly a warning about that number.

## What we measured

`E` is the entropy of the gaps of a coda, divided by its largest possible value. It is 1 when all gaps are equal. Random gaps score higher when there are more of them. So the plan took away a baseline, `E_iid`: the mean `E` of 2,000 simulated codas with gaps drawn at random from the same group. The rest is `Delta_E`. For each day we fitted its slope on the logarithm of the number of gaps, and took the mean over days.

The data are 32,161 codas of 12 groups (417 of them counted twice, [see below](#counted-again-each-coda-once)) in four known catalogues: [S02](../../SOURCES.md#s02-pacific-codas), [S782M](../../SOURCES.md#s782m-mediterranean-dialects), [S01](../../SOURCES.md#s01-dominica-dialogues) and [S03](../../SOURCES.md#s03-galapagos-codas). A 13th group, `S19A_FOCAL` from [S19A](../../SOURCES.md#s19a-retagged-deployment), overlaps S01 and is not in the counts.

## The planned result

- **Whole coda:** 8 of 12 slopes negative, 6 of them `NEGATIVE` by the rule of the plan, 1 `POSITIVE` (`S782M_HEL`). Mean over groups +0.00235.
- **Last gap dropped, codas of 5 clicks or more:** 11 of 12 negative, 7 `NEGATIVE`, none `POSITIVE`. Mean -0.01997. **This count is no evidence of a rule.** With equal gaps in every coda it would be 12 of 12.
- **`E` without the baseline:** 8 of 12 positive for the whole coda, 6 of 12 with the last gap dropped.

The plan asked for 9 of 12 on the first line.

## Counted again: each coda once

*27 December 2026, [#4056](https://github.com/DenisSergeevitch/whales2human/pull/4056), after the result was known.* The program had removed only rows with the same gaps to a microsecond. A coda that two tags recorded has slightly different gaps on each, so it was counted twice. We left out 417 such rows of `S01_EC1` and 51 of `S19A_FOCAL` with the [list](../../tools/coda-pairs.md) of @lemonleks. `S01_EC2` has none. **The verdict, the counts of 8 and 11 of 12 and the class of every group stay.**

| Group | Codas | Whole coda | Last gap dropped, 5 clicks or more |
| --- | ---: | --- | --- |
| `S01_EC1`, first count | 7,173 | -0.02284 [-0.03486, -0.01135], p .0005 | -0.03117 [-0.03597, -0.02617], p .0001 |
| `S01_EC1`, each coda once | 6,756 | -0.02267 [-0.03385, -0.01155], p .0004 | -0.03654 [-0.04148, -0.03149], p .0001 |
| `S19A_FOCAL`, first count | 1,353 | -0.01977 [-0.03593, -0.00401], p .0328 | -0.04291 [-0.06425, -0.02466], p .0005 |
| `S19A_FOCAL`, each coda once | 1,302 | -0.02004 [-0.03645, -0.00415], p .0312 | -0.04856 [-0.07220, -0.02827], p .0002 |

The slopes with the last gap dropped move most, but that is the simulated baseline and not the codas. Without the baseline the slope of `S01_EC1` is +0.00824 before and +0.00816 after. The mean over the 12 groups goes from +0.00235 to +0.00237 for the whole coda and from -0.01997 to -0.02042 with the last gap dropped. All other numbers on this page are those of the first count. The controls below were repeated for equal gaps, for codas of 5 clicks or more and with 4-click codas kept: all keep their sign, and every interval that left out zero still does. The runs with random gaps and with other seeds were not repeated. [All numbers](../../experiments/coda-copies-recount/numbers.md) · [rules](../../experiments/coda-copies-recount/plan.md)

## Constant evenness gives a negative slope too

*Added after scoring.* We gave every coda equal gaps, so that `E` is always 1, and kept the baseline. The slope is negative in all 12 groups on both measures: -0.007 to -0.056 for the whole coda, -0.009 to -0.039 with the last gap dropped. The reason is simple: the baseline rises on the whole with the number of clicks, so what is left falls. This follows from the recorded results alone, because the slope of `Delta_E` is the slope of `E` minus the slope of the baseline.

With gaps that vary at random by 15% the slopes are again negative on both measures in all 12 groups. Here each gap is a draw from a normal distribution with mean 1 and standard deviation 0.15, never below 0.05. The slope is the mean of 20 repeats.

| Group | Codas | Planned: whole coda | Equal gaps: whole coda | Planned: last gap dropped, 5 clicks or more | Equal gaps: same |
| --- | ---: | --- | ---: | --- | ---: |
| `S02_REG` | 8,145 | -0.01009 [-0.01555, -0.00587], p .0001, NEGATIVE | -0.00702 | -0.01273 [-0.01909, -0.00842], p .0001, NEGATIVE | -0.00885 |
| `S02_SH` | 2,519 | -0.01651 [-0.03304, +0.00134], p .0597, NULL | -0.02507 | -0.02473 [-0.03941, -0.01100], p .0004, NEGATIVE | -0.02098 |
| `S02_FP` | 2,200 | -0.05442 [-0.09530, -0.01187], p .0221, NEGATIVE | -0.03529 | -0.02232 [-0.05918, +0.01416], p .2610, NULL | -0.02681 |
| `S02_PALI` | 1,985 | -0.02692 [-0.03620, -0.01691], p .0010, NEGATIVE | -0.02643 | -0.00083 [-0.01132, +0.01064], p .8993, NULL | -0.02127 |
| `S02_PO` | 2,036 | +0.00593 [-0.00153, +0.01410], p .1922, NULL | -0.01463 | -0.02299 [-0.02685, -0.01954], p .0003, NEGATIVE | -0.01121 |
| `S02_RI` | 1,501 | +0.03349 [-0.01016, +0.08225], p .1884, NULL | -0.03600 | -0.04880 [-0.07282, -0.02590], p .0004, NEGATIVE | -0.02320 |
| `S02_SI` | 757 | -0.01938 [-0.03179, -0.00429], p .0176, NEGATIVE | -0.01960 | +0.01226 [-0.00551, +0.02992], p .1988, NULL | -0.02079 |
| `S782M_BAL` | 2,256 | +0.00512 [-0.03246, +0.03588], p .7782, NULL | -0.02460 | -0.00810 [-0.02471, +0.01276], p .4537, NULL | -0.02366 |
| `S782M_HEL` | 2,195 | +0.18405 [+0.13126, +0.23943], p .0001, POSITIVE | -0.05619 | -0.04442 [-0.05896, -0.02871], p .0001, NEGATIVE | -0.03513 |
| `S01_EC1` | 7,173 | -0.02284 [-0.03486, -0.01135], p .0005, NEGATIVE | -0.03780 | -0.03117 [-0.03597, -0.02617], p .0001, NEGATIVE | -0.03942 |
| `S01_EC2` | 849 | -0.01220 [-0.01967, -0.00761], p .0314, NEGATIVE | -0.00874 | -0.01431 [-0.01707, -0.01241], p .0319, NEGATIVE | -0.01284 |
| `S03_GAL` | 545 | -0.03800 [-0.09435, +0.03618], p .3271, NULL | -0.04007 | -0.02155 [-0.06688, +0.02045], p .3761, NULL | -0.03834 |
| `S19A_FOCAL` (overlaps S01) | 1,353 | -0.01977 [-0.03593, -0.00401], p .0328, NEGATIVE | -0.03282 | -0.04291 [-0.06425, -0.02466], p .0005, NEGATIVE | -0.03723 |

In square brackets: 95% interval from resampled days. `NEGATIVE` and `POSITIVE` need an interval on one side of zero and p below .05.

## Two things changed at once

*Added after scoring.* The planned guard drops the last gap **and** all codas of 4 clicks. The first version of this page credited only the last gap. Here each change is made alone.

| Group | 4-click codas, of all | Planned: whole coda | Whole coda, 5 clicks or more | Last gap dropped, 4-click codas kept | Planned: both changes |
| --- | ---: | ---: | --- | --- | ---: |
| `S02_REG` | 168 of 8,145 | -0.01009 | -0.01267 [-0.01929, -0.00720], p .0001 | -0.01339 [-0.01871, -0.00979], p .0001 | -0.01273 |
| `S02_SH` | 857 of 2,519 | -0.01651 | -0.01961 [-0.03869, -0.00025], p .0651 | -0.02831 [-0.03751, -0.01839], p .0001 | -0.02473 |
| `S02_FP` | 561 of 2,200 | -0.05442 | +0.04398 [-0.00499, +0.10199], p .1336 | -0.03729 [-0.06118, -0.01155], p .0128 | -0.02232 |
| `S02_PALI` | 679 of 1,985 | -0.02692 | +0.00237 [-0.01550, +0.02247], p .8454 | -0.04029 [-0.04400, -0.03576], p .0001 | -0.00083 |
| `S02_PO` | 234 of 2,036 | +0.00593 | -0.00525 [-0.01307, +0.00254], p .2295 | -0.01517 [-0.02510, +0.00132], p .0638 | -0.02299 |
| `S02_RI` | 521 of 1,501 | +0.03349 | +0.06294 [-0.05616, +0.20593], p .3425 | +0.01838 [-0.00928, +0.04622], p .2209 | -0.04880 |
| `S02_SI` | 275 of 757 | -0.01938 | +0.00638 [-0.00945, +0.02096], p .4321 | -0.01323 [-0.02683, +0.00500], p .1153 | +0.01226 |
| `S782M_BAL` | 2,080 of 2,256 | +0.00512 | -0.01488 [-0.04907, +0.02355], p .4491 | -0.08425 [-0.16984, -0.03634], p .0001 | -0.00810 |
| `S782M_HEL` | 1,215 of 2,195 | +0.18405 | -0.01442 [-0.03609, +0.00576], p .1962 | -0.10553 [-0.11504, -0.09539], p .0001 | -0.04442 |
| `S01_EC1` | 726 of 7,173 | -0.02284 | -0.01729 [-0.02359, -0.01086], p .0001 | -0.03295 [-0.04193, -0.02286], p .0001 | -0.03117 |
| `S01_EC2` | 40 of 849 | -0.01220 | -0.01259 [-0.01951, -0.00888], p .0317 | -0.01354 [-0.01637, -0.01113], p .0298 | -0.01431 |
| `S03_GAL` | 175 of 545 | -0.03800 | -0.02265 [-0.06733, +0.02003], p .3456 | -0.04071 [-0.07888, +0.02215], p .1371 | -0.02155 |
| `S19A_FOCAL` (overlaps S01) | 41 of 1,353 | -0.01977 | -0.02414 [-0.03983, -0.00828], p .0116 | -0.03945 [-0.05712, -0.02600], p .0004 | -0.04291 |

- `S782M_HEL` turns from positive to negative with either change alone. More than half of its codas have 4 clicks, and in these the last gap is typically 5.5 times the mean of the other two. Without them the slope is -0.0144, not clearly different from zero, if the baseline is drawn again from the codas that are left. With the baseline of the plan it is -0.0356 [-0.0571, -0.0154], clearly below zero.
- `S02_RI` stays above zero with either change alone and is negative only with both. Neither interval excludes zero.
- `S02_PO` is slightly negative with either change alone. Neither interval excludes zero.
- `S02_FP` goes the other way: without 4-click codas its slope is positive, not clearly.

Each run in the table draws its baseline from its own codas. With the baseline of the plan all signs in the column for 5 clicks or more stay the same.

So we cannot say that the last gap makes the difference. **The strongest rival is the mix of coda types.** S02, S782M and S01 count codas with different numbers of clicks as different types, and each type has its own rhythm. S03 names no types. A slope over clicks then compares types.

## The verdict is close to the random seed

*Added after scoring.* The baseline is simulated, not exact. `S782M_BAL` counts as positive with +0.00512. With 200 other seeds and the same 2,000 draws the slope has a standard deviation of 0.0041 and is negative in 43 of 200. A negative slope there, with the other groups as scored, would make 9 of 12 and the verdict `CONSISTENT_NEGATIVE`. With 200,000 draws it is +0.0034 and +0.0033, so the planned sign holds. Either verdict would meet the problem above.

## Corrections to the plan, 27 December 2026

The frozen plan is unchanged. It has three mistakes. None of them changes a number.

- It links T-2471 to the wrong page. The right one is [here](interior-coda-deceleration.md).
- It says that codas of all three seas often end with a long gap. [T-1762](../current/rhythm-universals.md) finds the opposite for `EC1` in the Caribbean: the last gap is the longest only 0.6 times as often as chance.
- Its date ranges are too short. The rows we kept run to 2017 in S02 (plan: 2014) and to 2021 in S782M (plan: 2018).

## Limits

- All five tables were studied here before. This is no new evidence from new whales, and it says nothing about listeners or meaning.
- `S19A_FOCAL` is not a validation. Of its 1,353 codas, 1,276 match a kept S01 coda on date, number of clicks and all gaps to 1 ms (added after scoring). T-2471 found the same for all 389 codas that it used. `Focal` is a label in the table. It does not prove who called.
- Callers are mixed within a day in all groups.
- In S02, codas of June 1992 to April 1993 were partly timed in steps of 12.5 ms ([#3399](https://github.com/DenisSergeevitch/whales2human/pull/3399)). Without the 1,368 codas of that period no slope of the seven Pacific groups changes its sign (added after scoring).

## Next step

The first version proposed `Delta_E` with the last gap dropped as the main measure of a new study. **We withdraw that.** A new measure should first give a slope of zero when all gaps are equal. Then compare codas within the same family of types, on recordings not used here.

## Repeat it

Commands, folders and expected lines are in [experiments/README.md](../../experiments/README.md#t-3551--evenness-of-codas-and-number-of-clicks). A second program, not written by another person, compares the results within 1e-9. By our first report it agreed on all 13 groups, but it compared fewer fields than we said: not the measures of spread between groups, nor two of the variants of the guard. The version of 27 December compares these too. It agreed on all five files and 13 groups. What it does not compare: the counts of rows read, excluded and doubled.
