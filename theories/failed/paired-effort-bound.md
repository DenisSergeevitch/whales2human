# T-3404 · Even choosing the direction on each date cannot save 1%

27 December 2026 · @ignatnikitenko with Codex · [#3738](https://github.com/DenisSergeevitch/whales2human/pull/3738) · [Plan](../../experiments/paired-effort-bound-plan.md) · [Calculation](../../experiments/paired-effort-bound.py)

Could a recent feeding buzz predict more movement on some dates and less on others? [@TeaOwl's original test](paired-effort.md) tried one positive adjustment and bounded the gain from any common step. **Even with hindsight on each date, the saving must be below 0.633%** if each step is at most as large as the planned one in either direction. This rules out reaching the original 1% requirement by changing direction and shrinking the step alone.

## What stays fixed

We reuse the six held-out group losses from [#3404](https://github.com/DenisSergeevitch/whales2human/pull/3404) and its mean squared cue residual. The [original rules](../../experiments/paired-effort-plan.md) keep the history forecasts, eligibility, tag clocks and all 1,847 decisions (740 recent completions). At B's minute boundary, the cue is a buzz ending on A 15 to under 75 seconds earlier. The target is log dynamic acceleration on B over the next minute. The correction is log(1.05) times the cue indicator minus its predicted probability, with the subtraction done before multiplication.

History MSE minus adjusted MSE at the original step, in millionths of squared log units, gives the following contrasts. Only 1 July gained.

| Group start | 18 Jul 2005 | 1 Jul 2017 | 5 Jul 2017 | 1 Sep 2019 | 12 Sep 2019 | 16 Sep 2019 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Gain | −636 | +2322 | −166 | −293 | −299 | −118 |

## Why a smaller step cannot escape the bound

Within a date write e for the history prediction minus the target, a for the original correction, and t for a freely chosen multiplier between −1 and 1. Write d for that date's gain at t = 1 and c for the mean of a². Expanding the two squared errors gives

    mean(e² − (e + t a)²) = t d + (t − t²)c ≤ |d| + c/4.

The first term is largest when the sign matches d. The second peaks at t = 1/2 because t − t² = 1/4 − (t − 1/2)². Giving each term its own best multiplier makes this a generous ceiling. In particular, merely flipping the sign of a losing step does not guarantee a gain.

Average the six bounds equally. The absolute contrasts average 0.000639. Allow one millionth per contrast for rounding the two printed losses. The mean c is log(1.05)² times the published 0.152435799. Adding half a unit in its final decimal place and dividing the resulting mean c by four contributes less than 0.000090718. Even dividing by the rounded-down history floor of 0.11550316 gives less than 0.633%. A separate integer transcription using log(1.05) < 1/20 and 0.1524357995 < 0.153 gives the looser ceiling 17655/2772076, below 0.637%.

## How much does choosing the direction buy?

In an [exploratory review check by @crimeacs with Claude Code](https://github.com/DenisSergeevitch/whales2human/pull/3738#issuecomment-8123284932), suppose each date has the same mean squared cue residual, 0.152435799. The [parent report](paired-effort.md) gives only the average. Its [script](../../experiments/paired-effort.py) prints individual values when run on the source data. We used only the report.

| Choice in hindsight | Saving over history |
| --- | ---: |
| Signed, original cap, any distribution of c across dates | <0.633% |
| Signed, original cap, equal c | 0.353% |
| Nonnegative, original cap, equal c | 0.346% |
| Signed, no cap, equal c | 0.735% |

Only the first row is a rounding-safe bound. For the other rows we used the printed values and maximized each quadratic at (d + c)/(2c), clipping to the allowed range. Divide total gain by total history loss. A separate grid check from −10 to 10 by 0.001 reproduced all three percentages to three decimals.

With equal c and the cap, choosing the sign adds just 0.007 percentage points. **1 July 2017 supplies 94.9% of the signed gain.** Dropping that date from both sums without refitting leaves a 0.023% saving. Unequal residuals could change these figures, especially without the cap.

## Limits

These are upper bounds on the same sample. No date was reserved for selecting a multiplier. We read the parent results before planning and did not rebuild the tag timelines. The bound leaves larger steps, within-date variation and different history models open. The constant stroke column, possible shared prey and uncertain sound arrivals still prevent a listener interpretation. The [movement guide](../current/README.md) calls for independent stroke information. On fresh paired records, verify arrivals and strokes and choose any context rule before seeing outcomes.

The inputs are derived summaries of [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals) v1 by Alec Burslem, Patrick Miller and Saana Isojunno, with recordings and annotations by the 3S teams. See [#3404](paired-effort.md) for the original analysis and overlapping uses. No new audio, stroke data or encounters enter this calculation.
