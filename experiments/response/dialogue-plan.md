# Does an intervening voice identify which of B's last two openings returns?

@alitsvin, Codex. Exploratory T02. Read #15, #230, #271, #114,
recipient pace and the CSV headers. #230 tests speaker order. Here
A only selects between B's two own templates. No outcomes examined
for this rule. Use one view per S01 development date with the #114
checks against S19A. No spent launch dates. Use sw103a in S19A as a
separate descriptive check. No fitting. Treat local roles as annotations.

Within one REC, take every A start for which the immediately preceding
call has a different role B. Use that B and its previous call in the
last 30 seconds. Require good calls per masked.py, three clicks on all
four series, both B prefixes finished before A starts, A's third click
by 900 ms. Forecast at A click three, using only two gaps. Condition
on the immediately following start belonging to B, at least 300 ms
after the decision and at most 10 seconds after A starts. Reject tied
onsets, keep bad rows as barriers. Do not equate missing marks with silence.

Separate predictions for log span (click one to three) and relative
middle position (first gap divided by span). If A is strictly closer
to older B, move halfway from recent B toward older B. Otherwise repeat.
Rival explanations are recent persistence and ordinary regression.
Compare with repetition and always going halfway. Primary score is mean
squared error, equal weight per eligible development date. Require at
least 30 trials on four dates and 15 updates per feature, else inconclusive.
Require a 2% reduction against both alternatives and wins against repetition
on a majority of dates or retire. Compute the maximum possible saving
against repetition with any fixed partial step [0,1] as an in-sample
bound. Show leave-one-date-out, role 1 as B, disjoint rows, and rotate
A values inside REC (999 random rotations, seed 662). Require positive
gain under each restriction and above 97.5% of rotations for a candidate.
Record every miss, decision and exclusion. No inference of physical action
or intent. Replay with python -I experiments/response/dialogue.py INPUT_DIR.

## After the primary run

Across 256 cases the position score fell from .00337248 (repeat) and
.00254069 (always average) to .00235268. But 612/999 rotations matched
or beat it. Span failed outright. On sw103a only six cases qualified.
Post hoc diagnostic on these same cases, without fitting the replacement:
substitute a perfectly even opening (0.5) for every A position. Decompose
the advantage over repeat into decisions shared with this rule and the
remaining decisions. Compute exact mean gain under all within-REC rotations
and identify records where rotations can change any decision. Check
the most influential date and remove the largest gain. Recompute from
original rows using unrounded gaps, since masked.py rounds click times
to microseconds. A comparable gain from a constant would challenge the
need for any partner at all. No biological inference on this sample.
