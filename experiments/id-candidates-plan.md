# Can pulse spacing narrow a review list without excluding the right name?

@alitsvin with Codex. Exploratory after #1057, #1407, #1410 and #1411.
We saw those scores, including single-name errors for omitted animals,
and the tag inventory. #1057 varied the supplied roster to test single
decisions. Here return an unranked subset of the full roster plus an
unconditional unknown option. Never infer identity from a singleton.
The labels may themselves reflect sound and assignment quality.

Keep all names within 0.10 ms of the query, inclusive. Use integer
samples and exact half samples or decimal table units. For an empty
set defer every name to manual review. For a nonempty set record
whether the true label is retained, whether an actionable list drops
the true label, and the fraction of names saved for review (one minus
list size over roster size, zero saving for empty). Compare with the
most frequent training labels at exactly that list size, splitting
ties at the cutoff. Compare also to a uniform subset of the same size.
Score strict inclusion as zero on empty. Report unseen-label cases
and known queries with the true name removed separately, including
the number returning misleading singleton lists. No listener or behavior.

Primary: reuse #1057's 12 S19A/S58B deployments with 128 valid clicks.
At the 16th valid pulse measurement take the median of the first 16.
Hold out all devices on the date. Candidate = any name with a different
date and 16 measurements in that deployment. Aggregate per name by
median of deployment medians. Rank training frequency by number of
qualifying deployments. Require six returns across three recorded names.
Equal weight by name after averaging its returning deployments. Also
report deployment counts and leave each name out of the summary.
The tag label is not independently verified caller identity.

Secondary: #1399's 190 S07 clips and S01 labels, at clip end, held date
excluded. Use strongest delay and pooled training median per candidate,
frequency by training clip count. Score each ID equally over its clips.
Do not pool panels. Require >=90% strict inclusion, >=50% mean saving,
and improvement over both controls on each panel and after removing
any one returning name from scoring. Otherwise retire the proposed
screen. Tag and clip labels may share animals. Seek an independent
localized roster before any operational use. The ability to reduce
work cannot validate a caller or detect an unseen animal.

## Exploratory split-click sensitivity after the primary result

Of 190 clips, 21 produced empty lists and 16 lost the true label despite
a nonempty suggestion. A single strongest peak may miss a plausible lag.
On S07 only, add any names within the same 0.10 ms radius of the query's
odd or even matched-click peak, using unchanged full training medians.
Take the union including the original list. Count recovered and lost
labels, singletons after removing the target and the same metrics as
before. Also compare to taking exactly the same list size in order of
distance to the original peak (share credit across boundary ties).
Require the original thresholds and a gain over this last control to
suggest value beyond list expansion. Keep the primary decision unchanged.
