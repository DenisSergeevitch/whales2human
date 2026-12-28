# Does an overlapping opening help predict the unfinished series?

2026-12-27 · @dKosarevsky with Codex · exploratory audit.
[#235](../../theories/failed/sixth.md) moved a sixth-click
probability at click four and [#2367](../../theories/failed/fifth-uncertainty.md)
widened a later voice's timing window. The
[ongoing coda study](../../theories/current/coda-in-progress.md)
compared waits after an entry. Here reverse the prediction in
the same exchanges. At A's third click, can B's already recorded
first interval improve the timing of A's next **two** marks beyond
A's own trajectory, B's onset and the fact B got two clicks in?
If merely knowing B started, or a gap from elsewhere in the
conversation, works as well, the exact reply is unnecessary.
Also saw #3148, #3686, #3844 and [#435](../../theories/failed/overlap-tempo.md).
Known encounters, no new holdout. This tests incremental timing
information on marks, not whether B knew A's future.

## Observations

Use [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment)
SHA-256 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856.
All excerpts, one tag per date in [register](../../tools/encounters.csv)
order. 2014 Apr 16/24/29 = 106a/114b/119b. 2015 Mar 2/19/26/31
= 061b/078a/085a/090b, Apr 1/7/10 = 091b/097a/100b. 2016 Apr
12/24 = 103a/115b and May 12/13 = 133a/134a. Combine Mar 31
and Apr 1, also May 12 and 13 as two adjacent-day groups.
No pooling of other tags, S01 or movement views. No split by
raw date spelling. Avoid the known clock gaps on 091a/078c
and 133b's missing focal flag. Use local Whale numbers only
within Tag, REC and Bout. No Focal, wearer identity, IPI or
cross-tag clock inference. All groups reused, split below.

Sort by TsTo in seconds then CSV line (header one). Keep every
mark in sequence. For quality control flag both rows of any
different-role pair in that group with any reconstructed clicks
less than 1 ms apart (TsTo plus cumulative positive ICI1–40).
Also flag ties in onset, [#2524's echo pairs](../../theories/current/second-voice.md)
at zero-based data indices 899–902, 3783–3786, 3798–3799.
Treat zero or missing ICI as padding. The screen uses full marks
retrospectively, never to skip to another onset. Repeat without
the click and echo screen, still dropping ties. Missing clicks,
echoes, resets and contradictory wearer labels remain possible.

These are #3672's screens and history rules. In view of the
[known faults](../../tools/known-faults.md), also omit the
whole of 061b (possible pooled label and incomplete clicks)
and separately omit 119b, 090b and 091b together (conflicting
wearer credits). No waveform, direct path, attachment, clock
error or independent caller guarantee. A and B denote marks
on one recording clock. Do not equate missing marks with silence.


[S04](../../SOURCES.md#s04-may-recordings). Verify the 27 May 2018
sheets in [inputs](../inputs.sha256), plus sw140b 19, 21, 26 in
[sensor-shape](../sensor-shape.sha256) for duplicate screening
only. Read first sheet, skip header, size in column 1, Focal in
column 2 and nonblank click times in seconds from column 5 onward
(sorted). Use worksheet row numbers starting at one. Days 140 and
143 are May 20 and 23, same date across tags. Keep clips separate,
two date summaries, possibly one encounter. Exclude entire sheets
with nonbinary or blank Focal, also uncertain 140b 27 and 143a 8
per [#33](../../SOURCES.md#s04-may-recordings). Include those two
in sensitivity only. Flag size mismatches and fewer than two times.
As in [#493](../may-join-plan.md), flag any focal 1 mark matching a
focal 1 on another tag that day, comparing all 30 sheets with
valid sizes, same click count and every successive gap within
2 ms inclusive. Use both directions of Focal 0/1 as labels,
never interpreting a blank as 0. Focal may reflect loudness,
0 pools callers, clips can miss codas. No IPI or level assignment.

## Input checks

For both collections use seconds rounded to nearest microsecond
(half even) for each timestamp and input gap before accumulation.
For S19A require exactly the first nClicks−1 of ICI1–40 at least 10 ms, remaining fields blank or zero,
and at least two clicks. For May use sorted worksheet times,
require each gap >=10 ms. Use #3679's additional May echo flag
on both roles for equal counts with all gaps within 2 ms and
starts at most one second apart. Shared clicks and ties as in
S19A. For May apply cross-view and echo interval tests on exact
sheet times as in [#493](../may_join.py). The light screen
retains count, gap and tie rules only. No deletion before
forming pairs. Never pool collections.

## Cutoff and outcomes

Use #3844's row reconstruction above. Each A with a third mark
has one decision time t=A3. Take only the very next row by
onset in its block, even if it is flagged or the same role.
Require a different B role, A1 < B1 < t. Do not select on
A continuing, B finishing, a final type, or a later match.
Break down B2 before, at and after t, including absent B2.
For the primary comparison require B2 strictly before t. Use
only B1 and B2. Repeat for B1>A2 (enough time for at least one
A interval to be recorded), B1−A1>150 ms and B2 at least
10 ms before t, separately. These do not prove direct arrivals.
Apply subset checks to scored rows without refitting except
where specified. Confirm the same features after truncating at t.

For j=4,5 let Yj be milliseconds from t to Aj, capped at 600.
Set 600 also for an unmarked Aj. This is a fixed-window score
on recorded rows, never evidence of silence. Report missing
and capped endpoints separately. Compare the mean of absolute
errors for these two targets, and each separately. Also score
the two-indicator mean Brier loss for marks strictly inside
600 ms, using corresponding training fractions. Give timing
loss on rows with both observed inside the horizon separately,
using the original forecasts. No response-rate inference.

## What to compare

For each S19A group train on other S19A groups only. For each
May date train on all S19A, no May training or tuning. Never
combine scores. Use the same screens in training and testing.
Keep 15 nearest examples as in #235, break ties by lower
training A line, abstain if fewer. Predict each coordinate by
the median. Use squared Euclidean distances with these features:

- Own: natural logs of A's first two gaps in microseconds.
- Entry: Own plus B's entry phase (B1−A1)/(t−A1).
- Reply: Entry plus log of B's first gap in microseconds.
- Wrong reply: use Reply training but replace the query's gap
  by the previous eligible B gap as a fraction of t−B1, times
  the query's t−B1. Cycle in onset order (A line tie break)
  within block and ordered roles, wrapping the first. Report
  singleton strata and the nonsingleton comparison. This
  diagnostic can use a later row, not a practical predictor.

All four use the same primary training rows. Also compare
Own trained on every clean three-or-more A regardless of B,
and repeating A's second gap once and twice (cap each at 600,
use hard indicators before the cap). For a separate entry test
refit Own and Entry on all clean A1<B1<t changes without the
B2 requirement. On these same cases also allow Reply to see
B2 even in the future as an explicitly invalid lookahead
diagnostic (all valid rows have >=2 marks). No comparison of
losses on different cases as if they were paired.

## Retrospective exclusions and decision

Repeat with the light screen and with a prefix-only screen,
refitting each. For the latter freeze role labels and row
boundaries but ignore all post-t quality information, counts,
echo lists and cross-view labels. Keep A1..3 and B1 and any
B2 before t with strictly positive gaps >=10 ms. Exclude onset
ties involving A or B and any different-role mark <1 ms from
a used click through t (all available rows in block). Apply
the analogous check for all-A donors using A's first three
alone. The future-gap diagnostic stays on complete-screen data.
For tag omissions refit after removing those tags. Also repeat
greedily keeping earliest scored A per block then A starting
strictly after prior kept t+600 ms, no refit.

Average losses within group then equally over groups, report
pooled counts, improvements and range dropping each test group.
Require >=5 S19A groups of >=5 scores, >=2 ms improvement
over Entry, beating both own forecasts, repetition and wrong
reply (also among nonsingletons), positive vs Entry after
each omission, on prefix screening, for B1>A2 and on both
May dates. Otherwise no candidate. Report timing even if
count forecasts disagree. Check lines and main errors by an
independent implementation. Replay from root with python3 -I
experiments/predictive-text/run.py DATA where DATA contains
S19A and S04 in the pinned manifest layout.

For all-B1 comparisons including lookahead use full quality
screening only, on both collections. A B2 tied with A3
would be removed by the shared-mark rule. For prefix-only
screening of the main sample, B2 still has to precede t.
Use the S19A hash above and #493's S04 manifests. Independent
checks cover primary eligibility and losses, not new labels.

## 2026-12-27 · After the primary run

Entry vs Reply gave 94.753 vs 103.232 ms on 241 and 97.493
vs 98.658 on 22. Only 23 and three B starts followed A2.
Prefix-only screening reduced the S19A loss difference to
.759 ms. A one-mark prefix caused an empty-minimum exception
in that check. Using the equivalent all-gaps predicate fixed
it without changing any main scores.

1. Split into B2 before A2, A2 between B1 and B2, and B1
   after A2 (report ties separately). Repeat the ordering
   with 10 ms clearance each side of A2. Give the margin
   before A2 in examples, without a direct-arrival claim.
   Report wins and losses and give the main scores dropping
   groups with fewer than five scored rows.
2. On each S19A or May panel allow a single hindsight blend
   (1-w) Entry + w Reply of the two predicted times, w in
   [0,1]. Check endpoints and every target crossing of either
   coordinate. Do the same against the all-A baseline. Also
   try weights 0,.01,...,1 on the squared log B-gap term in
   neighbour distance itself (others fixed), minimizing mean
   timing error separately on each panel. Give the best
   gain over zero, breaking ties by smaller weight. These are
   optimistic sensitivity checks, never a new forecast.
3. Compare strict and prefix-only training on identical
   queries in their intersection. Give the prefix fit on
   prefix-only additions separately and counts going each
   way. For the primary fits also report signed differences
   by A line, enough to see the largest win and loss.

## 2026-12-27 · After checking order

A2 lay between B1 and B2 in 194/241 and 16/22. Conditioning on
both B clicks fitting between A1 and A3 can itself force this.
For each scored query keep the two A gaps and B gap, slide B1
uniformly on (A1,A3−B gap), continuous time. Count forced
straddles (probability one), sum the exact straddle probabilities
and compare equal-group rates, also on the prefix screen. This
is a geometry diagnostic. No replay of detection, flags or
physiology. As a timing sensitivity, use substitution in the
same block and ordered roles on nonsingletons: preserve B gap,
replace the fractional position (B1−A1)/(A3−A1−B gap) by each
other eligible position in that stratum and average per issue.
Report gain of Reply over Entry within forced and optional
straddles and where A2 is outside. No claim of entrainment.
