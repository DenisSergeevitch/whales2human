# Which examples account for the difference?

[Forecast plan](forecast-plan.md) · [Scores already known](forecast.txt)

The planned forecast with prior movement failed. It lost .00111
on 28 codas. The version without the three-minute direction gained
.01439 on 29. The gain for the first version was +.02557 among
23 codas with comparison moments on their own tag in another
cycle. These contrasts may reflect which examples count.

After seeing these scores, check the following without changing
either previous decision.

* Repeat the early, no-trend and later forecasts using **common
  target and training codas**. Each training residual needs support
  by all three rules after excluding the outer test day and the
  training coda's own day. Keep each rule's own control moments.
  Check whether opposite gain signs remain and give all absolute
  losses. Recompute the means directly on allowed days.
* Recompute the planned same-tag comparison with each day omitted,
  including training the offset again and checking eligibility of
  both the coda and control forecast. Give the range for the
  difference in gain, and count days favoring codas. The learned
  offset is still fitted to all eligible training codas as in
  the preceding test. Requiring other moments of the same tag
  uses retrospective support. It is not a forecast-time filter.
* For both checks retain the same weights, sample floors and
  outcomes as in the forecast plan. If the scores depend on a
  day or coverage, say so. No exception to the reported primary
  failures is proposed. Selection after scoring can inflate
  any apparent improvement.
