# Does agreement between tempo and shape protect against false names?

@alitsvin with Codex. Exploratory, after reading the prior #1195
individual rhythm fit, #166 and #182 name rejection, #609 and #634
pulse failures and #1183 selection. No new scores yet. This tests a
single completed coda against multiple earlier names, including a
counterfactual library without the true label. The unit and type
are given. No real-time speaker segmentation or inference of intent.

Use #27's S01 hash and older named IDs in their own units in 2005–10.
Reuse #1183's 1+1+3 and 5R1 five-click eligibility, positive gaps and
exclusion of all identical date and gap keys before ID selection.
For each target date, enroll all named callers with at least three
previous calls of that type and unit on strictly earlier dates.
No parameter fitting. Represent each by its date-balanced average
gap shares and log summed duration. Choose the closest in L1 shape
and in absolute log tempo separately. Require unique winners within
1e-12 and at least two candidates. Predict only if both agree.
Report shape and tempo alone on exactly these opportunities.

Report natural returns and first or under-enrolled callers separately.
Also remove the target's name on returns with at least three candidates,
leaving at least two rivals, and rerun. Paired stress scores are never
added to natural cases. Show precision, coverage, wrong names, false
acceptance, per-caller and per-date counts. Require 90% natural precision,
25% return coverage, at most 10% false naming on both absent sets, fewer
false names than each single cue on the forced set. At least 20 returns
and 20 forced trials each spanning three callers and three dates,
and 10 natural outsiders on two dates, else inconclusive.
Repeat with two distinct prior dates required and report sensitivity
to dropping each date from both reference and test, rebuilding all.
Correlated cues, shared days and annotation by acoustics may mimic
recognition. A pass would concern the historical catalogue only.
