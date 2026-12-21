# T02 exploratory length forecast, frozen before scoring

Prior exposure: W01–04 summaries and W03 examples, S01 header and role counts,
open proposal titles on pace and opening gaps. No return-length scores inspected.
Question: at the annotated start of role 1 (B), does the last intervening
other voice (A) predict B's total click count better than B's own previous count?
This is conditional on a start, not a forecast of whether B returns.

Use Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues), development only,
one preselected tag per date (106a,114b,119a,061b,078a,085a,090a).
Within REC sort by TsTo. For each B start use the immediately prior start
if non-B and the most recent prior B. Both must have ended strictly before
the target, both onsets within 10 seconds, no onset ties among the three.
Require different counts. Do not equate annotation labels with known animals.
Do not score later dates. No fitting.

Primary: exact hits copying A minus hits repeating B, paired on the same starts.
Report both misses, exclusions, date counts and range dropping one date.
Challenge shared local repertoire by replacing A counts with all nonzero
cyclic shifts within REC on eligible rows (exclude singletons for this check).
A candidate requires positive pooled gain, positive gain after dropping any
one date, and more hits than mean rotated A on rotatable rows. Otherwise
retire the forecasting rule here, or call inconclusive if fewer than two
dates or no rotatable records. No causality or replication claim.
Independently recount via a second implementation. Next test requires
unseen encounters and independently separated callers.
