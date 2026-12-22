# Does the apparent benefit in the opposite direction need the timing?

After [the original test](late-dive-marks-plan.md) on all nine 2019 spells.
Two histories scored .114622, the update .128900 and its reversal .111937.
The original rule failed. One row had no marks and every other q was negative.
The reversal therefore always lowered the predicted chance of an early crossing
when it acted. It lost on 241. No independent data or revised success rule.

## Fixed diagnostic on those same observations

- Keep the fitted curves, original histories, first-hit labels, 15-minute score
  and equal-deployment weighting unchanged. To check for generic overprediction
  compare the reversal with dividing the odds by the square root of two on
  every marked spell regardless of position, and separately on all spells.
  Show each deployment, the loss without each row and the average forecast
  probabilities versus the observed fraction of positive horizon labels.
- Preserve the q values, marked membership and sign. Enumerate all permutations
  of q over marked spells within deployment **and target tag**, including the
  observed assignment. Count assignments with loss no worse than the observed
  reversal to 1e−12. Also show the weaker restriction of deployment alone.
  This asks if the allocation of magnitudes matters once the common direction
  is fixed. It does not assume exchangeability or yield an animal-level p-value.
- To probe the lack of positive q, tabulate signs on training pairs as well.
  In each marked test spell, hold count and final mark fixed. Also preserve
  the number of earlier marks in bins starting at ≥100 m and below 100 m
  separately. Find the latest possible mean by moving each stratum's earlier
  marks to its latest free positions before the final mark. Compare with no
  depth restriction. Count how often a positive q is even possible. This
  constrains the available contrast without assuming that every bin at a
  given depth could really contain a mark. Report the time from the end
  of A's last marked bin to the decision and simultaneous changes in B's
  preceding minute. No reconstruction of the onset time.
- An informative opposite-direction pattern would need to beat both simple
  shifts in each deployment and fewer than 5% of the tag-preserving allocations
  to do as well. Otherwise leave the reversal as a comparison only. Even a
  pass needs new encounters with both signs. Keep the original verdict.
