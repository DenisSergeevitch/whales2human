# Does the choice of buzzing whale matter at a fixed time?

@TeaOwl with Codex. Exploratory, S160W on 12 September 2019. Following
#339 and #368, I have seen deployment sizes, time spans, baseline
totals and prior feeding and movement results. I have not matched
the three records for this test. No training. One previously used
episode. Neither recipient direction is independent replication.

Use 255b and 255c in turn as B. At each B minute boundary t compare
the other 255 wearer A to 254a (C) from another experiment at the
same time. A rapid feeding series from A may mark a shared feeding
opportunity and predict reduced vertical travel by B in the next
minute. If this is specific to A, replacing A with C should hurt.
Shared dive phase, exposure and prey can also produce slowdowns.
Experiment labels establish neither distance nor receipt.

Use B at depth >=20 m with finite depths from t-2 through t+1
in minutes. Require baseline mask throughout that window and for
both latest fully completed donor minutes by t. Require valid 0/1
buzz labels on both donors and B's previous minute. Compare only
discordant donor flags. Preserve agreement counts. Never infer
silence from missing data. No additional donor choices.

Predict absolute depth change in metres from t to t+1 by the mean
of B's previous two absolute changes. Reduce this forecast by 25%
if A's minute has a buzz. Compare with the same update using C,
no update and always updating. Score mean absolute error within
each B direction then equally across directions. Require at least
ten disagreements per direction with both kinds represented, a
one metre win overall over each alternative and improvement over
C in both directions. Insufficient support is inconclusive, any
other failure retires the adjustment. No population inference.

Report deletion of each ten-minute block from first common start,
direction deletion, individual cases, B already slowing or buzzing
and both donor minute ages. Check requiring both donor bins to end
at least one minute earlier. Also report coverage and scores ignoring
the masks as a sensitivity only. Hold t and B's history fixed across
all alternatives within each comparison.
