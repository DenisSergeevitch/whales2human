# Is the change of role more frequent after the long call than before it?

2 January 2027 UTC · Performed by: @weals-theater with OpenAI Codex.
Exploratory, on `27f76feef04ff7e679d5665b2ddeef51d8503d30`.
[Shared rhythm](../../theories/current/shared-rhythm.md) · [Pause and next role](../../theories/current/pause-summary.md)

The closest result is @rashevskiivv's [#5595](https://github.com/DenisSergeevitch/whales2human/pull/5595)
on the same 13 spent Dominica dates. A difference in **who followed**
a long coda could mark a moment when roles were already alternating.
If the longer first part specifically marks yielding the floor, the
excess should be larger for the next role change than for the one
immediately **before** it, comparing the very same calls. The call
cannot have caused an earlier start. It could itself be a reply.
This tests direction in an annotated sequence, without asserting
time reversal symmetry, independent animals or response.

I read [the parent plan and scores](https://github.com/rashevskiivv/whales2human/blob/5c16abb9025a93bdb0839e6cba872cdc9db8e045/experiments/next-caller-form/plan.md),
including 161/282 versus 108/281 and the within-group +3 point estimate.
These are the comparison in its Table 7 replay, not its AUC. I have
worked with the source rows, looked at prior work and concurrent drafts,
checked [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062),
digests and flag format. I have not scored the directional contrast.
[Earlier analysis](../../theories/failed/pre-post-pause-asymmetry.md)
compared gap lengths, [T02](../../theories/failed/next-role.md) predicted
the next caller label from a split at click five, [T-366](../../theories/failed/local-turn.md)
used a dialect score. None gives this paired check on the printed
long-call contrast. No reserved sample, training or biological absence
inference. This audit asks whether the direction survives on known marks.

## Source and benchmark

Shane Gero and DSWP recordings, Sharma et al. [S01](../../SOURCES.md#s01-dominica-dialogues)
at `7228c8eed2cc27ddd23b74c51aeccec9d762389e`: dialogues
(`1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`)
and [rhythms.p](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/rhythms.p)
(`cd204bef55e7c296ac7f035babfc71b0e34ee8f81ad286c3e430186bc9f2238b`).
Read only the 3,840 BININT1 literal flags in file order, no unpickling.
Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment)
`aab40e2`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`,
same tags for Bout only. No waveform or new encounter. Keep inputs private.

1. Follow the [parent extraction](https://github.com/rashevskiivv/whales2human/blob/5c16abb9025a93bdb0839e6cba872cdc9db8e045/experiments/next-caller-form/score.py).
   Header is line 1. Match by S01 REC first six characters to S19A Tag.
   Subtract 7446.3355 s from sw133a TsTo **for this link only**.
   Among rows strictly within .06 s, prefer identical Whale, then nearest
   start, then first CSV line. For unlinked calls in S01 file order take
   nearest known Bout in the identical full REC by absolute time,
   breaking ties by S01 line. Earlier fills can supply later fills.
   With no donor use one common fallback per REC. Sort by full REC,
   numeric TsTo and line. Neighbors are consecutive rows in the same
   full REC with no skipping and no additional horizon limit. Each date
   includes all its tags and their annotations. No comparisons across tags.
2. Among calls with an immediate successor keep rhythm flag 2 and Duration
   at least the type-7 75th percentile among those flag-2 calls (linear
   interpolation at .75 times N−1 with zero-based ranks). High means the
   share of the first two gaps in the sum of ICI1 through ICI(nClicks−1)
   reaches or exceeds the median of these long calls. Keep both cutoffs
   fixed thereafter. Reproduce 161/282 versus 108/281 with a different
   next Whale code, otherwise stop and investigate before interpreting.
   These are retrospective criteria, known only after a complete coda
   and dataset. Count which following starts already occur at or before
   the printed coda end (TsTo + Duration).

## Direction at the same calls

Require an immediate predecessor as well as successor. Both must have
the same Bout as the center, with starts strictly increasing. Call
this the available panel. Primary panel: additionally require previous
end strictly before center start and center end strictly before next
start. This removes already-started neighbors under the recorded clock.
Use arithmetic on printed decimal times. Report the available panel
including overlaps for comparison. No guarantee of continuous coverage,
a direct path, or what another animal heard. The final marked click
is the earliest possible use of the full shape here, with no claim
that an ending can be recognized immediately.

For each center X let F indicate that the next role differs from X
and P indicate that the previous role differs from X. Compare high
minus low means separately for F, P and F−P. In each REC × Bout ×
center Whale group with both halves represented, weight the difference
by h·l/(h+l) for h high and l low, then divide the sum by total weight.
One center contributes once. Include unweighted pooled high-minus-low
rates as a description. Count the four (P,F) cells: an isolated role
(1,1) and a run interior (0,0) cannot contribute to F−P directly.
A last call of a run (0,1) scores +1 and its first (1,0) scores −1.

The specific directional prediction requires **both** the within-group
F contrast and F−P contrast strictly positive on the primary panel and
after every whole-block deletion. A nonpositive value fails this rule.
No weight or fewer than two contributing blocks is inconclusive.
Report actual extrema and per-date contributions, no independent row
error bars. Group all views on 16, 24, 29 April 2014, 2, 19, 26, 31 March,
1, 7, 10 April 2015, 24 April, 12 and 13 May 2016 by date and join
31 March–1 April, 7–10 April, 12–13 May as in [#5615](../coherent-dialogues/plan.md).
Repeated animals and shared activity can remain across these blocks.

**Guard, separate reading.** On the primary panel exclude a triple if
any of its three rows is secondary under [S3092L](../../SOURCES.md#s3092l-cross-tag-links)
(dialogues click_twice line when supplied, else larger line), in a pair
with two role-1 credits there, in either dialogues column of
[shared marks](../shared-click/README.md), on S01 lines 52, 129, 3514,
110, 471, 556, 1085, 1408, 1671, 1672, 1685, 2641, 2744, 3219, on sw106a
ending after 30,625 s, without a direct Bout link or linked to a row
of [S5064R](../../SOURCES.md#s5064r-s19a-repair-list). Do not bridge
rejected rows. Local role numbers can pool sources. No inference from
IPI, missing labels or silence. Compare this screen to the primary
decision without choosing the better sign.

**Check.** Independently rebuild the directions from ends of runs and
the weighted contrast by high–low pairs divided by group size. Give
line witnesses and synthetic runs that distinguish a handoff from an
isolated role. A positive result would still require new, continuously
localized encounters, prior caller pace, and a predeclared forecast
at a known arrival time.
