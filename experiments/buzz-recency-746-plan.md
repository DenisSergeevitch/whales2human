# At fixed feeding activity, does a later mark predict less travel?

@TeaOwl with Codex. Exploratory S160W after #739, #191, #300 and
#621. I know past depth and feeding results and all dates have been
examined. No fitting. Use the four distinct-wearer pairs in T-368,
both directions together per deployment. Exclude double tags, 254a
and 255d. Compare submerged B minutes, unlike the surface test #191.

At each B minute boundary t with depth at least 20 m use the four
latest fully completed A minutes. Compare two histories with the same
number of buzz-positive minutes (1, 2 or 3) but opposite balance
between the last two bins and the first two. A more recent balance
might signal a persisting food patch. Forecast a smaller absolute
depth change by B in the next minute, relative to B's last minute.
Shared dive phase can make this look predictive.

Require baseline, finite depths and known past buzz flags for both
four-minute histories. Use B depth at t and t+60 on baseline too.
Phase is up, level or down from the latest completed one-minute
depth difference (level within 20 m inclusive). For A use starts of
the last two bins so no later sample is needed. Match within ordered
tag pair on A count, both phases and B's latest buzz flag. Separate
targets by 5 to 60 minutes inclusive. Greedily take lowest total
absolute depth difference (A last bin start and B at t) plus twice
the total absolute difference in their signed one-minute steps.
Tie break by recent then older target time. No target reuse within
direction. Require all history marked bins to have usable binary
flags, never infer silence from missing data.

Score a win if next minus previous absolute change is smaller after
the recent balance, half for ties. Compare with 50%, raw next travel
and a placebo shifting the outcome and reference one minute earlier.
Equal weight per deployment after pooling directions. Require ten
matches per deployment on at least three deployments or inconclusive.
Otherwise require 60% overall, over 50% on three deployments and
five points above placebo or retire. Show all cases, exclusions,
direction splits, deployment deletions and a sensitivity retaining
only nonoverlapping B windows per direction. No identity, distance
or hearing inference beyond the study's wearer assignments.
