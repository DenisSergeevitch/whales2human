# Plan: inside one whale unit, do bigger whales click more slowly?

Owner @yesetsissenov. Claude Code (Opus 5.6) wrote the plan, the scorer and the power runs. Track `[NEW]`.
**Not scored. Exploratory:** the recordings are widely read, and no unread ones remain.
Pace and pulse interval have not been set side by side by us, apart from the first three rows of each sheet, seen while checking the columns. We did look at each alone before fixing the rule: typical trains have pulse intervals of 2.3 to 3.4 ms and gaps of 0.41 to 0.64 s (5th to 95th percentile), and the scatter of log pace within a date is 0.137.

## Why
Long-term listening uses click pace as a stand-in for body size. The support comes from mixed populations: in 176 trains from the Gulf of Mexico, pulse interval in ms = 0.004 × click gap in ms + 0.9, R² = 0.5 ([Solsona-Berga et al. 2022](https://doi.org/10.1002/rse2.278)). Those trains run from about 7 to 15 m, so grown males may carry the link. We found no paper that asks it inside a female unit. The search was mostly over abstracts, so one may exist.

## What the data hold
[S120](../../SOURCES.md#s120-dominica-pulse-intervals), Mevorach et al. 2025: arrival time and three pulse-interval estimates per click, seven units, 2015 to 2023. No licence for the workbook is stated: link only, no rows published.
- **Size** = pulse interval, the spacing of pulses inside one click. It grows with body length. It is in the table. There are no measured lengths, names, ages or sexes.
- **Pace** = gap between ordinary clicks. The table marks no codas, so coda tempo and gaps between codas cannot be asked here.

## Who has read these recordings
- **Click times and pulse intervals:** T-120 (does another click's pulse interval shift the next return; it used a train's own pace), T-632, T-812, T-821, T-822, T-839, T-957 (estimators against each other), T-772 (copies between the two samples), T-773 (sampling), T-924 (does the gap flag disagreement of estimators: no).
- **Times, names or dates only, to place other recordings:** T-126 (also its #598), T-579, T-582, T-983, T-986, T-991, T-1022, T-1033, T-1056, T-1168; open #220, #301, #1561, #1563, #1592.
- **Another file of the same release (unit presence):** T-1093, T-1115.

By their pages and log rows, none compares pace between large and small whales. T-403 did ask about size, on other data: whether a bigger caller gets a faster reply. T-773 and T-924 come nearest here: they set gaps against *disagreement* of the estimates, not against size.

## Rule
Limits are compared in whole numbers, never as decimals in floating point: times in µs, estimates in 0.01 ms. **"Within", "at most" and "at least" include the limit.** The workbook has two samples, `systematic recordings` and `1st clicks`. Each goes through all steps by itself. The systematic one decides.
1. **Read** every row with a time. A time typed as text is a number like any other (four first-click rows). An estimate that is empty, `NA`, not a number or infinite is missing. Round times to 1 µs and estimates to 0.01 ms, a half up (only the first-click sample has finer values).
2. **Recording** = one name under one unit and date. Drop a name that stands under two units or dates of the same sample. Order clicks by time, equal times as in the sheet. Drop each click 20 ms or less after the click just before it, whether or not that one was dropped too.
3. **Size of a click:** take the two estimates closest to each other. If they are at most 0.10 ms apart, their mean is the size; otherwise there is none. If two pairs are equally close, use the middle estimate, which both share. A size must lie in 1.8 to 5 ms.
4. **Train:** a longest run of gaps of 0.3 to 2 s in which, of every two neighbouring gaps, the longer is at most 1.25 times the shorter. It needs at least 10 clicks. A gap outside 0.3 to 2 s belongs to no train. A gap in range that breaks a run starts the next one. So every gap is used once, and the click between two trains counts in both.
5. **Size of a train:** the median size of its clicks (mean of the middle two if even), from at least 8 clicks with a size. Keep the train if at least 70% of these lie within 0.15 ms of the median, so that trains mixed from two whales mostly fall out.
6. **Pace of a train:** natural log of its median gap in seconds (mean of the middle two if even).
7. **Cell:** trains of one unit and date in the same 0.1 ms size bin. Bins are centred on whole tenths (3.0 holds 2.95 up to, not including, 3.05). A cell's size *x* is the bin centre, its pace *y* the mean of its trains. So a whale with many trains does not count many times.
8. **Slope** = Σ (1/n) Σ (x − x̄)(y − ȳ) ÷ Σ (1/n) Σ (x − x̄)². The inner sums run over the n cells of a unit-date, the means are those of that unit-date, the outer sums run over all unit-dates with n ≥ 2. For "2.7 ms and up", trains with a size below 2.7 leave before step 7. For "within recording", read "unit, date and recording" for "unit-date", also in step 7. The published line gives about +0.25 at a gap of 0.51 s.
9. **Chance:** the upper sum splits into one part per unit. Flip the signs of whole parts in all ways, 2⁷ for seven units, 2⁵ for the five of the first-click sample. p is the share of ways that reach at least the real total ("slower"; ties within 10⁻¹² count), or at most it ("faster"). For "below +0.10", first take 0.10 × the unit's part of the lower sum from each upper part, then ask for "at most". Units are the independent cases, not dates: the same whales return.

Swapping sizes between bins looked natural as a chance level and was dropped before scoring: with the first version of the trains it raised false alarms in 10 to 34% of made-up runs with no link, wherever whales have a pace of their own.

**Main test:** "slower", all sizes, p ≤ .05.

## Reading, fixed now
The first row that applies counts.

| | Result, systematic sample | We say |
| --- | --- | --- |
| 1 | "Slower" p ≤ .05 for all sizes, and from 2.7 ms up the unrounded slope is +0.10 or more (the number itself, no test against 0.10) and its own "slower" p ≤ .05 | In these units bigger whales clicked more slowly, also among the larger animals. A lead for new recordings. |
| 2 | "Slower" p ≤ .05, all sizes | Slower with size, but young animals may carry it. Age and size are not told apart. |
| 3 | "Faster" p ≤ .05, all sizes | Opposite sign. Unexpected, not a finding. |
| 4 | "Below +0.10" p ≤ .05, all sizes | No link of a useful size in these trains as measured. Size read with error flattens a slope, so a true one of 0.10 can also end here. |
| 5 | Anything else | **Not shown.** Not "no link": see power. |

Reported beside it, without a verdict: the slope without each unit in turn, the first-click sample (partly the same dates and whales) and pairs within one recording, which share place and hour. If either of the last two has the opposite sign, that goes in the first paragraph.

"Positive without each unit" is no longer a condition, because it can never fail: if the other six units together sum to zero or less, p is at least .25.

## Can it be seen?
439 trains, 38 unit-dates with two or more sizes, seven units; 344 trains and 34 unit-dates from 2.7 ms up. [Output](power.txt), 10,000 made-up runs a line. Share found at the published slope of 0.25:

| | size read exactly | size blurred by 0.12 ms, whales placed at random |
| --- | ---: | ---: |
| All sizes | 97 to 100% | 63 to 89% |
| 2.7 ms and up | 79 to 96% | 30 to 50% |

False alarms: 4.4 to 4.9%. With a true slope of 0.25, row 4 is reached in at most 1.2% of runs; with a true 0.10, in 4% if size is read exactly and in 14 to 21% if it is blurred. The truth lies between the columns, because one whale's pulse interval varies by about 0.2 ms ([Bøttcher et al. 2018](https://doi.org/10.1121/1.5047657), abstract read). So a positive result can be read, a miss often cannot, and the test among larger animals is weak.

## What it cannot rule out
- **Age and sex** ride with size. The 2.7 ms line is ours and rough, not a measure of maturity.
- **Dive phase and depth** change pace, and the table has neither. Whales diving at different times blur the slope. If big and small whales are recorded at different phases, they bend it.
- **Loudness:** a detector that misses every second click makes a whale look slow. Faint small whales would push against our direction, faint big ones for it. The table has no level.
- **Angle** to the whale changes the pulse estimate. Agreement of two estimators does not prove it right.
- About seven groups of animals. Nothing here speaks for other clans, for adult males or for meaning.

## Changes before scoring
**22 December 2026, 19:00 UTC.** Cause: a second scorer, written from this page alone, did not agree with ours (384 trains against 387; at a slope of 0.10 the verdict differed in 27.5% of made-up runs). The page left steps open, and our code compared decimals: of 2,461 clicks whose closest estimates are exactly 0.10 ms apart it kept 81 and lost 2,370 to rounding. Nobody had scored real pace against real size, and none of the choices below looked at it. The [first version](https://github.com/yesetsissenov/whales2human/blob/c28b3fb8dd7966630dc9fe2920e65386bca347c5/experiments/size-pace/plan.md) stays readable.

| Step | Now | Reason |
| --- | --- | --- |
| Limits 0.10 and 0.15 ms | whole hundredths, limit included | the plain meaning of "within" |
| Two pairs equally close | the middle estimate | the only choice that favours neither pair |
| "Most common value" of a train | median | needs no smoothing width or grid, and can be recounted by hand. Odd and even clicks of a train agree at r = .98 |
| Edge between trains | the breaking gap starts the next train | pace is made of gaps, and each is used once |
| "Within 25%" | longer ≤ 1.25 × shorter | speeding up and slowing down are treated alike |
| Bins | centres on whole tenths, a half goes up; the centre is the size | a stated edge |
| Slope | formula written out | was only described |
| Row "negative without some unit" | removed | cannot occur |
| Rows for a miss | first matching row counts; an exact flip test replaces "slope + 2 jackknife errors" | the rows overlapped, and seven units are few for a standard error |
| Rehearsal | says what is shuffled | was not said |
| Row 1, "at least +0.10" | the slope itself, not a test against 0.10 | the second recount read it as a test |
| Four times typed as text | read | they had been lost by type alone |

After the change a new recount, written from this page without our code, gave the same digits in all six rehearsal lines. Set beside our code it still differed by 1 µs in some times, because ours rounded halves to even; we fixed ours. Now all 439 and 277 trains, their sizes and paces are identical, and so are 2,400 made-up scores and the row reached in 2,000 made-up runs. The recount's reading of row 1 was corrected after we made that line clearer.

Counts moved from 387 trains and 40 unit-dates to 439 and 38. Median and included limits keep more trains; some dates now hold only one size.

## Replay
`python size_pace.py IPI_dataset.xlsx` prints counts and power. `--rehearse` runs the scoring path with false pace ([output](rehearsal.txt), not a result): the paces of all trains of a sample, listed by unit, date, recording and time, are permuted across the whole sample, afresh for each printed slope, by one numpy generator with seed 2026 in the order printed. `--score` is run once, after this version is public, and the second scorer recounts it. Any change after that is listed as such.
