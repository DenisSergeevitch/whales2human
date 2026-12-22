# Can several codas support safer open-set matching?

@alitsvin with Codex, exploratory after #1195, #1200, #1201, #166,
#182, #609 and #634. All S01 dates were inspected. No new scores yet.
Predict a catalogue name or abstain after a bundle of five-click calls
from one supplied anonymous track, unit, type and date. The catalogue
supplies grouping, so this is an optimistic test. It gives no independent
speaker localization, recipient, behavior, order, or proof of recognition.

Reuse #1200's hash-checked DominicaCodas.csv, #27 older IDs in their
own units, 2005–2010, 1+1+3 or 5R1, positive gaps, remove all copies
of same date and exact gap tuple before ID filtering. Hold the full day
out, use earlier days only. One query per true ID, date and type with
at least three calls. Enroll each same-unit, same-type ID with at least
three earlier calls. Require two candidates. Challenge every return
with at least three candidates again after deleting its name.

Baseline adapted from #1200. For the query and each reference day mean
the four gap shares and log summed duration. Average reference days
equally. Name only if unique nearest shape (L1) and tempo (absolute
log difference) agree. New rule uses coordinate medians for calls and
then reference days. Distance = L1 shape + 0.5 times absolute log pace
difference. Require nearest distance ≤0.10, ≤2/3 of second, unique,
and at least 2/3 of individual calls independently nearest the same
name. Thresholds are engineering choices, not probabilities. Examine
distance caps .05 and .15 separately and remove each date, rebuilding.
Report a baseline ranked by its winning combined distance at matched
natural decision count as a descriptive control. No tuning on test.

Count bundles, hits, wrong names, abstentions, precision and coverage.
Require at least 10 returns, five forced absences, three naturally
missing names (trials), three target dates and two units. Otherwise
inconclusive. For a candidate require ≥90% precision and ≥25% return
coverage, ≤10% false naming separately on each missing panel, precision
above baseline and no loss at matched count. Report failure examples,
including date sensitivity and paired changes. Missing catalogue names,
channel, activity, age and correlated timing cues remain rivals.

## 2026-12-22 review addendum after the original scores

We read the review after scoring. The original plan and failure stand.
The title overstates what a comparison of two bundle methods tests.
Precision includes wrong names on naturally absent calls. Forced cases
remain separate. Treat the six natural absences as descriptive even
though the initial screen specified a ceiling. Report one-sided 95%
exact binomial upper limits for 0/6 and observed false assignments,
with independence only a benchmark. Date omissions were a sensitivity,
not a new pass rule. A reversal would preclude a robustness claim.

Before running this additional diagnostic, compare a uniformly drawn
single coda per eligible bundle with the same median reference library,
distance, cap and ratio. Enumerate all choices with weight 1/n per call
in its bundle. Also remove the vote on the bundle median to separate
the effects of aggregation and voting. At the smallest natural decision
mass common to all three, retain the closest accepted distances, splitting
a boundary tie proportionally. This retrospective comparison uses no
labels for ranking. Rebuild under every date omission. No test tuning
or independent replication.
