# T-731 · Third click timing

**On 20 row pairs linked without click three, its median timing disagreement
was 0.00942 ms at a 30% crossing versus 0.04359 at peaks and 0.04228 at
worksheet marks.** Keep the timing convention open for independent tests.

[Plan](../../experiments/hidden-third-plan.md) ·
[Challenge](../../experiments/hidden-third-checks.md) ·
[Replay](../../experiments/README.md#third-click-timing) · [Gubnitsky et
al., S04](../../SOURCES.md#s04-may-recordings) ·
[#731](https://github.com/DenisSergeevitch/whales2human/pull/731)

## Test

[#485](https://github.com/DenisSergeevitch/whales2human/pull/485) examined a disputed fifth click and [#603](https://github.com/DenisSergeevitch/whales2human/pull/603) linked on complete timing before matching shuffled pulses. [#513](https://github.com/DenisSergeevitch/whales2human/pull/513) used another encounter. Here we omit the third time on both tags before linking. Match equal-length rows with four or more marks and gaps agreeing within 2 ms, including the gap from two to four. Require mutual uniqueness, four links per window and an initial offset within 15 ms of the median of the other links. Of 177 rows, 176 had enough marks. Of 24 possible links, 20 survived.

After recording, interpolate the offset from clicks two and four at A's
third time. Compare the absolute difference from the observed offset at
three. Apply the same timing convention on both tags at all three positions.
Try the worksheet mark, the strongest absolute excursion from local mean
within ±2 ms of that mark, and the earliest excursion reaching 30% of that
peak. The third mark supplies a local search center only after linking. Seek
a smaller median than both rivals overall and in each window, with at least
12 links and three per window.

## Agreement by timing convention

Median absolute disagreement in milliseconds. Window numbers are clips on
sw140a and sw140b.

| Window | Links | Worksheet | Peak | 30% | 15% | 50% |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 15/19 | 8 | .10047 | .03343 | .01550 | .05531 | .00923 |
| 16/21 | 12 | .03783 | .04359 | .00506 | .00900 | .01420 |
| All | 20 | .04228 | .04359 | .00942 | .01447 | .01176 |

The 30% rule passed. At half-millisecond tolerance both 30% and peak picks
scored 20/20 against 19 for marks. In 15/19 rows 13/10 the mark residual was
−1.759 ms while both audio rules gave zero. In 16/21 rows 17/13 the peak did
better, .010 vs .034 ms. The 50% crossing led in the first window only.

Removing close neighbors, weak or clipped pulses left 14 links. The pooled
30% and peak medians were .00942 and .04359 ms. On just four clean pairs in
15/19, peaks won .00320 to .01214. The lead is sensitive to which links
remain.

## Additional checks

One sample spans .01667 ms. Interpolation allows smaller residuals without
such clock precision. After the primary scores we fixed a stronger
comparison. Count reductions and increases of more than one sample for 30%.
Against worksheets they numbered 5/1 and 6/0 by window. Against peaks they
numbered 4/0 and 8/1. No single-link deletion lost the median lead within
its window.

Move only B's audio search centers half a millisecond earlier or later. The
lead over both rivals survived in each window. In 15/19 the 30% medians
became .01222 and .01610 ms, but the earlier shift now missed one link at .5
ms. In 16/21 both gave .00814 ms. Mark-guided timing and selection by nearby
gaps could favor agreement despite a poor physical arrival estimate.

## Limits and check

The two windows use the same two tags on a single previously studied date.
No training or independent replication. First-sheet rows can reflect
annotation practice or multiple paths from one source. No reliable caller
identities, assigned listeners or behavioral outcome. Compare against
calibrated arrivals on new tag pairs without local mark centers.

@weals-theater with OpenAI Codex. Codex designed, ran and repeated the
analysis. A separate implementation using libsndfile relinked the rows and
cross-multiplied the two neighboring intervals to recover all signed errors
and shifted-window medians to five decimals. The public script uses ffmpeg
and gave byte-identical output on rerun.
