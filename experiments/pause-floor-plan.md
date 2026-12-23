# How many short switches does the calling order force?

T-1268 follow-up · @d0kukin with OpenAI Codex · 22 December 2026 · exploratory

An A–B–A sequence leaves only A's own pause minus B's duration for **both**
gaps. If that budget is below 2.5 s, both switches have short gaps wherever
B fits. How much of the apparent timing advantage is unavoidable this way?

I read [#1268](../theories/current/shared-pause.md), its code and its published
counts before planning. The 2.5 s cut was suggested there after scoring.
[#1316](https://github.com/DenisSergeevitch/whales2human/pull/1316) compares
tags. [#1288](https://github.com/DenisSergeevitch/whales2human/pull/1288)
shuffles intervals and [#1324](https://github.com/DenisSergeevitch/whales2human/pull/1324)
changes labels in S01. Here keep both the label sequence and every within-label
interval. I checked the S19A digest, schema and precision, including that
durations exceed 10 ms. I have not computed the bounds.

## Fixed sample

Rebuild [T-1268](shared-pause-plan.md)'s **all-pause** sample using the pinned
[S19A](../SOURCES.md#s19a-retagged-deployment) table, its [date key](galapagos-ocean/extensions/dominica/deployments.csv)
and [release cuts and tie handling](shared_pause.py). Require the same
1,049 targets and 415 changes. Group by tag and REC. Split at ties, gaps
between starts over 10 s and overlaps of adjacent codas. Keep maximal runs
of at least four. Score the fourth and each later start. Use decimal source
times and reconcile every target against the parent code before interpreting.

All [14 S19A dates](../tools/encounters.csv) are reused. They include the seven
S01 development dates, the six later S01 dates and 12 April 2016. No fitting
or reserved sample. Same-day tags can repeat calls. Individuals recur across days.
The unit is a marked start on a recorder. Whale is a local label. Duration
and TsTo define annotated ends and starts. Missing marks, echo, travel time,
clock error and unverified identities preclude claims about a listener.

## Decision fixed before solving

At a given start guess a label change when the pause since the previous
end is **strictly below 2.5 s**, otherwise repeat. Compare correct counts
with always guessing repeat. This binary check differs from the original
regression on the shared range. From the published bins we expect 259
short changes and 93 short repeats, hence 166 extra correct guesses.

In each run independently slide each label's complete sequence by a constant.
Keep all durations, order, non-overlap and the 10 s start limit. Ignore
absolute endpoints and other runs. This is a conditional calculation on fixed
selected windows, with the answers and later returns known. It is neither
a live forecast nor a model of independent animals.

**Prediction.** Even the smallest jointly attainable number of short
changes exceeds the fixed number of short repeats, pooled over targets.
Equality or a reversal defeats this claim. Give feasible placements attaining
the minimum. Distinguish switches short at every placement individually from
those that cannot all become long together. Report no verdict on a sample
mismatch or unverified optimum.

For each adjacent pair with pause g and roles a,b, the new pause is
g + shift[b] − shift[a]. Bound each difference by paths through the other
roles. Find the largest compatible set of inequalities making switches at
least 2.5 s long. Recheck the optima separately and test boundary cases.
Replay with `python3 -I experiments/pause_floor.py "$D"`, using the same
external input root as T-1268. Include a way to list every miss and bound.

Show per-date totals, removal of each date, the range over one scoring tag
per date, and a check that breaks at omitted rows. Also count individually
forced short switches using only each four-mark window, without later calls.
These checks qualify the pooled answer. No sampling p-value or translation
claim follows from a deterministic bound.

## After the primary score · How much does seeing later calls buy?

The initial calculation and a separate Z3 formulation agree on 141 individually
forced switches, 93 from four marks alone and 197 short switches required
jointly. I then found a direct check using 141 single targets and 56 disjoint
pairs. These are results on the same material.

Before calculating the intermediate count, repeat the **individual** upper
bound at each target using its entire run up to that start and nothing
later. Report how many of the 48 additional constraints come from longer
history and how many require later calls. The target label is given. This
post hoc split cannot forecast that label or change the primary decision.

## After constructing the placements · Boundary check

One valid construction puts 79 scored pauses at exactly 2.5 s and 50 at
zero. No observed target pause equals 2.5 s. Before trying a stricter
construction, ask whether the **same** optimum can also be attained with
at least 1 ms of space at every change of label and every scored switch
at least 1 ms away from 2.5 s, in either direction. Keep the original
10 s limit. Report any run that fails. This checks the construction,
without estimating the recording error or changing the classification rule.
