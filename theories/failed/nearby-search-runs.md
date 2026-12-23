# No matching stretch in the hour before the disputed dive

[T-577](https://github.com/DenisSergeevitch/whales2human/pull/892) ·
[#899](https://github.com/DenisSergeevitch/whales2human/pull/899) ·
[Plan](../../experiments/nearby-search-runs-plan.md) ·
[Replay](../../experiments/README.md#search-clicks-around-the-april-crossing)

**The 452 matching windows come from three stretches.** One is too early.
Both nearby stretches follow the crossing. Correcting for seconds missing
on 091a favors **B first**, reversing the unadjusted reading below. The
margin is too small for the original timing allowance.

## Correction after the 091a pressure step

[@lazarevtill corrected #429](https://github.com/lazarevtill/whales2human/blob/4bc282693c5733bff0049f198d68748dbe4ec3aa/theories/failed/next-click.md#a-clock-that-is-11-seconds-off)
on 21 December. On 091a, pressure and codas appear to skip the same seconds
near 6432 s. The search-click list counts them. The depths in that list
can agree with pressure simply because they were looked up using the same
nominal times, about 11 s late. **Withdraw the inference from the +9.696 s
margin to pressure order.** It applied a click offset to pressure. The
within-tag calculation below checks the export, not this join.

[Correction plan](https://github.com/weals-theater/whales2human/commit/89d2447c7eb22dbb69d22abf87435d46234d754c)
after the original scores. All 452 windows are after the skip. A literal
6432.4 s cut leaves a gap of .463 s. Checking the rounding after seeing
that result places one additional click before the split and the next gap
is 34.095 s, as in #429. No match changes side. Subtract 11.230 s from A
after the skip, leaving the click matching intact. The local stretches
still come only **after** the crossing. B must be first for a pressure
offset ≤2000.500 s. Positive margins below clear that threshold. The last
two columns also allow 50 ppm drift from the farther start on either tag.

| Local windows | Original lag (s) | Adjusted lag (s) | Worst B margin (s) | With .1 s + drift | With 1 s + drift |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 169 | 2011.428–2011.431 | 2000.198–2000.201 | .299 | .184 | −.716 |
| 15 | 2011.420–2011.428 | 2000.190–2000.198 | .302 | .179 | −.721 |

All 184 go from A first to B first under the correction alone. All are
unresolved at the original 1 s stress. The coda estimate 2000.202 gives a
.298 s margin. Agreement after subtracting the difference between acoustic
offsets cannot independently validate that difference.

### Can depth alone supply such a precise correction?

Give the starting lag 2011.470 s zero error. At least 10.970 s must be
removed to guarantee B first. At or below 10.770 s A wins. The largest
adjacent pressure jump in the specified interval is −4.109 m at index
64324. Extrapolating 3 s lines across the step, with .7 s guards, yields
−6.270 m at −.563 m/s, equivalent to **11.140 s**. An overestimate of
more than **.170 s** could erase the B lead.

Hide 112 samples in each intact 20 s block on that same tag. Of 2,015
blocks, seven were near the real skip. Of 2,008 screened, 108 passed the
predefined depth and ascent gates at the known seam. The final 41 samples
formed no block. The estimator recovers 11.2 s exactly on a straight line.
On real traces compare signed estimation error to the available margin.
An underestimate, however poor, always passes this one-sided check.
The last column instead tests absolute error ≤.26 s.

| Fit | Half hours | Median signed / absolute error (s) | B margin survives | Ambiguous | Error large enough for A | Within .26 s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Known seam | 15 | −.001 / 1.014 | 59/108 | 2 | 47 | 14 |
| Same, −.6 ± .1 m/s | 11 | −.396 / 1.180 | 24/40 | 0 | 16 | 3 |
| Largest fitted jump within .7 s | 17 | +.635 / 1.049 | 51/127 | 5 | 71 | 14 |

**54.6% falls short of 95%.** Omitting each contributing half hour in
turn gives 52.6–56.7%. The local search gives 11.224 s at index 64318
and 38.6–41.6% across omissions. Both beat assigning zero missing time
(11.2 s absolute error) on median error. But block 624 overestimates
by 9.997 s at the fixed seam. Block 1385 returns an impossible −4.039 s
even at −.599 m/s. We kept it as specified.

Two separate implementations independently checked the pressure recovery
and the acoustic windows respectively. These repeated blocks on one
animal cannot give odds for the true order. A real loss may affect sensor
filtering. Speed within the hidden stretch can differ from both endpoints.
The result limits the precision claim from pressure alone. It leaves
#429's evidence for a skip and the original failure to bracket intact.

## Original checks before the correction

### Why a single order matters

On 1 April 2015, after shallow returns 141498 and 124069 on 091a/b, we
rechecked the first samples at 30 m or deeper. The [S06](../../SOURCES.md#s06-depth-and-posture)
indices are 150506 and 130500 at 10 Hz. The two crossing brackets on their
own clocks are (15050.5, 15050.6] and (13049.9, 13050.0] s. Add 2000.202 s
to B using the coda alignment and B crossed first. Add 2011.470 s using the
search-click alignment and A crossed first. In [#892](https://github.com/DenisSergeevitch/whales2human/pull/892)
this difference reversed the apparent benefit of predicting the order from
the previous intervals. Both scores and the whole-day offsets were known.

We asked whether [@lazarevtill's 452 matches in #429](https://github.com/DenisSergeevitch/whales2human/pull/429)
provide a nearby check before and after that event. This differs from the
single-tag comparisons in [#488](https://github.com/DenisSergeevitch/whales2human/pull/488)
and the Norway range test in [#507](https://github.com/DenisSergeevitch/whales2human/pull/507).
This is a retrospective timing audit of previously studied records.

### How many distinct stretches?

Rebuild #429's nine-click matches on [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales).
A verifier noticed that my original prose omitted the input filter in #429's
entry point. I [clarified the plan](https://github.com/weals-theater/whales2human/commit/462c6bc78ea7976d33752a8261dc0df17e496be6)
before the primary run. One verifier had launched the unfiltered calculation.
We kept both. Filter once by removing both endpoints of each gap ≤0.2 s.
Match A's eight successive gaps to the nearest set on B, with maximum absolute
gap discrepancy below 4 ms. Each gap must be between 0.2 and 3 s and their
population standard deviation above 4 ms. No nearest ties occurred.

Find the most populated four-second band of start lags. Merge windows sharing
a click on **either** tag, then link spans up to 60 s apart on either tag,
including chains. Every window in each selected band shares at least one click
with another window. A stretch is a unit of timing support, with no guarantee
of independence.

| Date code | All matches | In band | Median A minus B (s) | Overlap groups | Windows per stretch |
| --- | ---: | ---: | ---: | ---: | --- |
| 091 | 511 | 452 | 2011.471558 | 12 | 268, 169, 15 |
| 090 | 505 | 406 | 1449.798100 | 6 | 224, 114, 68 |
| 119 | 1729 | 402 | 1870.173021 | 7 | 402 |

090 and 119 are comparisons where the two clocks broadly agreed. The 090
empirical median here differs from the 1449.72 s constant in the
[#429 forecast](https://github.com/DenisSergeevitch/whales2human/blob/8e939249123f0511d1205b98a77322cfd96ae367/experiments/next_click.py#L15-L24).
We did not replace a forecast constant or rescore that work.

## The missing side

Count a stretch within ±2 s of the proposed lag if it lies on one side of
the crossing on both tags and has a complete nine-click window within an
hour on both. We required at least two stretches per side to survive losing
one. The smaller count had to beat the coda alignment and all 120 shifts
of ±30 to ±1800 s in 30 s steps.

The search alignment kept all 452 matches in the band. The first 268 are
distant. The nearest earlier complete window needs **6768.139 s** on the
more distant of the two clocks. The nearest later one fits within **181.242 s**.
All 184 local windows came after the crossing. The weaker side scored zero,
tied with the coda alignment and all decoys. Neither alternative produced
any local window. The search alignment alone had support on the later side.

| Test | Before | After |
| --- | ---: | ---: |
| One hour, 60 s links | 0 | 2 |
| 20 s links | 0 | 2 |
| 120 s links | 0 | 1 |
| Half hour | 0 | 2 |
| Two hours | 1 | 2 |

Reversing the nearest-neighbor search yielded 509 matches and the same 452
in the band. Without the initial filter the band grew to 453 with one extra
window in the distant stretch. Neither change altered any count in the table.

The later windows are a strong counterweight to the coverage failure.
For A to be first, A minus B must be at least 2000.700 s. Subtract an assumed
1 s combined error and 50 parts per million times the larger distance from
the start of the matched window to that tag's crossing. Even the smallest
remaining margin is +9.696 s locally. These allowances are stress tests.
Source paths, echoes, duplicated detections or clock changes might violate
them. Later evidence cannot be used to issue a forecast at the earlier return.

### Do the depths belong with the matched times?

[Added after the coverage result](../../experiments/nearby-search-depth.md).
The 452 overlapping windows contain 580 distinct one-to-one pairs of click
positions. For each tag we compared listed depth to the last pressure sample
at or before that click on its own clock. No missing lookups. The score in
metres is the mean of the two medians of absolute errors. Exchange swaps
the depth lists across corresponding clicks.

A competing explanation puts the 11.268 s discrepancy **between** detections
and pressure. Look up A earlier by x and B later by 11.268 − x. Check 115
allocations including both endpoints and the midpoint. Each nearby stretch
had to score ≤2 m without a shift and beat both controls by ≥1 m.

| Stretch | Pairs | A / B | Mean | Exchange | B later only | A earlier only | Best split | Lower bound on all splits |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Earlier, distant | 327 | .038 / .084 | .061 | 7.244 | 5.790 | 5.915 | 5.786 | 2.870 |
| Later, first | 222 | .047 / .028 | .037 | 7.654 | 6.615 | 6.213 | 6.204 | 3.059 |
| Later, second | 31 | .026 / .050 | .038 | 2.716 | 6.273 | 5.177 | 5.176 | 2.543 |

Both local stretches pass. Keeping only first positions gives .038 and .036 m,
against 8.396 and 1.701 exchanged, 6.346 and 5.174 at the best split.

After the grid results, we [bounded intermediate allocations](https://github.com/weals-theater/whales2human/commit/084f367cde197edb556e99f599b5e1acc7af8feb).
One tag must move at least 5.634 s for the entire stretch. On that tag allow
each click its best pressure reading over all possible shifts from 5.634 to
11.268 s in the specified direction. Give the other tag zero error. Half the
smaller median of the two optimistically minimized error series bounds every
fixed split from below. The last column rounds down. Even that bound exceeds
the unshifted loss by over 2.5 m on both nearby stretches.

The reported depths may be products of the same pressure records. A shift of
an entire recorder's times **together** with its pressure would preserve the
within-tag comparison. The bound also excludes neither a varying split nor
a common extra offset. No caller, listener or physical time standard follows.
The next decisive evidence would be a documented synchronization signal on
both devices bracketing the crossing with bounded differential travel time.

OpenAI Codex ran the analysis. Two independent implementations agreed on
the window counts, grouping, crossing indices and pressure scores. A separate
integer-time interval calculation checked the continuous bounds. These are
recounts on one disputed deployment pair, with two other dates for comparison.
