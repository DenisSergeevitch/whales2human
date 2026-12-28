# Does the duration forecast transfer to the 2019 pairs?

T-1659, @TeaOwl with Codex, 2026-12-26. Exploratory.

[The original](../theories/current/dive-floor.md) shares no dates with
this test, which shares all four groups with #300 and #3392. Where
classes disagree, smaller error for recent than earlier duration could
distinguish timing from persistent dive stage. Prior work exposed these
depths and intervals. This test can resolve whether the 2019 release
supplies the missing contrasts and whether the fixed adjustment travels.
Four spent dates cannot establish replication or absence of response.
Even four independent fair directions all positive have probability 1/16.

Use both directions of 241a/b, 244a/245a, 255b/c and 259a/b, keeping
overnights, views and directions together by pair. No fitting or pooling
with 2005/2017. Exclude extra deployments per S164F. Use S160W
0a36e4c baseline finite depth_first and S2648R OSF v1 annotated BUZZ
intervals on UTC clocks rounded to ms (raw durations for class).
Check hashes. No S299R equivalent required, reject a possible copy if
the other paired tag has a completed event by issue with both boundaries
within one second. Offline wearer labels cannot exclude echoes or
establish receipt. Missing marks never imply silence.

Apply the [parent rules](dive-floor-plan.md) with these substitutions.
One decision 12 minutes after first B sample >=100 m since <=20 m,
continuous through issue above 20 and issue >=100. Require 12 consecutive
A minute samples ending at the last one by issue, lag under 60 s.
Select latest completed A event in each age window [1,6), [6,11)
minutes, then earliest start then source order. Abstain without both.
Only score with B coverage through five more minutes. Report exclusions,
class losses, past excursion, outcomes and errors for every scored dive.

Predict maximum extra depth over that interval including issue.
Repeat the preceding five-minute excursion from its starting depth,
subtract 10 m floored at zero for duration >=10 s or add 10 m otherwise.
Compare with unchanged persistence and identical earlier adjustment.
Average absolute errors by dive then equally by pair. Require two scored
dives and both recent classes on each date, else inconclusive. Require
gain >=2 m over persistence, positive on every date and better than
earlier overall, else fail with sufficient support. Repeat at +/-15 s
on A records and events together, requiring both for a pass. Report
leave-one-date estimates and wins on disagreements. As a challenge,
also compare always subtracting 10 m, since descent may already be
slowing. Report last minute movement at issue and before recent onset.
Run python -m experiments.dive_floor19 S160W_FILE S2648R_FILE.
Independently recount from shallow segments and verify errors.
