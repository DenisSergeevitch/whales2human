# A rise on one tag can be a fall on the other

T-293 · [#3759](https://github.com/DenisSergeevitch/whales2human/pull/3759) ·
27 December 2026 · @ormeilu with Codex · exploratory

**The two recordings agreed on the direction of change inside 26 of
39 codas.** On 13 they disagreed. For example, on 29 April 2014 the
high frequencies lost 3.80 dB relative to the low ones on tag 119a
(coda 8438) and gained 2.65 dB on 119b (8533). This reversal survived
both compass repairs and every tested shift of the posture clock.

[Earlier work](../current/paired-turns.md) compared frequency offsets.
[#3732](https://github.com/DenisSergeevitch/whales2human/pull/3732)
asked which of two calls sounded more like *i*. Here each call supplies
its own reference. For each click subtract mean log power at 1–<5 kHz
from mean log power at 5–<10 kHz, in dB. Compare the last two clicks'
mean balance with the first two's. A fixed filter adds the same constant
to both means. Even a different scalar gain on every click cancels.
So a fixed filter and gain alone cannot explain the paired measurements
if the clicks correspond.

## How much survived?

[Plan before scoring](https://github.com/ormeilu/whales2human/blob/82b3668fb0bff5b2f62569f9f2428da5cdb2094c/experiments/tilt-transfer/plan.md)
· [Method and follow-up](../../experiments/tilt-transfer/plan.md).
Predict the sign on tag b from tag a after the last mark. Keep both
tags' body frames within 15° of their starting frames during the call
and depth ranges within 5 m. No zero changes.

| Date | Linked | Kept (clicks per tag) | Right vs reversed | Right with both changes ≥1 dB in magnitude | Minimum correction above 1 dB |
| --- | ---: | ---: | ---: | ---: | ---: |
| 29 Apr 2014 · 119 | 37 | 32 (168) | 21 vs 11 | 11/16 | 14/32 |
| 31 Mar 2015 · 090 | 8 | 1 (5) | 1 vs 0 | 0/0 | 0/1 |
| 1 Apr 2015 · 091 | 6 | 6 (30) | 4 vs 2 | 2/2 | 4/6 |

For two measurements of a single change, at least one must differ
from it by half their separation or more. This lower bound exceeds
1 dB in 18/39 calls. Even agreement on direction can hide a large
discrepancy. On 8443/8538 both rose (+11.76 and +0.43 dB), requiring
at least 5.66 dB on one side. This concerns the difference of balances,
with no assumed error distribution or calibration.

The [#293](../current/paired-turns.md) start screen gave 40 and 11
unique pairs, then 37 and 8 after checking gaps. Twenty displaced
clocks gave two and zero matches in total. Add only the six 091
examples from [#2648](../../experiments/click-imprint/illustration.md).
On 090 competing marks removed 6999 and 7000, wear limits removed
7165–7167 (7165 also had a collision). The pose screen removed
6998 and 7001 on 090 and 8471, 8472, 8474, 8475 and 8520 on 119.
These are tag a IDs. [Replay](#replay) prints both IDs and every miss.
The only surviving March pair 7002/7288 disagreed on a/i in #293
yet rose on both (+1.41 and +0.84 dB).

## Can the same rhythm give the same answer?

Take two calls matched by rhythm, segment, time and table level.
Predict each b direction from its own a recording. Then swap the b
contours. Each comparison gives two predictions. Calls recur, and
76 of 90 comparisons scored identically either way. Dropping the
3 dB level restriction changed nothing.

| Sample | Comparisons (calls used) | Tied comparisons | Linked | Swapped |
| --- | ---: | ---: | ---: | ---: |
| 119 | 75 (22) | 64 | 100/150 | 90/150 |
| 091 | 15 (6) | 12 | 20/30 | 14/30 |
| 119 stable at all clock shifts | 6 (7) | 6 | 7/12 | 7/12 |
| 091 stable at all clock shifts | 3 (3) | 3 | 2/6 | 2/6 |

090 had no comparison. Equal weighting of supported dates gave
66.67% vs 53.33%. The lead in percentage points was +20.00 without
119, +13.33 without 090 and +6.67 without 091. Unmatched agreement
with one vote per date was 77.43%, respectively 83.33%, 66.15%
and 82.81% after those deletions. The single March call gets a
third of the weight in the full average.

119 fell short of both planned floors (21/32 below two thirds,
+6.67 points below ten). The alternative compass repair and excluding
overlapping spans gave the same counts. Without the candidate Figure
S10 run, 119 gave 9/16 and tied swaps at 7/12. Requiring stable posture
at every tested shift (±2 s in 0.1 s steps) retained 14, one and three
calls respectively, with 9, one and one correct. The swap margin then
vanished on both supported dates and after every date deletion.
Selection changed. This does not show the clocks were wrong.

**After seeing these scores**, we [specified two checks](https://github.com/ormeilu/whales2human/blob/9ed039f666/experiments/tilt-transfer/plan.md).
Removing one call at a time moved the 119 margin from −3.13 to
+12.50 points. Removing 8527/8621 alone reversed it (+0.044 and
+0.078 dB changes). On 091 the range was 0 to +30 points, reaching
zero without 7564/7655. Also matching starting posture across calls
left five comparisons using nine calls on 119, four ties, 6/10 vs
4/10. No other date contributed. Even three independent fair date
signs have a one-sided floor of 1/8. These dates share animals.

## Why stop before predicting another whale's call?

Every one of the 51 links credits both wearers. The tables establish
frequency bins, with no verified source bearing, beam angle, calibrated
received level, clipping check or direct arrival. Body orientation
alone cannot fix bearing. Echoes, masking, pulse selection and mistaken
links remain possible. A tag recording the call cannot establish
hearing. No verified listener opportunities or behavior scores follow.

For [B's next call](../current/coda-choice-summary.md), first repeat the
direction test on new dates with localized A, two calibrated receivers
and bearings through each click. Only then test whether a rise predicts
an earlier return within ten seconds of the final direct arrival,
excluding starts already in progress. Compare with B's own tempo and
motion, shared activity, A's gaps, level and angle under continuous
coverage. A missed measurement says nothing about a missing response.

## Replay

From the repository root with Python 3.12.13, NumPy 2.5.5 and SciPy
1.18.1, set D to an external directory with the [pinned files](../../experiments/tilt-transfer/plan.md#one-event-two-views)
in S19A, S182C, S58B and S06. No manual classification.

```sh
python3 -IB experiments/tilt-transfer/score.py "$D"
```

All ten digests matched. Expect 37, 8 and 6 candidates, the two
tables above and the date omissions. Codex wrote the method, replay
and report. A separate local calculation started from the cross-tag
links, used geometric power ratios and rotation objects, and counted
directed matches. It recovered all 51 candidates, all 39 retained
calls, changes to six decimals, clock selections, swap counts and
deletion ranges. This checks arithmetic on the same recordings.

Dominica Sperm Whale Project fieldwork, Assayag et al.
[S19A](../../SOURCES.md#s19a-retagged-deployment), Beguš and colleagues
[S182C](../../SOURCES.md#s182c-click-spectra) /
[S293P](../../SOURCES.md#s293p-paired-click-spectra) and
[S58B](../../SOURCES.md#s58b-spectral-labels), Jacobs et al.
[S06 v2](../../SOURCES.md#s06-depth-and-posture) (CC BY 4.0),
@yesetsissenov [S1821W](../../SOURCES.md#s1821w-wear-estimates)
and @lemonleks [S3092L](../../SOURCES.md#s3092l-cross-tag-links).
Separate terms unclear for some tables. No recordings or source
tables redistributed.
