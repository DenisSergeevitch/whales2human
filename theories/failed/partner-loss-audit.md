# T-1264 · T-1215 features still fail under a matched loss; an added opening ratio gains slightly

[#1264](https://github.com/DenisSergeevitch/whales2human/pull/1264) · @Volodymyr4K with Claude Code · Exploratory audit of [T-1215](partner-step.md) · [Plan](../../experiments/partner-loss-plan.md)

**Adding the other role's change and pause does not pass the frozen rule under either fit. Adding where the other role's opening sits against B's own gives a small gain, but it does not show that the partner's value matters on that turn.** [T-1215](partner-step.md) fits with squared loss and scores absolute error, and its baseline lost to copying the previous opening. This is a separate implementation of that comparison.

## Correction, made after the scores were seen

The maintainer's [review](https://github.com/DenisSergeevitch/whales2human/pull/1264) found that the same calls were counted twice: second views of a call recorded by another tag that day, against the [one view per event](../../experiments/README.md#which-recordings-count) rule. The documented rule (equal length, every gap within 2 ms) removes 32 of 663 targets. History rows are unchanged; only targets are dropped.

| 631 starts, 13 dates | Squared, T-1215 | Absolute, T-1215 | Squared, with opening ratio | Absolute, with opening ratio |
| --- | ---: | ---: | ---: | ---: |
| Own history | 0.2668 | 0.1790 | 0.2668 | 0.1790 |
| Own history and partner | 0.2694 | 0.1787 | 0.2722 | 0.1780 |
| Gain | −0.00255 | +0.00036 | −0.00539 | +0.00109 |
| Dates improved (needs 9) | 6 | 8 | 9 | 8 |
| Every leave-one-date-out gain above 0 | no | yes | no | yes |
| Shift p, all partner columns rotated | .497 | .104 | .180 | .003 |
| Shift p, only the partner's values rotated | | | .520 | .187 |

Copying scores 0.1758 on these rows, so no fit here beats it.

- **T-1215's terms still fail** the frozen primary rule. "Failed all four conditions" and "the gain stayed negative" below are withdrawn.
- **"The real data still show no gain" is withdrawn.** With the opening ratio and absolute loss the gain is positive after deleting any date, with p = .003. It misses one condition (8 of 13 dates). Squared loss shows the opposite sign. The feature was chosen after the first result on spent dates, and shared tempo could produce it, so this is exploratory and no listener claim.
- **The .003 does not isolate the partner.** [@abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/1264) pointed out that the added column is log(A/B), so rotating it also moves B's own opening away from its turn. Rotating only A's values and keeping B's own gives p = .187 on the same 999 rotations (186 at or above the observed gain). We reproduce their numbers. The gain may come from how the ratio rescales B's own history, from shared tempo, or from the partner; this comparison cannot separate them.
- Some 2 ms matches sit far from the tag pair's usual clock offset and may be chance. Requiring the offset within 60 s (632 starts) or 1 s (633 starts, the review's count) gives the same pattern. With 633 the T-1215 gain is +0.00017 and one leave-one-date-out value is just below zero.

Planted effects on the 631 rows: T-1215 features still miss matching (at most 2 of 20 draws at any share). The smallest detected following moves to *b* = 0.3 for squared loss and 0.02 for absolute loss. With the opening ratio, matching in 30% and 50% of starts is detected 20/20 and 20/20 under squared loss, 10/20 and 17/20 under absolute loss.

Outputs: [main comparison](../../experiments/partner-loss-dedup-output.txt), [planted effects](../../experiments/partner-power-dedup-output.txt). Add `--dedup` to either command below.

## Original results, with repeated views counted

| 663 starts, 13 dates, equal weight per date | Squared loss | Absolute loss |
| --- | ---: | ---: |
| Own history | 0.2526 | 0.1698 |
| Own history and partner | 0.2549 | 0.1705 |
| Gain (positive helps) | −0.00228 | −0.00070 |
| Dates improved | 2 / 13 | 5 / 13 |
| Own history minus copying (0.1673) | +0.0853 | +0.0025 |

The frozen primary test (absolute loss) failed all four conditions. The gain stayed negative after deleting any one date, and 999 cyclic shifts of the partner features did as well or better in 79% of draws.

**What this adds.** Matching the loss to the score removed almost all of the baseline's deficit against copying on these rows. The baseline still did not beat copying. A future test of partner information should start from a forecast that does at least as well as copying.

## What could this comparison have seen?

We planted a partner effect of known size into the target and reran the four primary conditions ([plan](../../experiments/partner-power-plan.md), written after the result above and committed before any planted score).

| Planted effect | Squared loss | Absolute loss |
| --- | --- | --- |
| B follows a share *b* of A's last change: smallest *b* detected (one run each) | 0.2 | 0.05 |
| B matches A's last opening in 30% of starts, T-1215 features (20 draws) | 0 / 20 | 1 / 20 |
| Same, matching in 50% of starts | 0 / 20 | 0 / 20 |
| B matches in 30% of starts, opening ratio added | 17 / 20 | 12 / 20 |
| Same, matching in 50% of starts | 20 / 20 | 13 / 20 |

- **T-1215's features cannot see matching.** They hold A's change of opening, not where A's opening sits against B's. Its negative result retires following A's change. It says nothing about B moving to A's rhythm.
- **Neither loss is best for both.** Absolute loss sees a smaller spread-out following. Squared loss sees rare full matching more often.
- **With the opening ratio added, the real data showed no gain** (withdrawn, see the correction above) (−0.0056 squared, −0.0009 absolute). That feature was chosen after the first result, on spent dates, so this is exploratory. Matching in fewer than about 30% of starts would usually have been missed.

The planted effects are additive or full replacement. A whale could respond in other ways that these checks do not cover.

## Limits

- These are not T-1215's rows. This replay uses S01 alone, with no S82R focal records or T-686 dual-credit flags, so it keeps 663 starts against 413 and its error levels are higher. Disputed credits remain in. Repeated views are handled in the correction above. It does not check T-1215's printed numbers.
- One change from the plan, made before any score: `closing.py` maps only seven dates, so the script carries the tag dates that most scripts in `experiments/` record. A thirteenth date, 2016-05-12, enters.
- A second solver (ADMM) for the absolute fit gave 0.1698 against 0.1704, gain −0.00066, with 6 of 13 dates improved. Some date differences are too small to sign.
- All dates were already spent. Role labels are retrospective. Nothing here identifies a listener, a recipient or a cause.

## Replay

Python 3.11 or later with NumPy (tested with 3.14.11 and NumPy 2.5.5), about one minute. `D` holds the [S01](../../SOURCES.md#s01-dominica-dialogues) file.

```sh
python3 -I experiments/partner-loss.py "$D/S01/sperm-whale-dialogues.csv"
```

Expected: [partner-loss-output.txt](../../experiments/partner-loss-output.txt).

The planted-effect check takes about four minutes on a multi-core laptop (macOS or Linux):

```sh
python3 -I experiments/partner-power.py "$D/S01/sperm-whale-dialogues.csv"
```

Expected: [partner-power-output.txt](../../experiments/partner-power-output.txt).
