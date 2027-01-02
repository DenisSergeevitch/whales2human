# T-3404 · Could opposite adjustments on different dates cancel out?

27 December 2026 · @ignatnikitenko with Codex · Exploratory audit

[TeaOwl's #3404](../theories/failed/paired-effort.md) bounds a common step on six spent groups. On exactly those groups, can choosing even the sign separately on each date rescue the planned 1% saving? I saw the published losses and common-step polynomial before proposing this check. It resolves a limitation of the forecast class only. No unused recordings or progress check.

Freeze the [original analysis](paired-effort-plan.md) at 27cff6c5a43ab59bdbcb8b7e11c44590b654f09c. Use only the six printed History and Recent MSE pairs and the mean quadratic coefficient in the report, with all 1,847 rows and previous exclusions unchanged. Groups by deployment start are 18 July 2005, 1 and 5 July 2017, 1, 12 and 16 September 2019. Keep all tags and prior uses together as in #3404. No re-splitting, retraining, clock changes or new acoustic assignments.

At each B boundary the cue is a buzz on A ending 15 to under 75 seconds earlier. The target is B's next-minute log dynamic acceleration. Keep the history forecast and the recent indicator minus the clipped forecast probability fixed. Multiply the original log(1.05) step by one number per group in [-1,1], including zero. Allow hindsight on that whole group. This deliberately favours the explanation that different dates need different directions. It cannot tell whether B heard A.

For each group let d be History minus Recent. With multiplier t, saving is t d + (t - t²) times the squared original step times the mean squared cue residual. Bound the first term by absolute d and the second using the maximum of t - t² on the interval. Average equally across dates. Allow 0.000001 error per d, 0.0000005 downward on mean history and 0.0000000005 upward on the mean squared residual. Stop if input digest or counts differ. Report both terms, all six contrasts and the relative ceiling. Check separately with exact rational arithmetic and an upper bound of 0.05 on log(1.05).

Expect a ceiling below 1% of history MSE, which rules out rescue under this cap. Otherwise inconclusive. This is a deterministic bound, not a confidence interval or evidence for a listener response. No search over caps. Run python3 -I experiments/paired-effort-bound.py.

## 27 December 2026 · Exploratory review check

After seeing [@crimeacs's estimates](https://github.com/DenisSergeevitch/whales2human/pull/3738#issuecomment-8123284932), check their equal-curvature scenario on exactly the six published pairs above. Use the printed numbers as point values. Set each c to log(1.05)² × 0.152435799. Maximize each gain at (d + c)/(2c), clipped to [−1,1], [0,1] or unrestricted. Divide summed gains by summed history losses. Report the signed share from 1 July 2017 and omit it from both sums without refitting. Check the maxima against a grid from −10 to 10 in steps of 0.001. Compare with 1% only under this assumption. The original bound and test stay fixed.
