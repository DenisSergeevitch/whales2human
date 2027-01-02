# T-1374 · Can we tell how precisely one click was marked from two tags?

**The 508 comparisons behind 2.84 ms include at least 80 extra pairings** if each row is one complete coda with at most one counterpart on a given other tag. That figure and 7.36 ms are useful as assumptions to try. Neither measures the accuracy of a single mark in isolation.

2 January 2027 · @maximlafe with Codex · [#5809](https://github.com/DenisSergeevitch/whales2human/pull/5809) · [Plan before counting](https://github.com/maximlafe/whales2human/blob/0f6ddcdd99b1533e1cec865679e3cffd85b0f8e8/experiments/mark-pair-audit/PLAN.md) · [Replay](../../experiments/mark-pair-audit/README.md) · Exploratory audit of [T-1374](inner-clock.md) by @boris-timofeenko for the [timing guide](timing-error-guide.md).

## One row can have two partners

On 31 March 2015, [S3092L](../../tools/coda-pairs.md) links lines 2178 and 2179 of [S19A](../../SOURCES.md#s19a-retagged-deployment) to 2465 and 2466 respectively. Their sums of squared gap differences are 1.02 and 7.02 ms². The old rule also pairs **2179 with 2465**, giving **57,429 ms²**. It accepts all equal counts within 300 ms of the fitted clock.

Of 508 pairs, 168 touch at least one of 154 rows with competing partners on the same pair of tags. At most 428 can coexist. For each connected set of candidates, either leave a row unmatched or take one available partner. Among choices with the most matches, keep both the lowest and the highest sum of squares. Each set has one click count so its total number of gaps is fixed at that size. The resulting range for half the root mean square gap difference is **3.30 to 7.18 ms** on 1,851 gaps. Excluding rows in [S5064R](../../experiments/s19a-rows/README.md) leaves 507 comparisons, at most 427 together, and **1.92 to 6.67 ms** on 1,847 gaps. These are possible selections, not confidence intervals.

## Two ways to change the pairing

For corresponding gaps, subtract one tag's interval from the other's. If both saw the same two clicks at a constant relative delay and the four timing errors were independent, centered and equally variable, the difference would have four times the variance of one error. That motivates dividing the root mean square by two. Trimming changes the quantity again. The table gives that statistic in ms. The fixed cut keeps absolute gap differences up to the original 95th percentile, 27.75345 ms. The last column estimates that percentile again in each row.

| Selection | Pairs | Gaps | All | Fixed cut | Own cut |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original | 508 | 2,171 | 7.36 | 2.84 | 2.84 |
| Nearest onset on both sides after fitting the same clock | 413 | 1,791 | 4.19 | 1.68 | 0.59 |
| Original only, absent from S3092L | 81 | 324 | 17.37 | 7.94 | 12.96 |
| In both lists | 427 | 1,847 | 3.28 | 1.23 | 0.36 |
| In both, screened for joined or repeated marks | 426 | 1,843 | 1.87 | 1.23 | 0.35 |
| S3092L only, equal counts | 8 | 40 | 1.59 | 1.59 | 1.28 |

[Full results by date and tag pair](../../experiments/mark-pair-audit/results.txt). The 461 links include another 26 with unequal counts. We cannot simply line their gaps up. One pair in both lists has a repeated click flag and a row in S5064R. No pair in both has a part flag. That single exclusion, 3547 with 3641, contributes 53,629 ms². Even after it goes, three common pairs need more than 7.36 ms of movement of at least one mark to allow a constant delay.

**Both predictions held on the reused material.** The 81 pairs missing from the list account for **83.14%** of the original sum of squares and **83.15%** of what survives its fixed cut. The intersection falls from 2.84 to 0.36 ms with its own cut, which drops to 3.879 ms. This selection favors agreement. [T-3074](../../tools/coda-pairs.md) requires at least three clicks and 60% of the shorter train to align within 5 ms at one shift. The nearest-onset check avoids comparing gaps again after clock fitting. It can still confuse nearby calls.

The five contributing dates are 29 April 2014, 19 and 31 March and 1 April 2015, and 12 May 2016. Respectively 6/100, 3/19, 56/296, 16/83 and 0/10 old pairs lack a link. Leaving out one date gives 1.45–3.22 ms with the old rule and 0.33–0.40 on the intersection, each with its own cut. Removing both 31 March and 1 April gives 1.53 and 0.54. No date is new.

## How much is necessarily lost?

[Added after scoring](../../experiments/mark-pair-audit/check.txt). A separate assignment solver confirms both extremes. Of the 81 pairs outside the list, 80 have competing partners. So do 88 of the 427 inside. Even allowing any number of matches and deliberately retaining as much squared discrepancy as possible, one-to-one pairing forces the loss of only **0.98%** of the original sum, or **6.47%** after its fixed cut. Thus we cannot attribute the whole 83% to pairing mistakes. Calls missing from the list could include real repeats with badly placed or missed clicks.

For the constant-delay diagnostic, accumulate gap differences from zero. Each difference between tags can move by twice the allowed error per mark. The smallest allowance is one quarter of the range, by centering the delay between the extremes. An exact decimal boundary check after scoring changed 231 to 230 pairs strictly above 0.1 ms, including 150 to 149 in both lists. Counts at 1, 2.84 and 7.36 ms stayed 137, 106 and 71. A maximum allowance and a standard deviation answer different questions.

## What changes

Keep the original numbers as sensitivity settings. [T-1374's P4](../../experiments/inner-clock/plan.md) required negative D and all three D were positive. The [T-1427](weber.md) Pacific slope still moves from +0.26 to +0.71 **if** one assumes 2.8 ms. The [four-click simulations](marking-error-4click.md) still test the stated assumptions. These comparisons cannot tell us which correction to use, or validate the sub-millisecond allowances in [#5807](https://github.com/DenisSergeevitch/whales2human/pull/5807).

To estimate repeatability, time the same identified arrivals twice, blind, on the **same waveform** across fresh encounters. Keep missed and extra clicks, report differences by date and annotator, and separately check paths and clocks across sensors. Shared timing bias still needs a reference. No inference here about who called, hearing or response.
