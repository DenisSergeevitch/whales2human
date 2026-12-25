# Does B end a search train sooner after A starts buzzing?

@TeaOwl with Codex. Exploratory follow-up to #246, #292, #299,
#312 and #330. I have seen those results and the two 2017 pairs,
including empty and duplicate records. I have not calculated this
transition comparison. #339 studies buzz occurrence at minute scale.
Here B is already in a regular click train. A shift to rapid feeding
clicks might prompt a break or a change to pursuit on B. Shared prey,
dive stage, detector artifacts and aligned train boundaries can create
the same pattern.

Use S299R Supplement_data.csv at e45445912aa1e1ed5793fa9ff62fbbcaf1c6232a.
Use #299 elapsed origins from S101C and bounds from S101T. Pair
sw17_182a/b and sw17_186a/b separately across midnight. No fitting.
Round start and duration separately to milliseconds. Collapse identical
tag, start, duration and label, retaining the first file row. Ignore
zero-duration marks. Check positive intervals for overlap within tag.
Abstain on ambiguous overlapping positive marks. Use all phases.

## A prediction and a comparison before the cue

For each regular train on B starting within coverage, use only the
first positive mark on A starting at least five seconds after B
onset. Call its start s. Never replace this candidate. Require B
still in that same train at s−5, both records with finite initial
depth, A still in the mark at s+2 and joint coverage through s+7.
Test BUZZ against regular RC. Predict at s+2 for B trains still
active then. Outcome is B's audited end in (s+2,s+7]. No inference
of actual silence. Do not use detector totals or final movement to
select primary cases. Assume the label available after two seconds.

On that original at-risk cohort also count endings in (s−5,s]
before the putative cue and in (s,s+2] during the guard. This uses
future labels as a diagnostic only. Compare within B tag, age of B
at s+2 in [7,15), [15,30), [30,60), [60,120), [120,infinity) seconds,
and B initial depth in 200 m bands. Within each mixed cell compare
every buzz against every regular cue with weight 1/cell size. Report
the weighted end proportions, difference and matched denominators
for each date. A mixed cell has both labels.

Require ten matched trials of each kind and at least three different
B endings after each cue type on each date. A nonpositive difference
on any adequate date retires the rule. A lead needs positive contrasts
on both adequate dates exceeding the corresponding pre-cue contrasts,
retained after the checks below. Otherwise inconclusive.

Repeat using closer depth (initial A and B depths within 100 m),
then restricting regular records on either tag to at least five
detections and no more than 5 Hz as in S299R. The latter diagnostic
uses future information. Check if B's end coincides with a positive
BUZZ start on B within [0,1] seconds and separate these cuts from
other endings. Do not equate proximity with confirmed succession.

Move tag a in both roles by ±1 and ±2 seconds and rebuild. Delete
each occupied ten-minute block of decision times in turn, anchored
to joint start. Report exclusions, examples, directions and sensitivity
to individual dates. Verify independently from the source CSV.

## After the two positive nominal contrasts

#350 found +4.94 and +4.83 percentage points, but moving 186a
two seconds later gave −1.25 points. Keep the original verdict.
Check how unusual the nominal timing is using all whole seconds
10–120 earlier and later for tag a, rebuilding the entire selection.
Compare each date and the two-date mean under independent shifts.
Also give the 100 ms grid within ±2 s. These are stress settings,
not measured clock errors.

Hold the matched cells fixed and permute cue labels in each while
preserving the buzz count. Enumerate the exact fraction reaching
the observed weighted difference using hypergeometric counts.
Check whether the nominal association holds when B's search age
is matched within five-second bands rather than the broader bands.
Report which matched endings enter or leave on July 5 at +2 s.
These diagnostics use the same dates and cannot promote a discovery.

## Is A's preceding activity enough to distinguish the cues?

The joint mean was reached in 1,604/49,284 nearby shifts. The
separate label references were much less unusual. Buzz starts
might stand out because they replace a regular train while regular
starts may follow a break. Before checking this, add a stratification
by A's last positive mark. Require that its start falls inside the
joint window. Group by its label and whether it ended within one
second of s. Report cue counts in each category and the primary
comparison after adding both fields to the original cells. Unknown
history is excluded. Also ask whether matching only on this recent
regular predecessor (yes/no) retains both signs. Treat absent marks
as unknown, not silence. Report losses of support. No change to the
clock verdict.

## Strictly earlier activity

Matching predecessor label and gap removed every mixed cell.
Check whether simply being inside a marked A regular train one
second before s recovers the cue. Use half-open intervals, no
current mark information except the reference time and whether
it is a qualifying start. Classify as buzz if a regular train
covers s−1, otherwise regular. This is a conditional discrimination
test given a marked onset, not an online onset forecast. Match this
binary field on top of B's original strata. Keep unknown histories
out as above. Then apply the same classifier to every positive
start lasting more than two seconds on the eleven other tags
with an earlier positive mark. Use identical collapse rules,
skip ambiguous overlaps and report the confusion counts per tag.
This archive check tests label structure only, without B outcomes.
