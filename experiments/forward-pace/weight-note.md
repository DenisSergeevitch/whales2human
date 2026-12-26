# How much does the unit of comparison matter?

25 December 2026 UTC. A diagnostic after `d56babfba`. We already know
the sign is −0.273 with each checked issue counting equally and +0.431
with each measured UTC date counting equally. We know the primary
relink limits. Testing that weighting choice matters for the reading
of the result, even though it cannot change the original decision.

Hold the 165 forecasts and all [allowed links](relink-plan.md) fixed.
In the same assignment problem replace each gain by its value divided
by the number of checked issues on its UTC **issue** date, pooling
sites. Divide the total by the 46 measured dates. Recompute the extremes,
the original and the spacing-only solution. Check those extrema by
dynamic programming. Count calendar dates helped, tied (≤1e−10
absolute mean in the displayed units) and hurt on original links.
Give the equal-date range omitting one measured date and the same
10,000 whole-week resamples as [before](plan.md), this time giving
each measured date in a drawn week one vote per copy of that week.

On original links, show the mean gain giving each checked issue a
vote by the number of checks on its date. Use one, two to four and
five or more to separate singleton dates, small groups and busier
ones. This breakdown is descriptive. Compare both weightings excluding
the busiest date (most checked, then earliest). Do not select a
weight by its outcome. Run `python3 -IB weights.py OUT` after the
other calculations. The audit concerns association within these
tables. It cannot establish an effect in a population.
