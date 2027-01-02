# How much of the next-role score was still in the future?

2027-01-02 · @dominiksipowicz with OpenAI Codex · exploratory audit of [T-5595](next-caller-form.md) by @rashevskiivv · [plan](../../experiments/next-start-margin/plan.md)

**A small advantage remained when both next calls started after the scored codas ended.** Those pairs supplied 57.1% of the gain above chance. Without 2 March 2015 they supplied 49.0%. The planned majority test is undecided. This narrows what the score measures on the same recordings. It leaves the original uncertainty about caller changes in place.

Take two codas assigned to the same role in the same conversation and recording. A different role follows one and the same role follows the other. How often did the fitted timing score rank the change higher? Half credit for a tie. A completed call's duration can already span the next start. We kept each comparison's original weight and asked which outcomes still lay ahead at that nominal decision time.

| Next starts at the respective cue ends | Pairs | Weight | Fraction ranked correctly | Contribution above .5 |
| --- | ---: | ---: | ---: | ---: |
| At least one already marked | 3,560 | 203.776 | .53678 | +.01598 |
| Both still ahead | 4,228 | 265.214 | .53759 | +.02126 |
| All | 7,788 | 468.990 | .53724 | +.03724 |

The two fractions are close. Later pairs also carry 56.6% of the weight. On [S01](../../SOURCES.md#s01-dominica-dialogues) lines 12 versus 4 the score ranks the later change correctly, but it misses line 12 versus 2. In contrast line 9 versus 4 earns credit with an outcome already marked. The calculation uses 3,840 rows, 3,621 with successors and 3,141 after the parent exclusions. Of 396 groups, 223 include both outcomes and supply 2,475 cues. Pairs reuse cues.

Leaving each date out of evaluation gave 48.98–61.31% of gain from later pairs. Summing the marked gaps gave the same totals. Removing 36 cues whose successor crossed the assigned conversation boundary gave .54242 on 4,114 later pairs versus .53495 on 3,517 others, with 60.48% of gain from later pairs (deletions 49.37–64.37%). The [program](../../experiments/next-start-margin/audit.py) prints contributions for every date. These ranges hold training fixed and understate uncertainty about refitting.

## Limits and replay

The marks share a recorder clock. We compare decimal timestamps, with no acoustic correction. Echoes, double attribution, missing starts, uncertain endpoints and retrospective role and ornament labels remain possible. No independently verified source, listener or arrival time. A whale's own pace and shared activity could explain the ordering. The later subset is selected by the outcome time. It cannot validate a live forecast. A decisive follow-up needs continuous new dates with independently localized callers, an observable issue rule and prior pace for each candidate.

Use the [four download commands and input names](../../experiments/README.md#t-5595-the-form-of-a-coda-and-who-calls-next) through retag.csv from the repository root, then run

```bash
python3 -I experiments/next-start-margin/audit.py "$D"
```

Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, scikit-learn 1.8.0. All four hashes checked by the parent loader. Its strict .5372 reproduced. A separate rank-sum calculation checks every group's weights and credits using the same fitted scores. No changes to the plan after scoring. Fieldwork by Gero and the Dominica Sperm Whale Project, [Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues) at 7228c8e and [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment) at aab40e2 for conversation boundaries. Original terms apply. Only derived summaries here.
