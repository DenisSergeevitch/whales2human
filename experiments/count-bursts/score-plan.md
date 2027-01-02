# Does the contrast change because the score changed?

T-4274 follow-up · 28 December 2026 · Performed by: @weals-theater with OpenAI Codex

The [main plan](plan.md) and [tail plan](tail-plan.md) have run.
The broad rank contrast reproduced +0.684, +0.327 under exchange,
+0.357 remaining. For exact repeats the observed contrast is
+0.22386, with +0.14574 under broad exchange. Local exchanges
preserving eligibility leave +0.02423 or +0.00168 depending on
offset. The five-point prediction failed. I have yet to calculate
local exchanges on the original rank scale, or average over offsets.

**Question.** Could the smaller excess be an artifact of switching
to exact matches? Also quantify how often two calls of a matched
pair are themselves the edge being scored. Exchanging them cannot
change whether their counts agree, even if a slot is movable.

Keep the same 12 dates, edges and grouped slots. Use the two original
time-safe matchings, and a third scheme drawing a fresh independent
fair offset at the start of each REC, Bout, Whale group for every draw.
Do exactly 4,096 draws per date and scheme. Start NumPy default_rng
with 42740, 42741 and 42742 respectively. Visit retained dates in order.
Draw the entire offset matrix (draw by group in first-appearance order)
first if applicable. Then draw the full matrix of coins (draw by slot,
in the replay order) as integers in {0, 1} using the default dtype.
Use the coin keyed by the earlier slot of a matched pair, swapping
when it is 1. No other swaps. Report finite counts. Check the original
two exact-match means in simulation against the analytic answers.
For all three schemes also compute the **exact** expected repeat
contrast by averaging over offsets and coins affecting each edge.
Report edge counts by kind and how many edges can actually change
their exact-match indicator, at each fixed offset.

Recompute tied endpoint ranks on every draw. Condition separately on
each day having a finite contrast. Equal weight to the resulting
day means, same observed Spearman comparison +0.684 as before.
Estimate uncertainty from the independent Monte Carlo errors of these
means. Report the range dropping each date, giving each date equal
weight, and the residuals by date. This is a fixed-sample diagnostic.
No new discovery decision or significance claim. I would expect the
excess on that rank scale to fall below half of +0.357 at **both**
fixed offsets and with independent offsets. Mark unresolved for any
scheme if a date has fewer than 1,000 finite draws or a two Monte
Carlo standard error band for the combined excess crosses that halfway
mark. Agreement of the contrasts would still allow slow changes in
recording, annotation, activity or repertoire.
