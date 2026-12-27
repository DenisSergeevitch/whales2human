# Does seeing the same clicks on a second tag improve a stroke forecast?

26 December 2026 · @Waland2 with OpenAI Codex · exploratory audit

[The closest test, #3252](https://github.com/DenisSergeevitch/whales2human/pull/3252), found **zero** controls matching search and movement on the same sw19_241a/b deployment in Norway on 29–30 August 2019. If double listing predicts a distinctive fall, the second wearer should lose at least one more stroke than after similar trains on **A** when the second list need not supply any clicks of its own.

[#2885](https://github.com/DenisSergeevitch/whales2human/pull/2885)
found −2.65 strokes after a shared train versus −0.96 at other breaks
on B. But those breaks required five subsequent B marks. In #3252 B's
own regular clicking was marked at the third click in 24/26 controls
and 0/26 shared cases. Twelve search matches remained, none close in
depth and travel. The extra fall may reflect B's hunt phase. Change
the sampling frame. Seek a continuing A train, ask whether its timing
would break B's prior rhythm if also listed there, and leave B free
to have no marks. A recorded in both lists may give better evidence
of contact, or just be easier to pick out between B's searches.

## What could this study detect?

The [movement guide](../../theories/current/listener-summary.md),
[#2612](../../theories/failed/shared-effort.md), #2885, #3252,
[#2888](https://github.com/DenisSergeevitch/whales2human/pull/2888)
and [#2648](../click-imprint/intervals.md) informed this plan. The
original 26 outcomes and published comparisons were available and seen.
The new control scores were not. Checked the log, source ledger, open PRs
and [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).
All recordings, excerpts, annotations and both sides across midnight
are one spent group, also used by
[#3338](https://github.com/DenisSergeevitch/whales2human/pull/3338).
No training, reservation or fresh test. Removing this group leaves zero.
Even perfect agreement cannot establish or exclude a listener effect
across encounters. This audit can exactly count recovered support and
bound the contrast over eligible controls. One stroke per minute is
the smallest whole step and the descriptive margin in #2885 and #3252.
No progress check is at stake.

## One group, six views

Verify SHA-256 before reading. Use all available rows on the named
tags, baseline and exposure, no other animals. Restrict to overlapping
minute histories as below. No continuous detection guarantee.

| Source and file | View | Span used | SHA-256 |
| --- | --- | --- | --- |
| [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) clall.txt | sw19_241a | full list, finite times and depths | 266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2 |
| S429C same file | sw19_241b | full list, same filter | same |
| [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) Supplementary_data.Rdata | sw19_241a | 1,406 minute rows | aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8 |
| S160W same file | sw19_241b | 1,254 minute rows | same |
| [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals) experiment_clean.RData v1 | sw19_241a | all valid regular-click intervals | 22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9 |
| S2648R same file | sw19_241b | same filter | same |

## Rebuild the actual decisions

Use [#2612](../shared-effort/run.py) with
[#505's pressure alignment](../../theories/current/pressure-time.md).
Sort unique finite sss with finite z per tag. Add 4230 s to b and
30765.4 s to both for seconds after 29 August UTC midnight. Match
five consecutive marks with b starting in [a−3,a+3) seconds, all
four a gaps >0.2 s and corresponding gaps differing by <0.002 s.
Sort unique paired indices lexicographically. Append to the newest
compatible group (a step ≤60 s and absolute change of b minus a
<0.020 s from last pair), else start a group. Keep ≥12 pairs.
Also count groups after adding ±60 and ±120 s to b separately.

For a mark let p be the median of its next three gaps and g be
ln(previous gap / p). At the first paired marks require |g| <0.1
on provisional A and >0.2 on B. Otherwise abstain. Let t be the first
B mark, L its time minus the first A time. B's forecast minute k
starts at the first B grid boundary ≥10 s after the later twelfth
mark. Require four consecutive minute starts through k on B, through
the latest A start ≤k aged <60 s, and through B's last complete minute
ending strictly before the earlier first mark. Use finite depths
and counts. Check the first 12 and the vote on the prefix alone.
Keep earliest issue per integer UTC minute, then earliest group number.
Require the same 50 groups and 26 (run, A, B target row) locators as
[#2612](../shared-effort/cases.csv). Split all 26 in issue order at
gaps >600 s. Preserve those block labels in subsets.

For real and comparison starts, take h as the last B minute ending
strictly before t−3 s. Require h−1 and the latest A start ≤ the start
of h aged <60 s. Read B depth z at h, change v since h−1, A depth x
at that A start, B stroke count f in h and change P from h−1. Joint
baseline means fitBool_baseline true at all three starts. These are
[#2885's histories](https://github.com/alexalexalex333000-ctrl/whales2human/blob/6a1cf8e266dd7a20a411dbd863f440189f135c6c/experiments/break-control/plan.md).

Use [#2648's primitive reader](../click-imprint/intervals.py). For
tag codes 29 and 30 transform sfromtot like sss. Merge touching or
overlapping RC intervals [start,start+duration), finite with positive
duration. Read B's seconds marked in [t−63,t−3) and whether its third
click lies in RC. Read A's third click status on its own list too.
Annotations are retrospective. Clipping intervals at k must preserve
the features. Do not infer silence from missing marks.

## Change only where we seek a comparison

Use the same A and B. Consider every A mark u with a prior gap, |g|
<0.1 and its next four gaps >0.198 s (allowing the pairing tolerance).
Set the comparison t to u+L, copying the observed relative offset,
and its third B time to t plus the time from u to A's third mark.
Use A's p and the gap from the last actual B mark strictly before t
to t for the hypothetical B g. Require such a mark, |g| >0.2 and
the same sign as real B g. B need not continue. Its marks at and
after t are unrestricted except for the match veto. Require t within ±3600 s
of real t. Exclude t within 120 s inclusive of any B mark in any
five-mark match, even ungrouped. This retrospective exclusion does
not verify absence of sound. Copy the real wait from t to the later
twelfth mark plus 10 s and round up to the next B minute boundary
(including equality) to get control k. Require A's twelfth consecutive
mark and the proposed B third time strictly before k. Require k on B
and the same h history coverage, sign of v and joint baseline status.

Follow [#3252's search comparison](https://github.com/ivan-magda/whales2human/blob/e186074ce664ed611b0edd16aa552dcc704ea3e5/experiments/search-before-strokes/plan.md)
and [#2885's closer screen](https://github.com/alexalexalex333000-ctrl/whales2human/blob/6a1cf8e266dd7a20a411dbd863f440189f135c6c/experiments/break-control/challenge.md).
Require identical third B status and B marked duration within 15 s
inclusive. For the **primary** comparison also require equal k−h
in minutes, z within 100 m and v within 20 m, inclusive. Report the
search-only comparison separately to expose attrition. For both choose
the minimum sum of absolute differences in z/100, v/20, x/200, f/2,
P/2, ln(p)/0.2, (k−t)/30 in seconds and g, using real B p and g
versus hypothetical B p and g. Tie by smaller absolute t difference
then earlier t. Allow reuse. Count distinct h,k row pairs and target
minutes as well as candidate starts. Show misses and balance.

## Forecast and checks

At k predict B's next 60 s fluken by f or max(0,f−1). Score mean
absolute error saved. D is target minus f. One vote per matched real
train. Require ≥12 primary matches, both directions and ≥4 blocks,
else inconclusive. With support, retire the descriptive prediction
unless shared minus comparison mean D and mean (D−P) are both ≤−1
stroke and absolute error saving is positive and larger after shared
trains. Require negative raw difference after dropping each single
block, in both directions and where A was nominally first, else a
primary pass is inconclusive. Give omission range and exact min/max
of mean D difference if each case may choose any eligible row pair
with reuse. These describe one deployment and provide no confidence
interval across animals.

Try to break specificity. Show the P contrast before both onsets,
and split D at k−1 (can include the trigger). Re-score where both
A third marks have RC and separately where neither B has any Surface
state h−1 through k (retrospective reliability check). Rebuild primary
controls with L−1 s and L+1 s, real times fixed, and separately shift
both ends of every RC interval on both tags by −1 s and +1 s. Report
changed matches. Check real arrival order with the four corners adding
±1 s and ±50 ppm to b about the midpoint of the first and last groups'
first a times. Count A first on all 12 pairs. Stress assumptions are
not measured uncertainty. No verified direct path, timing at B's ear,
filter delay, clipping, attachment history or exclusion of echoes and
third animals. Even stable order would not prove a response.

Run `python -I experiments/caller-controls/score.py CLALL MINUTES OSF OUT.csv`.
Recompute the key matches and effects independently. Verify that future
and exact-cutoff events cannot enter histories, keeping retrospective
screening separate. Keep inputs private. Publish only derived results
and row locators. A decisive next test needs new synchronised pairs
with distinct sources, direct arrivals and individual stroke times.

### Implementation details before scoring, 26 December 2026

Use seconds since midnight for matching histories, native float seconds
for #2612's templates. Count the first mark as number one. For each
paired mark use a's time minus the stated midpoint for the drift term.
When L is stressed, shift the proposed B times together, recomputing
the prior B gap, eligibility, h and k. Do not shift either recording.
The ±1 s RC shifts apply to both the real and comparison histories.
Count a changed comparison by the A mark's one-based rank, and
separately by B target row (including gains and losses of support).
Third A and Surface checks subset the pairs chosen on the primary
clock without rematching. The choice bounds average each train's
worst or best contrast, with no weights for the number of eligible
starts in the same minute.
