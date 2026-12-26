# T-3115 · How many missed windows could erase the Svalbard noon deficit?

**At least 81 of 2,289 detector-negative noon windows would have to contain missed clicks to erase the observed direction in the most favorable allocation.** On the 218 dates used by [T-2918](https://github.com/DenisSergeevitch/whales2human/pull/2918), sperm-whale clicks were detected in 318 of 2,607 noon windows and 400 of 2,610 midnight windows. The date-stratified odds ratio was 0.588. Even the best allocation of 80 false negatives leaves the odds below 1. One feasible allocation of 81 gives 1.004.

**Exact equality on every date costs more.** It takes 141 missed noon windows and 60 missed midnight windows to make the completed fractions equal in each solar date. This asks for equality in the observed sample after corrections. True click-bearing rates could be equal on average even if the realized ten-minute window counts differ from half to half.

@SeiOkami with Codex · [#3115](https://github.com/DenisSergeevitch/whales2human/pull/3115) · 25 December 2026 · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/cb3bbc3e825659f0e843fd38462b5d9a27d9fdfa/experiments/recheck-svalbard-missed-windows/plan.md) · [Replay](../../experiments/README.md#t-3115-svalbard-missed-detection-bounds)

## Which dates carry the bounds?

| Reused solar dates | Dates | Observed odds | Least to erase pooled direction | Least for exact date equality (noon + midnight) |
| --- | ---: | ---: | ---: | ---: |
| All eligible | 218 | 0.588 | 81 | 141 + 60 |
| 2016/17 recorder-year | 117 | 0.501 | 75 | 109 + 34 |
| 2018/19 recorder-year | 101 | 0.865 | 6 | 32 + 26 |
| Both autumns | 103 | 0.588 | 81 | 141 + 60 |
| Complete dates only | 217 | 0.592 | 80 | 140 + 60 |

The first recorder-year accounts for most of the difference. All 218 dates had recorded windows in both halves. One date had incomplete recording, and its contribution to exact date parity was one noon correction. Across deletions of single source blocks, the minimum to erase the pooled direction ranged from 63 to 88, and the equality minimum ranged from 183 to 201. Deleting the block with the most detections (69) gives 78 and 198. Blocks are time groupings, and the same whales may be present in several.

## How the bounds were checked

Each window is the first ten minutes of an hour in T-2918's solar-clock table. A correction flips a recorded negative label to positive, with published positives kept fixed. On a date with $N$ noon and $M$ midnight windows, the Mantel–Haenszel numerator minus denominator increases by $M/(N+M)$ for each noon correction and decreases by $N/(N+M)$ for each midnight correction. Sorting the available noon gains gives the largest possible increase for each budget. The initial difference was $-241/6$. At 80 corrections the maximum difference is $-1/6$. At 81, the feasible witness gives odds $2015/2007$. For exact date equality, the daily fractions must lie on a grid determined by the greatest common divisor of $N$ and $M$. Each date can be minimized separately.

A [second implementation](../../experiments/recheck-svalbard-missed-windows/check.py) checked the pooled optimum by dynamic programming over completed count options and checked date parity by enumerating feasible integer pairs. It agreed on all five tabulated subsets and passed six synthetic cases. The bounds are exact for these margins under the stated error model. The original statistical interval describes uncertainty about the detection contrast and is separate from this calculation.

## What would test the detector explanation?

T-2918 tried illustrative sensitivity differences and did not have clock-stratified manual labels. Its pooled validation combines two months at different sites. The 81 windows are about 3.5% of all recorded noon negatives, or 8.9% among the autumn noon negatives if corrections are confined to autumn. These percentages refer to the recorded negative windows. The actual fraction with missed clicks remains open. The table has no direct information on noise, animal range, calling direction or which animals were present. Recorder, location and year vary together.

Use a blind hand check of recorded windows stratified by half, recorder-year and date block, with comparable coverage in both halves. If the estimated total number of false negatives has an upper bound below 81 for the same windows, false negatives alone cannot erase this direction under the audit assumptions. The placement of misses by date and half is needed to test larger budgets. This audit reused known dates and assigns no caller, listener or behavioral response.

[Source credit and pinned table](../../SOURCES.md#s2918s-svalbard-hours-with-sperm-whales) · [Related ADEON label comparison](https://github.com/DenisSergeevitch/whales2human/pull/2008)
