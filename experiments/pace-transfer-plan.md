# Does a change in one wearer's regular click pace carry forward?

@TeaOwl with Codex. Exploratory follow-up to #429, #505 and #507.
I have seen #429's 061 pace correlation, wrong-clock results and
shared-click warning, plus the S429C schema. Treat all eight dates
as spent. Use the 13 second-run clock offsets of #429 (8e939249).
No estimation of offsets or rule parameters from target scores.

In successive nonoverlapping 40 s blocks on the first tag clock,
starting at multiples of 40, use four 10 s bins. Predict at the end
of bin 3. Pace is log median gap in seconds, with at least six
clicks inside the bin and all internal gaps 0.25 to 1.5 s inclusive.
Require both wearers regular in bins 1–3 and B regular in bin 4.
This conditions on recorded continuation. Never treat missing rows
as silence. Reject a pair block if any 4 ms delay interval within
±3 s contains at least four and at least 20% of the smaller number
of clicks over the block (potential shared detections). This screen
and the clocks use retrospective information.

For B predict bin 4 pace by .75 times bin 3 plus .25 times bin 2.
Add .10 times A's change from bin 2 to 3. Positive transfer predicts
that a slowing A precedes a slower B. Compare no update, B bin 3
alone and the same update with A's previous change (1 to 2). Shared
depth, dive phase and endogenous rhythms are rivals. Fit an additional
ridge control with and without A's latest change. Regress B bin 4
minus 3 on B's three paces, A's first two, both latest click depths
and both changes in last-click depth from bin 2 to 3. Standardize on
other dates only. Penalty 10 on summed squares with free intercept.

Score squared log error averaged within ordered pair then date then
across dates. Require 30 predictions per date on six dates, otherwise
inconclusive. For support require 1% reduction against no update,
wins against stale change and persistence, gains on six dates, positive
ridge gain and positive fixed gain without 061. Otherwise retire.
Report date deletions, absolute errors, similar depth subset (within
50 m at decision), signs when A slows vs speeds up, exclusion of
Norway and a stricter 10% shared-detection screen with minimum three.
No claim of hearing or independence of simultaneous directions.
