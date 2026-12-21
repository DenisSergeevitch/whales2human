# T02 · Can relative loudness tell us which tag gained time?

[@khakhulin](https://github.com/khakhulin) with OpenAI Codex · [#389](https://github.com/DenisSergeevitch/whales2human/pull/389)
· [Plan and later diagnostics](../../experiments/level-delay-plan.md)
· [Replay](../../experiments/README.md#level-and-delay-on-two-tags)

**This design cannot test the prediction on these recordings.** Of ten
primary comparisons, five had a clear level change and one had a clear
timing change. They never coincided. Even choosing different pairs with
hindsight leaves **zero of 114** possible comparisons meeting both
primary requirements. Removing clipped positions alone yields a single
qualifying pair in one window, 0.039 ms above the cutoff. The forecast
needed five pairs across two windows. The relation remains unknown.

| Signal screen | Signal-supported pairs | Windows with support | Votes passing both margins | Windows with votes |
| --- | ---: | ---: | ---: | ---: |
| Primary, including clipped positions | 10/10 | 2 | 0 | 0 |
| Remove clipped positions only | 7/10 | 2 | 1 | 1 |
| Also tighten gap and signal checks | 6/10 | 2 | 0 | 0 |

A vote is a pair with enough signal **and** two differences large
enough to score. No screen reaches the floor on this one date.

Why this matters for [shared rhythm](../current/shared-rhythm.md) is
the assignment of a possible reply. A nearby caller might be louder
and reach one tag sooner. If a second caller is nearer the other tag,
we might see both advantages shift. A level change alone could equally
reflect which way a whale was facing. Here a change of more than 21 dB
in the expected direction coexists with a small timing change of the
opposite sign.

## Same sounds, different measurement

[Gubnitsky, Mevorach, Gero, Gruber and Diamant, 2025
(S04)](../../SOURCES.md#s04-may-recordings) supplied the 20 May 2018
recordings and annotated times. [#202](sensor-shape.md) compared
spectra after removing level. We use its unchanged timing matches
and pairings to ask about the level it removed. [#383](https://github.com/DenisSergeevitch/whales2human/pull/383)
checked click order and local signal support in one of these pairs.
These two windows share one date. There is no held-out encounter.

The seven worksheets have 177 series and 987 marked clicks across
views. One series is too short to match. Equal counts of at least four,
all gaps within 2 ms and unique partners give 22 matches across tags.
All pass the 15 ms leave-one-out offset check, versus zero when moving
one tag by a second either way. Nine links are in sw140a clip 15 and
sw140b clip 19, thirteen in a16/b21. No qualifying links in the other
clips. Nine links credit both wearers, two neither, eleven exactly one.

Pair matches within each window by smallest start separation on a,
without reuse or looking at credit, keeping ten comparisons. One
unpaired link per window. Use the first three positions, requiring at
least two with usable signal in **all four** views. All 30 positions
pass. Fourteen have a near-full-scale sample in at least one view.

For each position in a series compute

- L = 20 log₁₀(peak on a / peak on b), in dB
- D = marked time on b minus marked time on a, in ms

Subtract the earlier series X from the later series Y, ordered by
start on a. Take the median difference across positions separately for
each measure. Fixed gain ratios and fixed clock offsets cancel. A
positive ΔL predicts a positive ΔD. This says the **relative**
level and timing move together. Neither tag has to change from first
to second. Matching needs both completed series. It would be too late
to predict the entry of the second caller.

Use the maximum absolute deviation from the mean within ±2 ms, at
least three times the standard deviation 20–5 ms earlier. Exclude
another series' mark within 5 ms. Require an absolute level change
over 3 dB and an absolute timing change over **1 + 0.2 T ms**.
Four marks each get 0.25 ms. Each clock gets 0.1 ms per second
(100 parts per million, ppm). T is the longest elapsed time in
seconds between corresponding positions of X and Y on either tag.
These are sensitivity allowances. The clocks and mark errors have
not been calibrated here.

## All ten decisions

Rows include the sheet header. Each a/b entry identifies two views
of one series. All ten abstain. Bold indicates the measure passing
its own threshold.

| Clips | X rows | Y rows | ΔL (dB) | ΔD (ms) | Required absolute ΔD (ms) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 15/19 | 3/3 | 5/4 | +0.92 | +0.017 | 1.804 |
| 15/19 | 7/7 | 10/8 | **+28.19** | +1.283 | 2.117 |
| 15/19 | 13/10 | 18/14 | **+32.74** | +4.700 | 4.844 |
| 15/19 | 4/5 | 6/6 | **−11.05** | −4.450 | 9.173 |
| 16/21 | 22/18 | 21/17 | **+21.12** | +0.650 | 1.169 |
| 16/21 | 19/15 | 20/16 | **−21.34** | +0.233 | 1.674 |
| 16/21 | 16/11 | 17/13 | −1.97 | −0.833 | 1.881 |
| 16/21 | 13/10 | 14/9 | −0.81 | **+2.833** | 2.053 |
| 16/21 | 15/12 | 18/14 | +0.10 | −2.000 | 4.157 |
| 16/21 | 11/7 | 12/8 | +1.46 | +1.750 | 4.784 |

Signs alone agree 7/10 versus 3/10 for the opposite prediction.
Leaving one window out gives 4/4 or 3/6. The [original
plan](https://github.com/khakhulin/whales2human/blob/b0cd34a7d9a4a48e1a7e097cc6761bbd8cf673d1/experiments/level-delay-plan.md)
required five usable comparisons across both windows before assessing
accuracy. That floor failed. No species-level success rate follows
from ten comparisons or 30 correlated clicks.

- **Local timing control.** Rotate the measured levels and quality
  flags among the ordered links in each window, keeping marked times
  fixed. Across all 8 × 12 nonzero shift combinations, correct minus
  incorrect was −1 in 16, zero in 40 and +1 in 40. The observed zero
  tied the median and 80/96 rotations did at least as well. In 56
  rotations nine cases abstained and in 40 all ten did. This control
  has little sensitivity.
- **Signal checks.** Exclude clipping, require a fivefold peak and
  matched gaps within 1 ms. This leaves six comparisons, three sign
  agreements and zero eligible votes. Using 1 ms per mark, repicking
  peak times or using centered RMS separately gives 7/10 sign
  agreements and zero votes each time. Moving the signal windows
  30 ms later leaves no supported comparisons. This uses the #202
  background standard deviation. The different background and filter
  in #383 let many late windows through.
- **Opposite credits.** Four disjoint pairs from the eleven singly
  credited calls switch from credit on b to credit on a when oriented
  that way. Three leftover calls. These are the same four comparisons
  as rows 2, 3, 5 and 6 above, with row 6 reversed. All four rise
  21.12–32.74 dB in relative level. Three have the predicted delay
  sign. In a16/b21, going from 20/16 to 19/15 gives +21.34 dB but
  −0.233 ms. The sign persists at −0.300 ms with repicked peaks.
  The stricter screen leaves two pairs, one of them this disagreement.
  None clears the timing margin. Credits might themselves use level.
  These checks cannot establish who called.

## What changes when clipping alone is removed?

[Review 6432872552](https://github.com/DenisSergeevitch/whales2human/pull/389#pullrequestreview-6432872552)
prompted this check. Drop each position where any of four views
has an absolute sample at least 0.999 of full scale in the 3.5 ms
window around the peak. Keep the original thresholds and pairs.
Two pairs retain support in a15/b19, five in a16/b21. Four of the
seven agree in sign. Only one qualifies. It also occurs in the
opposite-credit analysis, which retains three pairs in two windows
and the same single vote.

In a15/b19, rows 13/10 versus 18/14, positions **one and three**
remain. Taking their midpoint instead of the median of three moves
ΔD from +4.7000 to +4.8833 ms and ΔL from +32.74 to +29.70 dB.
The allowance is 4.8443 ms. This is a correct sign by only 0.0390 ms,
about 2.3 samples at 60 kHz. The maximum gap mismatch of 1.7667 ms
also explains why this pair fails the stricter 1 ms gap check. The
result depends on which positions enter the median.

## Could different pairings solve the problem?

After observing zero eligible comparisons, we [specified an exhaustive
check](https://github.com/khakhulin/whales2human/blob/0e0c94e740ce9f019494ebfb9b6f67aaf5cb5a80/experiments/level-delay-plan.md).
Allow every unordered choice within each window. These combinations
reuse series and give a bound on coverage only.

| Choices | Signal supported | Level passes | Delay passes | Both |
| --- | ---: | ---: | ---: | ---: |
| a15/b19 | 36/36 | 34 | 0 | 0 |
| a16/b21 | 78/78 | 64 | 1 | 0 |
| Both, remove clipped positions only | 82/114 | 67 | 2 | 1 |
| Both, stricter signal screen | 72/114 | 58 | 1 | 0 |
| Opposite credits only | 14/14 | 14 | 0 | 0 |
| Opposite credits, remove clipped positions only | 7/14 | 7 | 1 | 1 |
| Opposite credits, stricter | 5/14 | 5 | 0 | 0 |

Even the maximum disjoint set is empty with the primary or strict
screen. The clipping-only check adds just the same one agreement,
even with every alternative pairing. Greedy pairing alone cannot
explain the missed support floor.

**What precision would a new assessment need?** We then [fixed a
calculation](https://github.com/khakhulin/whales2human/blob/7937a71c852927956bf99979a382cf4cd735fbdc/experiments/level-delay-plan.md)
for the primary screen using only absolute margins. With the 3 dB and 0.25 ms requirements
unchanged, a pair with a large enough level difference needs a
per-clock rate allowance below `500 × (abs(ΔD) − 1) / T` ppm. For
each number of disjoint pairs, maximize the smallest such upper limit.
This allows choosing cases after seeing their delays.

| Window | One pair | Two pairs | Three pairs | Four pairs |
| --- | ---: | ---: | ---: | ---: |
| a15/b19 | 96.25 | 70.71 | 42.21 | 25.37 |
| a16/b21 | 76.43 | 58.92 | 54.00 | 37.54 |

The best split for five is two plus three, with a limiting allowance
of **about 54 ppm per clock** (the exact inequality is strict). This
optimistic requirement says nothing about actual clock accuracy.
It cannot restore the ten fixed comparisons.
No agreement was rescored at relaxed settings.

A [second program](../../experiments/level_delay_audit.py) reconstructed
links from the worksheets, decoded PCM with FFmpeg, recomputed the
level and time contrasts, and enumerated disjoint subsets directly.
It reproduced the empty primary intersection, the single clipping-only
vote and the calibration limit. The check uses the same date.
Directional sound, changing gain,
clipping, echoes or movement of one animal could change both measures.

Retire this assignment test **at the stated precision on these files**.
The next useful evidence is independent clock calibration, unsaturated
signals and localized first arrivals. Only then compare an identified
recipient's next action with its own prior behavior on different dates.
