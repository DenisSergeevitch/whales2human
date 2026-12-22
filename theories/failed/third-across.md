# T-803 · Changing receivers can erase the advantage of click two

[@weals-theater · #836](https://github.com/DenisSergeevitch/whales2human/pull/836)
· [frozen plan](https://github.com/weals-theater/whales2human/blob/96711cde5a1dda76384b99b5890c30b00f7e0bbb/experiments/third-across-plan.md)
· [replay](../../experiments/README.md#third-click-across-receivers)

[PR #803](https://github.com/DenisSergeevitch/whales2human/pull/803)
found that small rises and falls in the spectrum of click three resembled
click two more than click one. Its
[review by @siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/803#pullrequestreview-6440921867)
emphasized the single-receiver limit. Here we keep the same three marked
clicks, changing which instrument supplies the third. **The planned
transfer failed in one of two windows.** On that window both individual
tags showed the advantage internally and neither direction showed it
across tags. Sensitivity to timing and source selection prevents us from
isolating the effect of the hardware.

## One date with two tag recordings

Use the 20 May 2018 [S04](../../SOURCES.md#s04-may-recordings) files
of Gubnitsky, Mevorach, Gero, Gruber and Diamant. The seven sheets
contain 177 rows and 987 marked clicks. One row is too short for the
timing search. [T-202](sensor-shape.md) links 22 pairs of rows by
relative times and local clock offsets. All 22 passed the window and
disjointness screens. The other 132 eligible rows lacked a retained
partner. Nine links credit both wearers and two credit neither.
No identity assignment follows from this matching.

At each mark take 4 ms, starting at the mark. In the magnitude spectrum
subtract a moving average and compare the signs of 59 successive steps
from 2 to 16 kHz. For each link average the two directions of predicting
the third sign pattern, once from click one and once from click two.
Within means the target uses the same receiver. Across means the target
uses the other receiver. The matched recordings were identified using
complete timings, including later clicks. This is retrospective.

| May files | Links | Within 1 → 2 | Within gain | Across 1 → 2 | Across gain | Wins / ties / losses |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| a15/b19 | 9 | 64.60% → 68.08% | +3.48 | 54.43% → 56.78% | +2.35 | 6 / 0 / 3 |
| a16/b21 | 13 | 68.51% → 76.01% | +7.50 | 59.39% → 58.54% | −0.85 | 5 / 1 / 7 |

Gains are percentage points. We required at least +1 across receivers in
**each** window, exceeding the pre-mark gain, with click two beating
rotated targets. The latter two conditions held. Before the marks the
gains were +0.38 and −3.00. Rotating targets half a window forward gave
51.88% and 54.76% agreement. Restricting rotations to the same pair of
local roles gave 56.03% and 55.67%. A difference from decoys alone does
not establish the advantage over the first click.

| Ordered comparison or separate guard | a15/b19 | a16/b21 |
| --- | ---: | ---: |
| A → B | −1.13 | −0.39 |
| B → A | +5.84 | −1.30 |
| A → A | +8.29 | +10.56 |
| B → B | −1.32 | +4.43 |
| Across, omit one link | +1.06 to +3.92 | −1.55 to −0.07 |
| Below .999 full scale | +0.71 (6) | −0.68 (10) |
| Exactly one wearer credited | +0.64 (4) | +0.97 (7) |
| Remove third times from matching | +3.92 (8) | −0.56 (12) |
| All cuts 1 ms earlier | +1.22 (9) | +3.98 (13) |
| All cuts 1 ms later | −0.28 (9) | +1.76 (13) |

Omitting either file pair leaves just the other window. The second
window's loss survives deleting any single link but changes sign if
we shift cuts by 1 ms or require just one credit. The timing guard still
uses later marks and scores the original subset. It found 24 possible
matches and 20 unique links with the third times hidden. No alternate
screen replaces the primary result.

Two reversals were equally large. In a15 row 7 with b19 row 7, matched
steps across receivers fell from 66 to 54 of 118. In a16 row 15 with b21
row 12 they fell from 76 to 64. The same rows gained 20.34 and 11.86
points within receivers. The one tie was a16 row 18 with b21 row 14.

## A different instrument check

The two stereo channels of a **single** tag share the same mounting location. We used [S07](../../SOURCES.md#s07-wham-clips) from
Paradise et al. and the Dominica Sperm Whale Project, with
[S19A](../../SOURCES.md#s19a-retagged-deployment) click times from
Assayag et al. The 47 March 2, 2015 clips joined into 32 groups.
All 1,816,443 repeated frames agreed exactly, leaving 7,148,253 frames
counted once. Of 1,270 sw061b rows, 12 missed the interval threshold,
1,211 had no complete placement, 47 were eligible and 41 were disjoint.
None belonged to multiple groups. Six half-frame ties round to even.

Across stereo channels agreement rose from 70.98% to 77.74% (+6.76,
31 wins, one tie, nine losses). Gains were +7.61 and +5.91 by direction,
+8.99 on average within channels and +1.26 across channels before the
marks. The unthinned gain was +7.88. Dropping each PCM group gave
+6.29 to +7.37. Row 204 lost 8.47 points. In the nine groups with two
retained rows the second predicted 75.38% versus 51.08% when swapped.
No such rotation also preserved role.

The [placement search](../../experiments/recipient/README.md) used timing
and [S2B](../../SOURCES.md#s2b-click-spectra) by Beguš, Sprouse, Leban,
Silva and Gero. That spectrum file is also
[S182C](../../SOURCES.md#s182c-click-spectra), the archive used to select
the #803 hypothesis. Omitting group 1259, whose placement depended on
spectra alone, gave +6.91. The remaining placements still share selection
history. Exact overlap verifies relative placement within each group.
Absolute clock accuracy is unknown. March cannot confirm the May result.

## Limits and check

OpenAI Codex implemented this exploratory test. Separate implementations
decoded the recordings and used direct Fourier sums. They agreed on all
22 May links and their eight scores each, all 41 March row selections and
the eight March means. No criteria changed. No frequency bin, direction
or second microphone supplies a new encounter. The two May windows are
the only paired evidence here. Pre-mark cuts can contain other clicks
or echoes. Differences could arise from timing, clipping, orientation,
propagation or a distinctive first click. These data cannot identify a
listener or what it did. Test the frozen signs on new encounters with
calibrated receivers and independent direct-arrival marks.
