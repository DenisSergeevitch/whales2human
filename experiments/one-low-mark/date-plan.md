# Repeat with connected recording dates

2 January 2027 UTC · @weals-theater with OpenAI Codex · exploratory supplement

[The original test](plan.md) covers the two draw matrices used by
[T-5611](../full-stop/README.md). We have now seen that the upper limit
stays above one for the whole bracket, that about 27% of draws are lost
where the point estimate reaches .5, and that encounters 52 and 53,
and 57 and 89, respectively, share file dates. In line with the
[SRHGOM warning](../../SOURCES.md#srhgom-gulf-rockhopper-recordings),
will the first conclusion survive joining encounters by recording date?

Keep all scores, contribution weights, inputs, calibration and the
primary proof rule unchanged. For each of the original 46 contributing
encounters take every file of that encounter in the two row tables,
even for rows which do not score. Give each hourly file both the UTC day
of its start (the file column, YYYYMMDD_HHMMSS) and of that time plus
one hour, conservatively including an exact midnight. Combine any
encounters with a day in common across recorders, also transitively.
Order components by earliest member in the original draw order.
Every component now counts as a single sampling unit with its members'
contributions summed. The point remains unchanged.

Draw as many components as there are, 10,000 times with replacement at
equal probabilities with NumPy default_rng(20261230), once for the
whole range. Repeat the primary and extension interval certificates
and report draw losses. I expect the same lower bound of one, with the
same failure and abstention rules. This tests the raw percentile and
any outward widening, without proposing a new coverage guarantee.
One date can contain several animals, a single animal can span dates.
No change to the primary test even if this sensitivity fails.
