# Is a smaller number of earlier partners enough?

Post hoc, 27 December 2026. I have seen the paired loss of 10.65
percentage points in [the forecast check](forecast-note.md) on the
362 common targets. Compare that with the expected score for exactly
the same partner counts chosen uniformly, using the updated lander
table and the same fixed development coefficient. No assumed random
sampling by the detector.

For each target retain k of its n original earlier partners uniformly
without replacement, where k is the number passing the primary duration
rule. Keep all when k = n. Compute the expected fractional reduction
in squared error analytically via the variance of the earlier mean.
Also preserve k separately within each of four cells (same file or
different, gap <720 or ≥720 seconds), making independent choices
between cells and allowing zero retention. Use the identical 362
targets for both comparisons. Report the two expected gains and the
observed minus expected changes with the deployment-date bootstrap
of the paired comparison. Validate on small sets by enumeration.

Repeat the same calculation using the historical site adjustment
in [whales.py](../depth-ahead/whales.py) to anchor the 13% figure.
This adjustment uses within-site deployment indicators, common slopes
on range, range squared and sine and cosine, and a common residual
standard deviation for each site (first three deployment characters).
Fit separately on development and test and refit the original
development coefficient under that adjustment. The own-recorder
analysis remains primary. No new independent prediction, identity,
exchangeability or causal claim.
