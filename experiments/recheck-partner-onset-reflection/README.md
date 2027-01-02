# T02 · Coda duration and the next marked return

The seven reused S01 dates supplied **18 paired anchors on five dates**. Only 10 anchors on two dates met the five-anchors-per-date rule. The frozen minimum was 60 anchors on four dates. The forward-versus-reflected gain is undefined. With the recorder-time guard there were 14 pairs on five dates, of which five on one date met the date rule.

In the broader direct sample, adding A's same-count duration deviation to the history model reduced error from **0.236891 to 0.225889 log-seconds squared** on 218 scored returns. The fitted association was negative on all six held-date folds, opposite to the frozen prediction. In a post hoc refit excluding the five largest deviations in absolute value, the cue raised error from 0.224109 to 0.228352 and the slopes straddled zero. The directional comparison remains unresolved.

## Coverage and comparison

| Date | Direct returns | Strict paired anchors | Direct returns, time guard | Paired anchors, time guard |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 6 | 0 | 5 | 0 |
| 2014-04-24 | 6 | 1 | 6 | 1 |
| 2014-04-29 | 3 | 0 | 3 | 0 |
| 2015-03-02 | 129 | 5 | 113 | 2 |
| 2015-03-19 | 25 | 5 | 24 | 5 |
| 2015-03-26 | 31 | 4 | 29 | 3 |
| 2015-03-31 | 21 | 3 | 21 | 3 |
| Total | 221 | 18 | 201 | 14 |

Of 3,840 source rows, 1,349 belonged to unselected tags and 243 to excluded REC keys. Of the 2,248 remaining anchors, 366 had enough pre-decision information for the direct forecast. Among those, 145 had no marked B return in the window. Of the 221 marked returns, 128 failed strict adjacency. Only 18 of the 93 remaining direct anchors paired with the 55 strict reflected anchors. Five malformed calls prevented reflection of 848 anchors across affected REC blocks. The exclusions are documented in the full private miss ledger, which the replay recreates from the pinned CSV. No mark was equated with silence.

| Direct calibration | Returns scored | Dates | History MSE | With cue MSE | Gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| Nominal | 218 | 6 | 0.236891 | 0.225889 | +4.64% |
| Time guard | 198 | 6 | 0.244753 | 0.235984 | +3.58% |
| Nominal, without 2 March 2015 | 89 | 5 | 0.225009 | 0.216259 | +3.89% |
| Time guard, without 2 March 2015 | 85 | 5 | 0.222765 | 0.232530 | −4.38% |

The original test-date MSE increased on 24 April 2014 and 19 March 2015 despite the pooled gain. The standardized duration coefficient ranged from −0.073 to −0.045 across the six enhanced fits. All omission and guarded coefficients also had negative signs. The omission of the largest date from the broader direct sample was added after the first score as a descriptive leverage diagnostic. The original selection, models and verdict are unchanged. This diagnostic shows that the broad gain is sensitive to the joint choice of timing guard and date inclusion.

The 20 ms per-endpoint guard illustrates timing sensitivity on the recorder scale. It leaves at most 0.0197 log units of outcome error and up to 0.2827 log units of cue error on the guarded broad panel under that assumed envelope. These are bounds on measurement sensitivity, not intervals for predictive gain. The paired gate precluded its planned date-resampling interval. Individual caller identities, reception, cross-animal propagation times, preceding movement and complete call coverage are unverified. The conditional calibration cannot resolve the symmetric turn-order rival on its own. A future study needs synchronized, continuously annotated calls on independent dates, distinct source assignments, and adequate counts under the same paired opportunity rules before it scores responses.

## Post hoc leverage checks on the nominal direct panel

[@crimeacs’s review](https://github.com/DenisSergeevitch/whales2human/pull/3961#issuecomment-8122750196) identified five returns with an absolute cue greater than 0.5, against a median magnitude of 0.032. The cue is the log duration ratio relative to the same-count reference, so the cutoff corresponds to a ratio above 1.65 or below 0.61. The five cue rows have one-based CSV data indices 515, 626, 657, 1685 and 1992. In row 1992 the first two gaps are more than twice as long as the last two, while the reference has relatively even gaps. Equal click count allows different rhythms.

| Refitted panel | Scored returns | History MSE | With cue MSE | Gain | Cue coefficient range |
| --- | ---: | ---: | ---: | ---: | ---: |
| All nominal returns | 218 | 0.236891 | 0.225889 | +4.64% | −0.0725 to −0.0451 |
| Keep absolute cue at most 0.5 | 213 | 0.224109 | 0.228352 | −1.89% | −0.0004 to +0.0280 |
| Keep absolute cue at most 0.3 | 208 | 0.221279 | 0.225140 | −1.75% | −0.0044 to +0.0216 |

The offline replay uses NumPy seed `3961`. In 300 draws dropping five randomly chosen scored rows without replacement and refitting, the middle 95% of gains was +1.93% to +6.74%. The refits reapply the original date eligibility rule. In 1,000 redraws that permuted just the cue within each scored date, 403 had all six coefficients with the same sign and eight produced a gain at least as large as observed. The six training sets overlap. Cue shuffling breaks its link to the other features and the within-date call sequence, so this is a descriptive reference. Both cutoffs and replay checks were chosen after scoring. They show leverage in the broader direct panel and leave the paired comparison unresolved.

## Inputs and replay

[Registered plan](https://github.com/SeiOkami/whales2human/blob/86fa38c7a0dadd89e6d1db1e7ffefb0e71cf16cf/experiments/recheck-partner-onset-reflection/plan.md) · [S01 source ledger](../../SOURCES.md#s01-dominica-dialogues). The scoring branch ran locally after the first plan was committed. No independent encounters were opened. The input is the Sharma et al. dialogue CSV at CETI revision `7228c8eed2cc27ddd23b74c51aeccec9d762389e`, SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`. Sharma, Gero, Payne, Gruber, Rus, Torralba and Andreas authored the source study with Project CETI and the Dominica Sperm Whale Project. Gero and the Dominica Sperm Whale Project team collected and originally annotated the recordings. The [identical Zenodo release](https://doi.org/10.5281/zenodo.10817697) lists CC BY 4.0. The CSV is external to this contribution.

Use Python 3.11 and NumPy 1.26.4 from a full checkout. Replace the input placeholders with a local copy of the CSV and an external destination for the private case ledger. The scorer checks that removing future marks preserves the issued forecast features. The independent checker reads rational times, reconstructs eligibility in each orientation, and solves the held-date fits by augmented least squares. It verifies 307 nominal and 283 guarded model comparisons, including refits after the largest-date omission.

```sh
python -I experiments/recheck-partner-onset-reflection/score.py INPUT_CSV --cases PRIVATE_CASES_JSON
python -I experiments/recheck-partner-onset-reflection/check.py INPUT_CSV --cases PRIVATE_CASES_JSON
python -B experiments/recheck-partner-onset-reflection/review_checks.py PRIVATE_CASES_JSON
```
