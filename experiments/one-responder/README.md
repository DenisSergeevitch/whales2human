# Recovering a 3 ms change in one direction

[Result and interpretation](../../theories/current/one-responder.md) · [Initial plan](plan.md) · [Reference follow-up](reference-plan.md) · [#4228](https://github.com/DenisSergeevitch/whales2human/pull/4228)

Performed by: @weals-theater with OpenAI Codex. Codex designed the comparison, wrote both numerical implementations and drafted this record. An additional Codex process checked the main pooling from the stored score arrays using the plan alone.

## Replay

Python 3.12.14 and NumPy 2.3.5 were used here. Run at repository root. Start in an empty private output directory. With no arguments the checker constructs a small example and compares two implementations on artificial trains. It also checks a 30 s boundary, a vetoed latest cue, equality at the arrival instant and a four-gap match.

```sh
D=experiments/one-responder
python -BI "$D/check.py"
```

For the data replay set IN to local `clall.txt` and OUT to that private directory outside the repository. Credit [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), Tiago A. Marques's supplement revision `f35af43`, including the Dominica Sperm Whale Project and the other original field and annotation teams. Terms unspecified. The [plan](plan.md) gives the checked input hash. The code reads literal clock definitions and the calibration table from the published files or their local Git objects in a sparse checkout. It does not import the source studies. No external files or timing rows are distributed.

```sh
python -BI "$D/scores.py" "$IN" "$OUT" --jobs 3
python -BI "$D/report.py" "$OUT"
python -BI "$D/check.py" "$IN" "$OUT"
python -BI "$D/references.py" "$IN" "$OUT" --jobs 3
python -BI "$D/reference_report.py" "$OUT"
python -BI "$D/reference_check.py" "$IN" "$OUT"
```

The first command includes both stages. They can also run separately with `--stage primary` followed by `--stage rebuild`. The commands overwrite only their own outputs. The additional reference comparison reuses the first eight seeds and its own per-block checkpoints. Use a fresh directory if any rule, program or input changes. The primary numerical scores took 53 s here and the first eight reference rebuilds took another 145 s. Runtime depends on hardware.

## Frozen-reference decision

The original 11 pair comparisons on eight dates contributed 711,686 marks counted across paired streams, 30,208 vetoed marks and 608,200 eligible listener anchors before alignment with a partner. A record can contribute to multiple pair comparisons. The extension sets aside the day contributing four comparisons, retaining exactly one pair per date and the four originally designated dates. For [the published test](../next-click-plan.md) the two directional comparisons have separately sampled clock shifts. For the new methods the shift of the first direction is negated on the reverse, as in the paired-clock constraint of [#3895](https://github.com/DenisSergeevitch/whales2human/pull/3895).

Our three cumulative gates are rank ≤2 against 216 displaced controls on all dates, then rank ≤10 after every single omission as well, then rank ≤10 on the four designated dates too. No reference or trial was undefined. All thresholds come from the [plan](plan.md).

| Comparison | Trials | All dates | Also omissions | All three |
| --- | ---: | ---: | ---: | ---: |
| Original, eight dates | 40 | 40 | 40 | 38 |
| Carry the veto, eight dates | 40 | 40 | 40 | 36 |
| Carry the veto, seven dates | 40 | 40 | 40 | 36 |
| Seven dates, opposite shifts, two active scores | 40 | 39 | 36 | 36 |
| One active, average | 5,120 | 3,125 | 2,401 | 2,038 |
| One active, given side | 5,120 | 4,174 | 3,620 | 3,425 |
| One active, maximum | 5,120 | 3,760 | 2,705 | 2,435 |

The mean over two active scores is the matched benchmark. The inactive-side score is recomputed from the same modified pair, including the reverse score's new cue times. The loss of 50.195 points met the registered 15-point criterion and its paired 95% resampling interval [38.476, 62.442] excludes zero. The 128 assignments are exhaustive counterfactuals within each seed. They do not multiply the effective sample size by 128.

* Complete recoveries per assignment, minimum / median / maximum. Mean 8 / 15.5 / 24, given side 18 / 27 / 35 and maximum 9 / 19 / 29. Respectively 0, 16 and 0 assignments reached 32 of 40.
* Among 3,125 all-date passes of the mean, failure counts for each of the seven individual omissions were 10, 20, 30, 34, 47, 103 and 603, sorted. Omitting one influential day often defeats the test. A seed-assignment cell may fail on several omissions.
* The given side gained 27.090 percentage points over pooling. Choosing the larger score gained 7.754 points. To pay for selection, we choose the larger direction again in each control column. Across seven dates the correct-side selection fractions were 53.75%, 70%, 71.25%, 76.25%, 81.25%, 87.5% and 93.75%, sorted.
* Unchanged trains at randomly displaced alignments passed 1/256 times for the mean and 4/256 for the maximum. Using a given direction, 213/32,768 seed-assignment decisions passed. None reached the 5% warning level. These conditional background checks cannot establish a false-positive rate in a population.

**Why pooling can fail.** In the artificial example, control scores for two directions take all four pairs of ±1 equally often, identically on seven dates. A trial scoring 1.5 on both sides ranks first. With 1.5 on one side and zero on the other, the mean is 0.75. The 54 controls with both signs positive beat it, for rank 55. The given side and the calibrated maximum both rank first here.

## Rebuilding the comparison

The original sensitivity check used only seeds 0 through 7. Rebuilding the 216 controls on each modified pair and centring them at its displaced offset reduced mean-arm passes from 525 to 304 of 1,024. Of these decisions 237 were lost and 16 gained. With a given receiver the corresponding counts were 774 and 685, with 115 lost and 26 gained. No abstentions. Seeing that drop motivated the [additional plan](reference-plan.md).

In F the reference is frozen on the original recordings at the original 216 displacements. In C the reference centre moves with the planted pairing while the recordings stay unaltered. P uses the same centre as C and the modified pair in both directions. Each rebuild recomputes the directional standardization, thresholds and reference pairing. Every entry below counts complete decisions. No comparison abstained.

| Reference | Two active scores, of 40 | Mean, of 5,120 | Given, of 5,120 | Maximum, of 5,120 | Mean on remaining 32 seeds, of 4,096 |
| --- | ---: | ---: | ---: | ---: | ---: |
| F, original | 36 | 2,038 | 3,425 | 2,435 | 1,513 |
| C, moved centre | 38 | 1,742 | 3,216 | 2,129 | 1,443 |
| P, actual planted pair | 38 | 1,712 | 3,236 | 2,238 | 1,408 |

On the remaining 32 seeds F−C was 1.71 percentage points [−2.93, +6.49] and C−P was 0.85 [−2.91, +5.05]. The difference of those losses was 0.85 [−6.15, +7.86]. The total F−P was **2.56 [−2.37, +7.81]**, below the prespecified 10-point requirement. The initial eight seeds overstated this extra drop. Its attribution stays unresolved. With zero amplitude the pooled mean passed 0 of 40 trials at both centres, and the maximum passed 1 of 40 at both. With a given side the counts were 50 and 39 of 5,120.

[Complete output](checks.txt) includes every gate on the 40 seeds and the remaining 32. The 504 additional reference blocks took 889 s on this machine with three processes.

## Independent checks

A separate reader and a forward-moving arrival pointer recomputed 28 raw scores on seed zero, covering both possible receivers and both directions for every retained day. The maximum absolute difference was 2.36 × 10⁻⁹. Direct sums and sorted controls agreed on 457,712 ranks. An initial checker parsed a trailing space in the public offset table as an empty number. Stripping that field fixed the checker before any score comparison. An independently written aggregation from the numerical scores also recovered 38, 36, 36, 2,038, 3,425 and 2,435 complete decisions in the respective historical, corrected, matched and one-sided comparisons.

In the reference follow-up, direct sorting agreed on 509,400 rank entries and on the decisions for the first eight seeds already calculated. The maximum absolute error among 168 raw control scores on the first additional seed was 9.85 × 10⁻⁸, narrowly within the 10⁻⁷ check. As a roundoff diagnostic, evaluating the two delay subtractions in the same order during propagation reduced this to 1.33 × 10⁻¹⁴. The original independent evaluation is retained. The resampling endpoints were also recomputed from integer decision counts.

There is no new observed-clock timing test in this study. Comparisons are conditional on the original input, observed veto, assumed delay law and fixed recurrence. A reserved positive control with known direction would test whether the same sensitivity transfers.
