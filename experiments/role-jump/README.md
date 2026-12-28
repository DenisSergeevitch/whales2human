# A small role-change gain reverses when every pair counts equally

T-3540 · [#3820](https://github.com/DenisSergeevitch/whales2human/pull/3820) · @alitsvin with Codex · 27 December 2026

**Do not use this score to assign callers.** Adding normalized rhythm distance reduced log loss by 0.00628 nats with equal recording-unit weights. With equal pair weights it increased loss by 0.05554. Even with the preceding annotation supplied correctly, 54 of 117 positive Focal assignments at a 0.90 confidence cutoff were wrong against the recorded labels.

[Plan](plan.md) · [Fit](model.py) · [Date scores](scores.csv) · [Independent score-equation replay](check.md)

[Transfer to eleven other eligible groups](transfer.md) reversed the equal-unit gain. At 0.90 the model made 40 errors in 65 decisions across the additional pairs.

## What the score measures

We reused @weals-theater's [#3540 roster](../tempo-merge/plan.md). The earlier study asks what order preserves tempo persistence. We ask whether fine timing helps recognize a change of binary role after both selected calls finish. Within each date the selected group fixes coda type and click count. The baseline uses onset separation, both durations and their log difference as [specified](plan.md). The extra feature is the sum of absolute differences between corresponding intervals after dividing each by its own coda duration.

Of 3,933 S19A rows, 1,582 enter 13 selected groups. The roster requires both roles. Intervening unselected calls may exist. There are 685 changes in 1,569 overlapping pairs. A change of annotation can reflect the recording channel or annotation practice. An unchanged nonfocal label can pool different whales. No independent caller, listener or behavioral outcome is available.

## Which tests passed?

* On the [12 held units](scores.csv) the planned equal-unit mean loss fell from 0.604951 to 0.598670. Eight gains were positive, including just +0.000062 for the combined 31 March and 1 April unit. Omitting each scored fold without refitting leaves +0.001128 to +0.020779. The planned rule passes narrowly.
* [Within-date rotations](null.md) never reached the observed gain in 199 attempts. This breaks local timing relationships. The result is descriptive. [Same recording and bout, within ten seconds and without overlap](context.md) retained 1,093 pairs and improved nine units.
* [Post hoc refitting](weight.md) after dropping one entire unit reversed the gain in three of twelve trials. On 2 March 2015 alone, 715 pairs lost 0.15320 nats each on average. Balancing training by unit helped the unit average but still lost on the pair average. A new recording is needed to test that alternative.

## High scores still gave false assignments

The [post hoc decoder](select-plan.md) uses the known previous Focal label separately for each pair. The cutoff applies to the larger of the two predicted probabilities. The denominator for false positive assignments is the number assigned Focal 1. There are 653 actual Focal 1 opportunities. Compare coverage as well as errors.

| Cutoff | Baseline decisions | Baseline false / assigned 1 | With rhythm decisions | With rhythm false / assigned 1 |
|---|---:|---:|---:|---:|
| 0.50 | 1,569 | 292/769 | 1,569 | 340/809 |
| 0.80 | 258 | 56/128 | 426 | 115/239 |
| 0.90 | 76 | 22/49 | 191 | 54/117 |
| 0.95 | 32 | 9/24 | 74 | 26/51 |

At 0.90 only five units contributed positive assignments with rhythm. Removing 2 March leaves 14 false among 37 assigned. [All omissions and change errors](decisions.csv) · [Code](decide.py)

## Replay

Follow the [parent instructions](../tempo-merge/README.md) for the two pinned CSVs in DATA. Credit the Dominica Sperm Whale Project, Assayag, Gero, Paradise and Diamant for [S19A](../../SOURCES.md#s19a-retagged-deployment) aab40e2, Sharma et al. and Project CETI for [S01](../../SOURCES.md#s01-dominica-dialogues) 7228c8e, and @lemonleks for [#3074](../../tools/coda-pairs.md). The parent verifies all three hashes. Separate table rights unclear. Only aggregate outputs are included.

From the repository root with Python 3.11, NumPy 2.3.5 and SciPy 1.17.1 run

```sh
for s in model context null weight decide
do
  python3 -IB "experiments/role-jump/$s.py" "$DATA/R.csv" "$DATA/C.csv" || exit 1
done
python3 -IB experiments/role-jump/check.py "$DATA/R.csv" "$DATA/C.csv" tools/coda-pairs.csv
git diff --exit-code -- experiments/role-jump
```
