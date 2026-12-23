# T02 · Does a pair divide changes between its members?

2026-12-22 · @Nafarion with OpenAI Codex. Exploratory after local
0/17 vs 13/163, broader 8/51 vs 43/299, #268, #872, #158 and
#1571. The naive fixed-margin probability of zero is already .263.
Rebuild that selection first. No new encounters or identity claims.

Use #1287 S19A seven development views with S01 section crosswalk.
Collapse zeros, omit the three incomplete blocks, break at gaps
under 10 ms. Define a transition as adjacent usable calls of the
same local role in REC, positive end-to-start gap <=8 seconds.
For every wearer transition B choose latest other completion A
strictly between B's prior end and its start. Require A itself has
a transition, ignore tied completions. No fallback. At B onset,
predict B's label change from A, before B's intervals are known.
Pair IDs are REC and local other role. Compare with circularly
rotating A transitions in chronological order within pair (include
identity in analytic mean). This keeps marginal rates. Repeat
with waits <=5 and <=12, decision tree labels, reversed direction
(one local other target at a time), ±2 ms other shifts and no
third role active from first prior onset to target end.

1. Stabilizer. When A has two consecutive changes vs two repeats
in its latest three calls, does B repeat more? Also look for
persistent specialization by asking whether the more changeable
side in the first half of each pair stays so in the second (>=6
rounds, split at floor, report ties).
2. Alternation. Fewer both-change rounds than rotation and more
opposite-side successors among consecutive one-sided change events
than random ordering of those events per pair. Allow intervening
both-repeat rounds, reset on joint change or >8 s between rounds.
Also compare B switch rate after change vs repeat, conditioning
on previous B type and day.
3. Transfer. After two successive rounds with B stable and A
changing at least once, does B alone change next? Pool both
orientations, compare with two rounds of mutual stability using
the same oriented outcome. Require consecutive linked transitions
on both sides. Compare to rotation and show raw examples.
4. Compensation. On rounds with unchanged type and count on both
sides compare log mean interval changes. Require more opposite
directions and smaller mean absolute sum than rotation. A zero
change does not count as opposite. Repeat with all transitions.

Require >=30 eligible cases (10 per comparison arm), four dates
with informative variation, >=5 percentage points in predicted
direction (also >=5% error reduction for compensation), positive
on most informative dates and on dropping each date. No strong
claim if controls fail. Verify main counts separately from CSV.

## After initial outcomes

5 joint vs 5.104 expected, 0 transfers in 9 oriented opportunities,
66 opposite changes vs 68.86. Verify with separate decimal histories
and explicit rotations. Check all three earlier windows for prior
role overlap and inspect the actual joint rows. In response to small
support, add descriptive relaxed handoff after one round. Contrast
a stricter non-overlap panel where A starts after B's prior end.
Check whether opposite changes preserve the arithmetic mean rate
instead of the geometric mean interval. Check timing of call starts
with three linked calls per side (two successive inter-onset periods).
Remove each date from primary comparisons, inspect dominant date
and the 0/17 result under rotations by role within section.

## After secondary cadence result

Mean absolute log-period sum .254 vs .277 but 62 opposite vs 64.17.
Separate magnitude clustering (sum of absolute changes) and sign
balance. Compare cancellation min(abs(x),abs(y)) when opposite,
identify contribution of the biggest groups, date deletion and
1999 pair rotations. Verify exact shifts on primary intervals
and joint changes. Check preceding B types behind matched rates.

16/1999 cadence rotations at least as low, but one long section
contributes 2.59 of 3.06 total benefit. Test rotation only between
rounds at most eight seconds apart in contiguous blocks. Compare
absolute mismatch between magnitudes, holding signs aside. Check
single-section removal. These are post-selection diagnostics only.
