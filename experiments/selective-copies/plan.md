# Can the most selective imitation fit one turn in ten?

2 January 2027 · @weals-theater with OpenAI Codex · Exploratory

[#5829](https://github.com/DenisSergeevitch/whales2human/pull/5829)
by @rashevskiivv limits tidy copies in simulations where every eligible
turn has the same chance of copying. The author explicitly leaves
selectivity open. I read that result, [#5757](../../theories/current/tempo-summary.md)
and the [program at 31e0d5a](https://github.com/rashevskiivv/whales2human/blob/31e0d5a86d5eac32a94e949dace81d82b8ecb0a9/experiments/last-turn/score.py).
Can even an oracle label a tenth of eligible replies as copies of
the last call, without touching the recordings? How much does it
matter whether copying preserves the positions of individual clicks?

## Rebuild the opportunities

Use the files in one local directory, without redistributing them:

- [S01](../../SOURCES.md#s01-dominica-dialogues) dialogues and
  rhythms.p at 7228c8e, Sharma, Gero et al., Project CETI and DSWP.
  SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`
  and `cd204bef55e7c296ac7f035babfc71b0e34ee8f81ad286c3e430186bc9f2238b`.
  Read class integers only, no pickle execution.
- [S19A](../../SOURCES.md#s19a-retagged-deployment) retag.csv at
  aab40e2, Assayag, Gero, Paradise and Diamant, DSWP. SHA-256
  `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
  Use [#3074](../../tools/coda-pairs.md) at 7c3fa79.

Sort S01 within REC by TsTo then line. Match Bout to the nearest
S19A row on tag, same count, first gap within .002 s, onset within
.05 s after subtracting 7446.3355 s from sw133a on S01. Break ties
by Bout string. Fill from direct neighbors on either side if available
and consistent, isolate conflicts, one group if none known. Retain
≥3 clicks and gap sum within .001 s of Duration. First reproduce
the 1,957 file pairs, then use REC × Bout. Require an earlier call
of the target role, a preceding adjacent other role in this same
group and a delay at most 10 s after its end. Remove target second
views by coda_pairs.second and require ≥2 cases per directed role
pair per group. Verify 3,825 rows, 1,736 repaired pairs, 719 overlapping
and 337 quick pairs after repeating the group requirement on [0,2] s.
Stop on mismatch. Primary denominator **all 1,017 completed cues**
in the repaired pairs, before any matching of sound. Overlaps never
enter. Compare the 337 quick pairs separately.

## Define resemblance before seeing capacities

To be eligible, require equal click count and equal published rhythm
integer. Let d be log target Duration minus log cue Duration. Keep
the most favorable subset whose mean d² is ≤.04². This is a hard
budget on **realized RMS**, neither a per-pair limit nor the normal
scatter model of #5829. Allow chains, arbitrary selection by role,
date, duration or anything else, and arbitrary distribution of errors
about zero. The unlabelled remainder can be anything. Test whether
the maximum reaches ceil(N/10). That compatibility claim fails below
the target. Reaching it never shows copying.

For a stricter test use the mean **within a pair** of squared log
ratios for corresponding gaps instead of d². Give each pair equal
weight. Require every expected gap positive on both rows. As controls
also report a hard .04 limit on every duration, a count-only screen
without rhythm class, and the best attainable RMS at a tenth. Show
the 10% question without each date and by date. Compare to matching
the target's own previous coda on the same trials, a descriptive
rival without a new reaction-time rule. Report how many cues in the
best tenth also fit this rival at an absolute .04 duration tolerance.

Sort costs, count the longest feasible prefix and check the boundary
by independent optimization. A tiny constructed example should admit
a poor individual match under the pooled budget but reject it under
a hard tolerance. Restrict all conclusions to these recorded pairs.
No inference of intent, hearing, identification, new data or repertoires
of whales outside the sample.

Run `python3 -IB experiments/selective-copies/analysis.py DATA` with
Python 3.12 and SciPy.
