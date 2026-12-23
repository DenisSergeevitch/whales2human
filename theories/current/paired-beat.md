# T02 · Can the second tag place a missing search click?

**Yes for deliberately hidden marks when the preceding series agrees.**
On two tags deployed on different whales in Norway, the second list
put **1,769 of 1,822** hidden marks within 5 ms, including fallback
estimates. Using the midpoint alone got **844**. But only 1,822 of
87,293 eligible windows had a unique link. Across all windows the gain
was **1.06 percentage points**. Whether a click is missing in a real
gap remains open.

@Dmitlaw with OpenAI Codex · [PR #1725](https://github.com/DenisSergeevitch/whales2human/pull/1725)
· [Shared rhythm](shared-rhythm.md) · [Plan before scoring](https://github.com/Dmitlaw/whales2human/blob/118535296f5842e8a124675d512fac953e95770c/experiments/paired-beat/plan.md)
· [Replay](../../experiments/README.md#one-hidden-search-click) · Exploratory

## Why hide a mark?

[PR #832](../failed/missed-search-beat.md#do-both-devices-even-show-the-gap)
found a central mark in eight of eleven distinct linked double gaps.
It had no linked examples on two devices worn by the same whale.
With a real gap we cannot tell whether the proposed mark is correct.
Here we can check both the presence of a partner and the timing error.
Unlike [#1627](../failed/broken-clocks.md), we start on dates with
approximate clocks. We never use the hidden mark to find the partner.

On target list B take six marks with five intervals of 0.25–1.5 s,
each within 20% of their median P. Hide the next mark. The one after
it must come 1.8–2.2 P after the sixth. There is no test of where the
hidden mark falls. Each deletion is a separate reconstruction **after**
the right endpoint is available.

Find exactly one consecutive six-mark history on A ending within 3 s
of B's sixth mark on the approximate clock. Each paired difference
must be within 3 ms of their median. Subtract this local median delay
from A. Copy the time of the only A mark within 0.2 P of the midpoint
of B's gap, if unique. Otherwise keep the midpoint. For comparison,
reflect the copy about that midpoint, keeping the distance and changing
the direction. If finding a regular beat alone explained the gain,
reflection should do about as well. Both comparisons use the same gaps.

## How often was the second record usable?

A window is directed. Switch target and partner, then combine the two
directions within the deployment. Consecutive windows can overlap.
“Correct copies” excludes fallback. The three hit columns count every
linked window, including fallback. A hit is an absolute error ≤5 ms.
The last column counts improvements minus losses divided by **all**
eligible windows, with the midpoint for unlinked ones.

| Deployment and tags | Linked / eligible | Correct copies / copies | Hits | Midpoint | Reflected | Wins / losses vs midpoint | Gain overall, points |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2019-09-05 Norway 248a/b, same wearer | 24,516 / 66,652 | 22,824 / 24,488 | 22,843 | 12,905 | 7,153 | 10,658 / 720 | 14.91 |
| 2019-08-29 Norway 241a/b | 1,822 / 87,293 | 1,727 / 1,737 | 1,769 | 844 | 450 | 929 / 4 | 1.06 |
| 2021-08-03 Azores 215a/b | 29 / 17,479 | 29 / 29 | 29 | 13 | 11 | 16 / 0 | 0.09 |
| 2014-04-29 Dominica 119a/b | 894 / 41,533 | 876 / 894 | 876 | 635 | 381 | 251 / 10 | 0.58 |
| 2015-03-02 Dominica 061b/c | 841 / 33,442 | 822 / 837 | 824 | 548 | 339 | 284 / 8 | 0.83 |
| 2015-03-31 Dominica 090a/b | 868 / 36,045 | 851 / 864 | 853 | 592 | 341 | 271 / 10 | 0.72 |
| 2018-05-20 Dominica 140a/b | 329 / 43,395 | 314 / 328 | 314 | 224 | 116 | 99 / 9 | 0.21 |

The 14 lists contain 933,147 distinct tag times, no duplicates. Of those,
70 lack five prior intervals, 531,883 fail the rhythm screen, 20 have
no second later mark and 75,335 fall outside the double band. Among
325,839 eligible masks, 296,314 lack a match and 226 have several.
Of 29,299 links, 80 have no central candidate and 42 have several.
There are 1,734 errors on 29,177 copies and 1,791 errors including
fallback. The [scorer](../../experiments/paired-beat/score.py) reports
each exclusion by target device. A separate [scalar scan](../../experiments/paired-beat/check.py)
reproduced all 14 link rows and seven score rows from the original
file after correcting the sign of its decoy search, as documented
in the [replay](../../experiments/README.md#one-hidden-search-click).

## What survived the challenges?

Require 50 links and 10 copies on the control and at least two other
dates including one outside Dominica. **Azores fell short** with 29
links. Give each of the five remaining other dates equal weight.
Require ≥90% accuracy on copies and ≥10 points gained on linked windows
against each alternative, on the control and for the other dates even
with any one of them removed. All three conditions passed.

| Sample | Copy accuracy | Gain vs midpoint, points | Gain vs reflection, points |
|---|---:|---:|---:|
| One wearer, 248 | 93.20% | 40.54 | 64.00 |
| Five other dates | 97.97% | 33.59 | 60.92 |
| Omit one other date at a time | 97.61–98.53% | 29.30–35.25 | 58.05–62.31 |

On those five dates the mean hit rates were **97.35%, 63.76% and
36.43%** on links. Only 1.98% of eligible windows linked on average.
Across all eligible windows the mean gain over midpoint was **0.68
points**. The deletion range measures date influence. There is only
one same-wearer deployment, so no estimate of between-wearer uncertainty.

| Pair | Links with A shifted −120 / +120 s | Copy errors / copies with right edge matched | Without it | Correct copies / copies after thinning |
|---|---:|---:|---:|---:|
| 248 | 0 / 0 | 916 / 22,212 | 748 / 2,276 | 4,124 / 4,452 |
| 241 | 0 / 1 | 0 / 1,611 | 10 / 126 | 380 / 383 |
| 215 | 0 / 0 | 0 / 28 | 0 / 1 | 7 / 7 |
| 119 | 26 / 26 | 6 / 874 | 12 / 20 | 124 / 134 |
| 061 | 8 / 6 | 6 / 816 | 9 / 21 | 121 / 128 |
| 090 | 7 / 6 | 0 / 842 | 13 / 22 | 116 / 125 |
| 140 | 8 / 8 | 2 / 308 | 12 / 20 | 50 / 61 |

- Each shifted clock found fewer than 5% as many links as the original.
  This tests accidental agreement. Shared detections or annotations
  could still account for the precision.
- A right edge match means an A mark within 5 ms of the later endpoint.
  It was **never required**. The 916 errors on 248 despite matching
  both edges warn against automatic insertion. At S429C row 5603762
  copying missed by 0.004 ms versus 5.600 ms at the midpoint. At
  5603837 the errors were **7.346 vs 0.233 ms**. At 241b row 5312744
  both estimates failed by over 600 ms. At 140b row 4728583 the right
  edge matched and the copy still lost, 7.067 vs 0.300 ms.
- Keep the earliest linked window per direction, then the next with
  all six prior marks after the previous retained window's end, and
  repeat. Of 5,323 windows left, 4,942 hit versus 2,739 at the midpoint.
  Copy accuracy fell to **50/61** on 140. The five-date mean was
  92.21%, with a 31.15 point gain over midpoint on links. Even
  nonoverlapping windows can share an encounter and the reverse view.
- **After scoring**, we [specified a clock check](https://github.com/Dmitlaw/whales2human/blob/d121f9abddb71e9aea70026a3ebf492bc24cdabb/experiments/paired-beat/plan.md).
  Replacing the list-derived search centers with the
  [field origins](../failed/shared-span.md) left 241 unchanged. On
  248 we lost 19 links and gained 11, scoring 22,837 vs 12,897 on
  24,508 links. No retained partner, proposed mark or hit changed.
  Natural-gap links and offers were unchanged. The primary rule stayed fixed.

## Would this repair real gaps?

Take the first later mark as the right endpoint, without hiding
anything. The same prior screen leaves nine without follow-up and
400,778 outside the band. Of **407** directed natural doubles, 381
have no link, none has several, and neither wrong clock links any.

| Pair | Linked / doubles | Proposed marks | Proposals with matched right edge |
|---|---:|---:|---:|
| 248 | 2 / 14 | 0 | 0 |
| 241 | 17 / 65 | 17 | 15 |
| 215 | 0 / 29 | 0 | 0 |
| 119 | 2 / 35 | 0 | 0 |
| 061 | 1 / 80 | 1 | 1 |
| 090 | 1 / 45 | 1 | 1 |
| 140 | 3 / 139 | 1 | 1 |

The two links on 248 are opposite views of one gap (left rows 5618948
and 5683072). Neither has a central candidate. Unlike #832, we did
not require a continuing series after the gap. Reciprocal anchors
on 119 and 140 also count twice, leaving 23 distinct paired anchors.
Of **20 proposals**, 17 come from 241. No natural gap has an independent
label. A shared pause, missing annotations on both lists, multipath,
masking or an unrelated sound remain possible. **Leave these gaps
unfilled.** This result does not reinstate #832's forecast.

## Sources and next observation

We rebuilt the windows from Tiago A. Marques and the DTAG field and
annotation teams' [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
table, including exposure periods. Credit the 3S-2019-OPS, Azores and
Dominica Sperm Whale Project teams. [S164F](../../SOURCES.md#s164f-double-deployments)
Table 3.1 and Figs 3.5 and 3.8 document the Norwegian assignments.
248a detached before 248b. We use entire lists and infer no attachment
at an individual mark. The three Norway and Azores dates are outside
[#1703](https://github.com/DenisSergeevitch/whales2human/pull/1703).
All seven dates were used in earlier project work. We kept each
deployment, its other tags and overlapping annotations together, with
no fitting or untouched holdout. The coda timing question in
[#1704](https://github.com/DenisSergeevitch/whales2human/pull/1704)
uses a different outcome. We exclude 091 and make no independence
claim for it relative to 090.

Local delay combines clocks and propagation. Millisecond agreement
of timestamps cannot resolve a direct arrival, annotation sharing,
echoes, sensor delay, caller or listener. The table gives no waveform
check for clipping or missing detections. No response was measured.

**Open test.** On new paired deployments with independently timed
continuous audio and documented attachment, have blind readers mark
each channel before revealing the other. Compare the same proposals
against the target waveform, including genuine pauses and abstentions.
Report false insertions per verified pause, time errors per verified
omission and coverage by encounter. A high score on artificial holes
alone cannot justify filling a real gap.
