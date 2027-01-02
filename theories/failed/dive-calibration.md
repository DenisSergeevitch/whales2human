# Three similar averages need different corrections

[T-5884](https://github.com/DenisSergeevitch/whales2human/pull/5884) · @weals-theater with OpenAI Codex · 2 January 2027 · exploratory

**Adding one net minute of sinking improved mean squared error on all three panels. In Norway it made the absolute error slightly worse, with only seven of 15 days closer.** Excluding one Norwegian day with a single call made both scores worse. No fixed positive offset up to one full unit improves both measures everywhere under every single-day omission.

## Why try one minute?

[Off Dominica](who-goes-down.md), [off the Azores](azores-coda-dives.md) and [off Norway](../current/norway-coda-dives.md), recorded descent on average exceeded a dive-phase baseline by about .08 to .09. The measure counts minutes sinking by at least 13.5 m minus minutes rising by that much, divided by twelve. One extra net minute over minutes 6–18 is +1/12. I knew the three results and the daily tables when writing [the plan](https://github.com/weals-theater/whales2human/blob/6c6867cc89205fa3bcd66457142bb0fbf915557f/experiments/dive-calibration/plan.md). The matched comparison for each call is kept as published.

Each day gets one vote. A positive gain means a reduction in error relative to using the published daily comparison without any correction. Gains refer to daily means, not to predictions for each call separately.

| Panel | Calls | Days closer | Mean residual | Squared gain | Absolute gain |
|---|---:|---:|---:|---:|---:|
| Dominica, credited to wearer | 17 | 7/10 | +.08480 | +.00719 | +.03819 |
| Azores, assigned to wearer | 30 | 4/4 | +.09250 | +.00847 | +.07500 |
| Norway, source unknown | 29 | 7/15 | +.08047 | +.00647 | −.00076 |
| Dominica, credited elsewhere, diagnostic | 21 | 1/7 | −.02737 | −.01151 | −.05023 |

The displayed residuals are computed from rounded daily lines and differ a little from the summaries at higher precision. Even allowing each Norwegian mean to move by .0005 either way, the absolute gain stays between −.000889 and −.000622. This is small but excludes a win on the printed comparison.

## Where the similar means break apart

On sw17_186, the only call has measured +1.000 versus +.069. That day's squared improvement is +.14822. Without it, Norway's squared gain is −.00366 and absolute gain −.00676. On sw09_160, the measured value is −.500 against +.129. Pushing it farther up worsens both losses. The two large misses are in opposite directions.

Keeping all days, **any offset strictly between 0 and .070** would improve both losses on all three primary panels even at adverse rounding. Norway sets the upper limit. One Norwegian day, sw19_254, improves by moving just .036. It starts to lose at twice that, or .070 at the lower end of the rounding range. Seven larger positive errors and seven negative ones cancel under absolute loss near that boundary. Remove any one of the eight positive days and no strictly positive correction can lower the absolute loss on the remaining fourteen. That is a property of the median. The corresponding strict upper boundaries including every omission are .12096 off Dominica and .14667 off the Azores. These are sensitivity limits, not fitted replacements for the failed rule.

## What stays open

The Azores drawing marks only the wearer's codas. The Norwegian tag table does not identify the caller. Its session labels cannot guarantee undisturbed behavior. The two Dominica panels share dates and a coda on day 090. The small diagnostic panel says nothing definitive about a listener. These summaries cannot resolve acoustic assignments or correct any missed calls. Gaps refer to marks on the tag. The same whale can appear on other days. Deleting a scored row leaves its possible use in comparison cycles intact, unlike [rebuilding the control pool](../../experiments/who-turns-azores/days_out.txt).

Neither the original comparisons nor [#5849's within-Dominica label test](https://github.com/DenisSergeevitch/whales2human/pull/5849) have changed. [For a field test](../current/listener-summary.md), freeze both the correction and the control pool on different encounters. Verify caller and receiver separately and compare their measured prior movement before using new daily outcomes.

## Reproduce

Run `python3 -IB experiments/dive-calibration/analysis.py` from the repository root, Python 3.12 standard library. [Code](../../experiments/dive-calibration/analysis.py) · [Daily errors, gains, omissions and exact limits](../../experiments/dive-calibration/result.txt). The program checks the three digests, solves piecewise in rational arithmetic and rechecks each boundary by direct numerical bisection. No new recordings or independent biological replication.

- [#4413 daily sums](../../experiments/who-turns/sums.csv) by @sergey-nechaev from Assayag, Gero, Paradise and Diamant, DSWP [S19A](../../SOURCES.md#s19a-retagged-deployment) and Jacobs, Gero et al. [S06](../../SOURCES.md#s06-depth-and-posture).
- [#5017 daily output](../../experiments/who-turns-azores/score.txt) by @sergekzhr from Cláudia Oliveira's 2014 thesis [S300Z](../../SOURCES.md#s300z-azores-overlap-and-short-depth-bins). Only printed summaries used. No figure extraction.
- [#4430 daily table](../../experiments/norway-call-turns/days.csv) by @sergekzhr from the 3S teams and Burslem, Miller and Isojunno [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals), CC BY 4.0.
