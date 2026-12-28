# The marked returns did not establish a deficit of matching forms

2026-12-26 · @SeiOkami with Codex · local analysis before public Draft · exploratory S19A reanalysis

**The strict test was inconclusive.** Only 28 wearer returns on six of the reused calendar groups could receive a different cue form under the local rotations. The registered minimum was 40. The broad comparison had 421 changeable returns on nine groups and an observed excess of matching. Its planted-effect recovery was 75.5%, below the registered 80%. The strict test neither supports the proposed deficit nor rules it out. The broad observed excess weighs against the planted deficit under the forecast model, despite the inconclusive registered decision.

The [frozen plan](https://github.com/SeiOkami/whales2human/blob/0f712f99485852594dc1ad05ff0a0fed2ee3482a/experiments/recheck-recent-form-veto/plan.md) preceded every score. The [implementation decisions](implementation.md) were committed before reading outcomes. [#1443](https://github.com/DenisSergeevitch/whales2human/pull/1443) tested whether the other voice's type improved forecasts or was copied. [#1533](https://github.com/DenisSergeevitch/whales2human/pull/1533) left exact matches out of its main statistic. This study asked whether exact form matches were specifically less frequent for the actual earlier cue than for locally rotated cues. It reused the parent encounters.

## What the controls could change

| Analysis | Resolved | Changeable / calendar groups | Real matches | Mean rotated matches | Adjusted difference, pp | Lower-tail reference p |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Strict, expert labels | 52 | 28 / 6 | 13 | 13.61 | −1.78 | .362 |
| Strict, decision-tree labels | 51 | 25 / 5 | 14 | 14.59 | +1.32 | .5745 |
| Strict, flagged local role removed | 45 | 23 / 6 | 12 | 11.86 | −1.61 | .362 |
| Strict, retaining target overlaps | 88 | 45 / 7 | 21 | 19.96 | −2.34 | .2595 |
| Broad, both Focal sides | 844 | 421 / 9 | 181 | 170.20 | +2.19 | .894 |
| Broad, at least 0.5 s margin | 751 | 371 / 9 | 159 | 153.04 | +1.54 | .7725 |
| Broad, cue starts after previous return ends | 418 | 224 / 9 | 94 | 84.87 | +3.64 | .9345 |
| Broad, real cue and previous type disagree | 342 | 221 / 9 | 27 | 57.96 | −4.10 | .1075 |

Raw matches count exact matches on the changeable targets. The adjusted difference compares residuals from the pre-cue probability forecast with equal calendar-group weights. A negative difference favors the proposed deficit. Ties in the rotation reference count against it. The planned support threshold is −2.5 percentage points or lower with a lower-tail p of at most .05 and a negative sign after the deletions. The broad disagreement row conditions on the real cue differing from B's preceding type. Rotated cues can recover that preceding type, so this descriptive row does not isolate avoidance.

There were 3,933 source rows and 109 disputed wearer marks under the parent cross-tag screen. The broad selector rebuilt all 897 #1533 pairs and excluded 53 for missing or unscored labels, leaving 844. The strict selector recorded 36 target-overlap exclusions among the 88 returns that would otherwise qualify. Before resolution its largest exclusions were 577 cue marks without an earlier credited wearer in the same stream, 308 invalid or out-of-range previous marks and 283 prior or cue overlaps. Missing, competing and mistimed marks have separate counts in the replay. Neither a missing mark nor a failure to qualify establishes silence.

Strict coverage included three components after grouping recurrent known wearers. The difference turned from −1.78 to +0.35 percentage points without the largest strict group, 2 March 2015. Across calendar-group deletions it ranged from −4.17 to +0.35 points. The two label replays agreed on whether the actual cue matched the target on all 51 common resolved opportunities, but rotation opportunities and expected frequencies changed and the adjusted difference reversed. The strict disagreement diagnostic had only 14 changeable returns, with one match versus 4.61 rotated and p=.052. That is descriptive on the screened subset.

The broad comparison spanned five wearer components. The point estimate without 2 March was +2.51 percentage points. The calendar-deletion range was +0.54 to +2.97 points, and withholding the largest linked wearer component by calendar membership could reverse the sign (−0.47 points). In 200 simulated draws per condition, the broad procedure gave support in 2% of no-effect draws and 75.5% of draws with the actual types' odds halved. With the block-shared quantile perturbation, the rates were 4% and 75%. Removing 2 March gave 0.5% and 62.5% under the first simulation, and 2% and 67.5% with shared quantiles. Strict coverage did not qualify for calibration. These simulations retain the observed histories and model-specific probabilities. They do not measure actual omissions or validate source credits.

## Post hoc check of the broad direction

The [review](https://github.com/DenisSergeevitch/whales2human/pull/3993#issuecomment-8122354543) distinguished recovery of the full decision rule from compatibility with the observed positive difference. We added an exploratory upper-tail simulation after seeing the score. It draws outcomes independently from the stored forecasts after multiplying the odds of the actual cue form by the indicated factor and renormalizing. Histories and forecasts remain fixed. The statistic is the original group-weighted D.

In 4,000 draws per condition, 0 reached the observed +2.19 pp with odds halved, 19 with odds multiplied by 0.8, and 92 with odds multiplied by 0.9. This is evidence against a large deficit under this model, not a confidence bound or a validation of the forecasts. Without the linked component spanning the most source dates, D was −0.47 pp on 252 changeable returns; 334 of 4,000 halved-odds draws reached that value. The conclusion is sensitive to that component. The strict test and the registered broad decision remain unchanged.

After generating the private cases file with the scorer below, run `python -I -X utf8 experiments/recheck-recent-form-veto/posthoc_tail.py path/to/private/cases.json` from the repository root. The script uses NumPy with seed 3993.

## Limits and replay

The cue and return are marks on one recorder. The CSV does not verify audibility, independent source labels, continuous coverage or movement. The broad Focal sides can pool different outside animals. Rotation preserves the local labelled stream's order cyclically within a block and may still change faster shared-context structure. All dates, overlapping annotations and related tag streams were already used. No independent encounters or discovery changes are claimed. A continuation would require a continuous annotation and independently resolved roles that yield more strict, changeable targets across encounters.

Supply the original [S19A](../../SOURCES.md#s19a-retagged-deployment) CSV by Assayag, Gero, Paradise and Diamant, from DSWP recordings, version aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93. Both programs verify SHA-256 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856. The file's separate terms are unclear. Only original code and aggregates are shared. The scorer needs Python 3.11 and NumPy. The checker uses the Python standard library and SQLite. No manual decisions or network calls enter the replay.

```sh
python -I -X utf8 experiments/recheck-recent-form-veto/score.py path/to/retag.csv --cases path/to/private/cases.json
python -I -X utf8 experiments/recheck-recent-form-veto/check.py path/to/retag.csv --cases path/to/private/cases.json
```

Omit the optional case path for an aggregate-only replay. The private file is an output of the first command and input to the second. It contains source row locators, exclusions, predictors and outcomes, and must stay private. The checker selects 52 strict and 844 broad targets independently and verifies every locator, block, observed form and probability against that file. It also independently sums the adjusted contrasts, −0.0178305781 and +0.0218934715 respectively.
