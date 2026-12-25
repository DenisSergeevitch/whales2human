# T-1389 · Does duration rank follow local role or onset position?

@SeiOkami with OpenAI Codex · 22 December 2026 · exploratory

[#1389](../theories/current/coda-1389.md) found 72.85% date-mean
accuracy for role rank across subsequent codas on 63 matched S01 cases.
Its original ABAB screen made role and onset position predict the same
winner. The later block forecast allowed either order but pooled them.
The May transfer had five matched cases. These results were known.

Use only [S01 dialogues](../SOURCES.md#s01-dominica-dialogues), release
7228c8eed2cc27ddd23b74c51aeccec9d762389e, SHA-256
1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2.
All 13 used day groups (sw061, sw078, sw085, sw090, sw091, sw097,
sw100, sw106, sw114, sw115, sw119, sw133, sw134) are exploratory.
Combine same-day recorders for inference. No new holdout or fitting.
Distribute only summaries and source row locators.

Reconstruct durations from positive ICI gaps, times from TsTo and
sources from Whale within REC. Match #1389's 1 ns arithmetic and split
each recording's series at every disputed cross-tag row: the same day
and count, different recorder, all corresponding gaps within 2 ms.
Order remaining starts within REC. Use disjoint blocks of six rows.
The opening A and B must have valid different roles, the same count,
a duration difference over 2 ms and both end before the third start.
Require strictly ordered starts within the block.

At the later opening end, store both predictors: the role of the longer
coda and whether the earlier or later onset was longer. The horizon is
the next four annotated starts. Use the first marked return of each
role in these four, regardless of intervening marks. Abstain on missing
or invalid returns. For this diagnostic keep only four calls of the
same count. In the primary analysis require strictly separated codas
within each pair. Repeat with that within-pair condition relaxed.
The next starts' roles, order, count and boundaries are retrospective
eligibility and scoring information. No real-time forecast is claimed.

On AB→BA the two stored rules predict opposite winners. A stable role
repertoire or label-specific measurement predicts role persistence.
A stable earlier/later duration effect predicts position persistence.
On AB→AB the rules coincide and give a shared comparison. Score each
rule 1 for a hit, 0 for a miss, and 0.5 for an outcome tie within 2 ms.
Report each stratum separately, counts and misses by date, equal-date
score differences, and leave-one-date-out ranges including the largest
date. Report a date sign test on nonzero date advantages as descriptive
uncertainty. Support requires at least ten windows on at least three
dates per primary stratum. Below support, or if the leave-one-date-out
range contains zero, call the directional contrast inconclusive.

The marked two roles have no independently verified source assignment
or recipient. Coverage, direct arrivals and travel time are unresolved.
The contrast can distinguish rank conventions in these data. Shared
context, source bias and own-call history remain possible.

Replay from the repository root: python3 -I experiments/role_position_rank.py INPUT.
Independently reconstruct selections and scores with role_position_rank_check.py.
