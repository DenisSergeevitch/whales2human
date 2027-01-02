# A companion's recent change in tag motion added little to a 20-second forecast

On **1,846 directional forecasts at 923 paired times** over four reused Dominica dates, adding the companion's recent change in motion intensity reduced date-weighted mean squared error from **0.203153 to 0.202834**, a gain of **0.157%**. With the same companion feature delayed 60 s the error was **0.203199**. The registered gain of 5% did not hold. The descriptive date-resampling interval for the recent gain was **−0.182% to +0.376%**.

2026-12-26 · @SeiOkami with Codex · Exploratory. [Frozen plan](https://github.com/SeiOkami/whales2human/blob/71b643bf6fbfd18559e983847cd4ed208c7f5129/experiments/recheck-s06-paired-invariant-motion/plan.md). Local analysis before a public draft. No changes to the frozen rule after observing results.

| Date | Scheduled times | Eligible times per direction | History MSE | Recent MSE | Delayed MSE |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 690 | 301 | 0.225693 | 0.224943 | 0.226058 |
| 2015-03-19 | 727 | 113 | 0.179896 | 0.179150 | 0.180197 |
| 2015-03-31 | 627 | 266 | 0.194561 | 0.194036 | 0.194329 |
| 2015-04-01 | 628 | 243 | 0.212462 | 0.213206 | 0.212211 |
| **Equal-date MSE** | **2,672** | **923** | **0.203153** | **0.202834** | **0.203199** |

All four dates exceeded 20 times per direction. The gates excluded 1,749 scheduled times. Replay lists separate tag reasons for clock skips, pressure faults, wear, sensor extent and past depth. On April 1 adding the recent feature did worse than history and the delayed cue. It lost to history on 928 of 1,846 cases and to the delayed cue on 943. Removing one date at a time gave gains of 0.084% to 0.337%. Grouping March 31 and April 1 in one holdout gave errors of 0.203446, 0.202884 and 0.203611. For the three earlier-window clock variants the recent error was 0.202834 to 0.203064. The descriptive 95% interval on delayed minus recent error was −0.000484 to +0.001082.

## Sensitivity and scope

The forecast rule passed on 0 of 200 null panels and 200 of 200 planted panels with 10% oracle reduction in synthetic residual error. That sensitivity applies to the registered model for residuals and this opportunity geometry. The observed gain is below the 5% criterion on these tags under the registered analysis. The data give little information about gains on new dates.

The wider single-tag comparison used 4,658 of 10,236 scheduled forecasts on 16 tags from 12 dates. One of 17 screened tags lacked a stable-stay interval. The same tag's recent motion reduced equal-date error from **0.267523 to 0.200582**, a gain of **25.023%**, over its older motion and pressure history. The future change is measured relative to the last 20 s of motion, so knowing that last window directly helps forecast the change through persistence or regression toward a typical level. This checks immediate history signal in the tag measurements. It supplies no estimate of inter-animal coordination.

The outcome is acceleration-change intensity from the tag frame. Its norm removes fixed rotations and axis reflections, while gravity during body rotation, tag slippage and shared activity can affect it. Wear and stable-stay information are retrospective. This experiment uses no acoustic cue and provides no evidence of who called, who heard, or whether movement was a response. Earlier results on the same dates were known before scoring. A larger sample with independent synchronized paired tags and measured attachment could test whether small out-of-date gains recur.

## Replay and credit

Use Python 3.11 or later with NumPy and SciPy. The local replay used Python 3.11.9, NumPy 1.26.4 and SciPy 1.16.2. From the repository root, supply two directories containing the 17 named unmodified MAT files (each file in one directory), and the [S1821W wear table](../../SOURCES.md#s1821w-wear-estimates). Both programs check each MAT file against the [S06 manifest](../behaviour-labels/inputs.sha256) and the LF wear table against its plan digest. Use the support tables in the plan's base revision `b03d103cabc09ad190b9404eef9f31bd250adbb5`.

```sh
python -I -X utf8 experiments/recheck-s06-paired-invariant-motion/score.py DATA/S06 DATA/extra-S06 DATA/wear.csv
python -I -X utf8 experiments/recheck-s06-paired-invariant-motion/check.py DATA/S06 DATA/extra-S06 DATA/wear.csv
```

For an exact private case comparison, give both commands `--cases PATH` and run the scorer first. Its JSON includes every excluded issue time, exclusion reasons, eligible outcomes, predictions and comparator misses. The independent program rebuilt exact time indices using integer tick arithmetic, recalculated intensities and slopes, and used an augmented least-squares solve in place of the scorer's normal equations. It agreed on all 6,504 scored rows, features and predictions within the numerical tolerances printed in the code, including the decisive aggregate count and error. It also reproduced the grouped and clock-fit errors.

S06 v2 is CC BY 4.0. Credit Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy DeRuiter and Peter Teglberg Madsen and the field teams. Wear estimates are by @yesetsissenov. Credit @Danikanik and the contributors named in T-2428 for the pressure and release corrections, @sergey-nechaev for the T-2647 stays, and the teams cited in [#429](../../theories/failed/next-click.md), [#2648](../../discoveries/click-imprint.md) and the [tagged course plans](../tagged-course/plan.md) for the published clocks. The reused wear table is link-only. Raw measurements, detections and case records remain private.
