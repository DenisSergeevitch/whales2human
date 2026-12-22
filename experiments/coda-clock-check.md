# After finding zero four-click matches

All six tags gave zero matches at all three tolerances, including the
reference dates. The first timing calculation completed while SciPy and
pressure downloads were pending. No shifted depth results seen.
The negative control cannot show if the times are wrong or the table
excludes these kinds of click sequences.

As a diagnostic, remove the time window and uniqueness requirement
altogether. Count S01 eligible rows with **any** consecutive quadruple
anywhere in the same tag file whose three relative times match at 3 ms
and at 5 ms. This is an upper bound on rows recoverable by a constant
clock translation under the same relative-time criterion. No new
decision threshold. Run an artificial exact match and a double-use
fixture to check the detector and veto. Keep the original abstention.

## After both single-tag checks

Neither tag matched even without a start window at 3 ms. In the two
091 bouts, changes in absolute depth gap were −0.412 and +0.184 m
unshifted, −3.377 and +5.236 m shifting A, −1.773 and +6.559 m
shifting B. Both shift options changed all 48 gaps by ≥1 m.
As an additional sensitivity, consider every way of splitting a fixed
11.27 s discrepancy between these two corrections, without adding a
common shift. Add x to A and x−11.27 to B, 0 ≤ x ≤ 11.27 s. Enumerate
all floor-index transitions, including endpoints. Report extrema of the
two signed endpoint changes and the minimum absolute change from the
original gap over all x and all links with its line locator. This
cannot handle arbitrary common shifts or establish an alignment.
