# Do two local roles draw closer in click count over three returns?

Exploratory, 2026-12-22, @embriodead with Codex. Base ab31854e2.
[Parent #1170](https://github.com/DenisSergeevitch/whales2human/pull/1170)
and [@abarsegov's checks](https://github.com/DenisSergeevitch/whales2human/pull/1170#issuecomment-7942417678)
already exposed repetition, exact matches, several examples, counting
ambiguities and date imbalance. I checked timing support from the 1,433
parent assignments, finding 43 early, 20 later, 17 May and one EC2
maximal paths with three or more returns. No scores for these tests yet.
[#251](https://github.com/DenisSergeevitch/whales2human/pull/251)
tested direction conditional on changing. [#1002](../theories/failed/sync-buildup.md)
tested co-onsets. Here we keep unchanged counts, separate partial
approaches and test paths against matched own-role continuations.

## Same events, no fresh test set

Use [S19A](../SOURCES.md#s19a-retagged-deployment) aab40e2 with
[S01](../SOURCES.md#s01-dominica-dialogues) 7228c8e date and clan
audit and [S04](../SOURCES.md#s04-may-recordings) 27 launch sheets
(15 with both and only binary roles), verify hashes. EC1 views in
order 106a 114b 119a 061b 078a 085a 090a early, 091b 097a 100b
115b 133b 134a spent, May 20 and 23 2018 separate from EC1, EC2
103a April 12 2016 descriptive. Keep each date intact and omit all
other simultaneous views. Same dates, repeated individuals possible.
No fitting. Prior movement, detection, direct paths, identity, coverage,
hearing and onset of preparation unknown. Only anonymous annotations.

At each B onset use #1170 eligibility. P is previous B in the recording
within 60 s, finished. A is the last other role to finish at least
250 ms before B among those starting after P and before B. Exclude
ties as in parent and unknown intervening endings. Observe B count
at completion. Unmarked time cannot establish silence.

## Two contrasts with equal date weights within panel

1. Score +1 if |B−A| < |P−A|, −1 if greater, zero otherwise. Include
initial ties. Compare with the mean over all assignments of A counts
from the same recording, P role, A role and exact P count (including
self). This leaves the actual B trajectory, regression to typical
counts and the cue distribution intact. Report all cases, number with
distinct decoys, and the difference in strict partial approaches
(min(P,A) < B < max(P,A)) using the identical comparison for decoys.
2. Link (P,A,B) to (A,B,C) by exact mark IDs. Use the first five
marks of each maximal chain with at least three returns. Never select
on initial distance. Record all four successive absolute differences.
Primary score is first distance minus fourth. Also require progress
after the first response (second minus fourth). For each of the two
roles independently take every possible starting mark in its recording
with the same starting count, followed by its next two or one marks
cyclically. Average the distance at each step over their Cartesian
product, including the actual path. Subtract expected from observed
shrinkage. This fixes both starting counts and preserves ordinary
within-role transitions while breaking alignment. Chains can share
marks. This is a retrospective trajectory comparison conditional on
continuation, not an online prediction of who starts next.

Report per-date estimates, date deletions, pooled scores and upper
whole-date sign tails under symmetry for the two main contrasts.
Minimum support per contrast for a directional decision is 4 early
and 3 later dates and both May dates with at least one alternative
cue count or final distance. Give constant dates zero contrast if
they have cases. Candidate requires positive excess in all three
panels, both EC1 tails <=.025, stable signs deleting one EC1 date
and positive excess for progress after the first step for chains.
Retire a consistent positive rule on this sample if any adequately
supported panel is nonpositive, otherwise inconclusive if gates fail.
No evidence of absence or independent confirmation.

## Falsification and stopping

Collapse adjacent marks separated by at most 0.5, 2 and 10 ms
throughout, retaining original onsets, ends and paths. Recompute
all controls. Also check without wrapping continuations, without
sw061b00 and the two disputed May sheets, without overlapping P/A
or ongoing competitors (restrict existing paths), other-role times
shifted by ±100 ms (rebuild paths), and a greedy mark-disjoint
subset in start order for paths. Report support losses. Check
chronology and count the primary contrasts again separately using
the pinned parent selector and explicit enumeration. Do not tune
cutoffs. Run python -I experiments/count_convergence.py "$D".

## Post-score diagnostics

The registered early and May path contrasts were negative. Two paths
(085a 1720 and sw143a_Coda_7 row 22) reached final gaps of 16 and
18. None of 81 paths strictly narrowed at every step. Check leverage
by removing each path in turn and, separately, the two named examples.
With all paths retained replace the size of shrinkage by a bounded
score (+1 closer, 0 tied, −1 wider) on both actual and reference.
Also tabulate the nonincreasing sequences with a strict net decrease,
and condition descriptively on unequal starting counts for both tests,
keeping identical starts in each reference. Count uncertainty from
the same three resolutions. No change of primary endpoint or decision.
Check that timing-only eligibility is unchanged after hiding later
onsets and the target's gaps. Compare every primary and resolution row
with the pinned #1170 parser and separately enumerated controls.

### Last descriptive check

Of 38 paths that started apart, 12 narrowed and 11 of those never
widened. Only one narrowed in at least two steps without a widening.
Tabulate this definition against the matched paths, with no new
hypothesis test. Among single returns starting apart, 158 moved closer
and 83 farther. An initial subset summary kept decoys with equal
starting counts (+.01354 early, +.01190 later, +.03254 May). This
gives decoys fewer chances to approach. Restrict decoys as well and
retain the comparison including ties as primary. Repeat after merging
close marks. Stop after these checks.
