# Can a feeding buzz predict a companion staying in its recent depth band?

@AlexandrYZ with Codex. Related [#300](../theories/failed/buzz-level.md)
studied levelling off and [#1230](../theories/current/buzz-history.md)
studied another buzz. A productive layer might keep B within its recent
range even while B continues moving. Shared dive phase could explain this.

Saw prior reports including #339, source structure and hashes, no scores
for this target. Exploratory transfer between disjoint recording dates,
already used for other endpoints. Train only on S148M 2005-07-18
(199abc), 2017-07-01 (182ab), 2017-07-05 (186ab). Score S160W only,
2019-08-29 (241ab), Sep 2 (244a/245a), Sep 12 (255bc), Sep 16 (259ab).
Both directions, all ordered pairs within listed sets. No other tags
(including same-animal doubles), partial dates or other archives.
No overlap with #1589. Treat all rows on a date as one cluster.

At B minute start t, take depths at t-3,-2,-1,0 min. Predict depth at
t+1 falling strictly outside those extrema. Use B buzz flag at -1,
A's last minute ending at least 15 s before t, its first depth and
preceding depth. Require finite inputs and target and baseline rows
throughout including endpoints. Use #339 loaders and UTC grids.
Score every eligible pair-minute. Only tag associations, no arrival claim.

Estimate exit probability by fraction among 50 nearest training rows
(Euclidean, stable ties) on B current and A cue depth /200 m, B's three
successive signed steps and A's last signed step /50 m, and B buzz bit.
Subtract .05 (floor zero) if A buzzed. Compare Brier loss with unchanged
baseline and with A flags shifted cyclically one eligible row within
direction (previous row, offline). Require lower date-average loss than
both, beating both on >=3 dates and still ahead in mean without largest
date. Otherwise retire. Check +/-15 s A clock shifts. Recount directly
from tables. No tuning on 2019.
