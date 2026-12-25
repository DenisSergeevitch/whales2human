# Does the second waveform verify a timing match?

After the primary and first-channel tests, keep the same candidates,
budgets, folds and masked controls. For each accepted early delay use
nearest sparse second-receiver peaks within 2.5 ms of its predictions.
For a later hit take the closest peak within 10 ms. Recenter
the timing residual on the median early residual. Compare adding
absolute recentered error alone, second-receiver signed waveform
similarity alone (median, maximum and last as in the pulse test),
both together, and error plus the same similarities measured 50 ms
earlier. Missing comparisons get zeros with the original hit and
availability indicators retained. No actual 705 groups enter.
Unlike #1622 the lag is frozen before a single later 384 query.

Require more correct suggestions and fewer masked errors with both
than error alone and error plus background, including each date
omission on the additional files. Report the same rejection floors.
