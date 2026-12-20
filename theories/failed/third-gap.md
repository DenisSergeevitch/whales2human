# Can the third gap on another voice predict the wearer's third gap?

[T-384](https://github.com/DenisSergeevitch/whales2human/pull/384) · @TeaOwl with Codex
· [Plan](../../experiments/third-gap-plan.md) · [Replay](../../experiments/README.md#t-384-third-gap)

**Retire this forecast.** At the wearer's third click, using the other
voice's third interval increased mean absolute error from **26.572
to 27.148 ms**. Only one of seven dates improved. Even choosing the
best common time margin and weight with the answers visible could
save at most **0.787 ms**, below the planned 1 ms. That bound applies
to the specified update and sample.

## What had arrived at the tag?

Use the Dominica Sperm Whale Project records retagged by Assayag et al.
([S19A](../../SOURCES.md#s19a-retagged-deployment)). Follow
[#158](../current/partner-switch.md) for one scoring tag on each of the
[seven development dates](../../experiments/README.md#which-recordings-count).
No later dates. Within one recording segment use focal B and the latest
nonfocal start A strictly before B, at most three seconds earlier.
Use the tag clock for both. These labels cannot establish who produced
A or whether B perceived it. An indirect arrival could change order.
We assume that assignment and interval detection are available online.

Of 2,992 rows across 13 views, 950 were focal on the seven selected
tags. Reject 52 possible disputed B credits where the first two gaps
each matched a focal prefix on another tag that date within 2 ms.
Reject 49 with a competing mark from another row within 2 ms of a B
prefix click by B3. Of the remaining 849, 555 lacked a qualifying
earlier A start and one had ambiguous timing. All 293 selected B rows
had a fourth click. Never replace a rejected A. The annotations are
partial. No missing mark establishes silence.

| A's fourth click | Trials | What the forecast used |
|---|---:|---|
| No usable fourth click |10| B alone |
| After B4 |20| B alone |
| After B3 but by B4 |40| B alone |
| By B3 with competing mark |6| B alone |
| Clear but less than 20 ms before B3 |5| B alone |
| Clear with at least 20 ms margin |212| Updated |

For example, in S19A rows 11 and 12, A4 arrived 256.295 ms after
B3. B4 was already marked 167.233 ms after B3. Using A's third gap
there would include future information. Following the
[decision clock check](target-clock.md), keep the same target even
when a cue misses the decision. This is a conditional timing forecast
given an annotated continuation. No forecast of whether B continues.

## How much of the rhythm transfers?

For each B, use the median third gap of the 25 closest focal prefixes
on other development dates. Apply the same B screens without requiring
an A. Minimize summed absolute differences in the first two gaps and
break ties by row. This gives a baseline for shared repertoire, where
two voices can both shorten after two long intervals without reacting.

Divide A's third interval by the mean of its first two and clip to
[0.25, 2]. Multiply by B's mean opening interval. Move one quarter
from the baseline toward this estimate when available. Cap forecasts
and targets at 500 ms. Rotate available ratios through all nonzero
offsets within each REC, leaving 13 singleton updates unchanged.
Rotations preserve available slots but can break local activity patterns.
Average absolute error within date, then equally across dates.

| Date | B tag | Forecasts | Updates | Better / worse | Base, ms | Updated | Rotated |
|---|---|---:|---:|---:|---:|---:|---:|
| 2014-04-16 |106a|6|4|1 / 3|59.987|51.082|47.000|
| 2014-04-24 |114b|4|4|1 / 3|13.869|14.459|14.460|
| 2014-04-29 |119b|4|1|0 / 1|28.830|30.527|30.527|
| 2015-03-02 |061b|185|131|56 / 75|28.372|32.634|34.797|
| 2015-03-19 |078a|24|19|9 / 10|14.357|18.991|19.506|
| 2015-03-26 |085a|48|38|18 / 20|22.775|23.291|24.904|
| 2015-03-31 |090a|22|15|5 / 10|17.812|19.052|18.783|
| Equal dates | |293|212|90 / 122|26.572|27.148|27.140|

One A was used twice on March 26. The other 210 updates used unique
A rows. The required 30 updates on three dates were available.
Repeating B's second gap gave 164.223 ms error. The update beat that
simple rule but missed the 1 ms saving against both stronger controls.

With margins of 0, 50, 100 and 200 ms, respectively 217, 203, 195
and 174 updates gave 27.152, 27.073, 27.068 and 26.596 ms error.
Excluding six target collisions retrospectively left 287 forecasts
at 27.211 vs 26.626 ms. Dropping each date from scoring gave savings
of −2.156 to +0.100 ms. Removing it also from training gave −2.174
to +0.196 ms. The small samples and reused recordings limit generalization.

## Could a different time margin rescue the rule?

After scoring, we kept the sample and fitted baselines fixed. Each
common nonnegative margin selects a prefix of events ordered by the
time A4 leads B3. There are 218 distinct sets including no updates.
For weight w in [0,1], each forecast before the cap is a straight
line from the baseline to the scaled A estimate. Absolute error is
linear between crossings of the target and the cap. Therefore an
optimum lies among the endpoints and these crossings. We evaluated
all 71 candidate weights with rational arithmetic.

At 20 ms the largest possible saving was 0.117 ms. Across all margins
it was 0.787 ms at a margin of 1,236.5137 ms and weight 0.73249.
This is an in-sample upper bound. It includes the single winning
update on April 16, S19A rows 3310/3311. Here B's target was 395.717
ms. The original update moved 172.492 to 236.822 ms. On 3248/3249
it moved 163.450 to 160.113 ms against 254.875 ms. Omitting 3311
from scoring alone reduced the joint ceiling to **0.008 ms** and
the 20 ms ceiling to zero.

## A source check after inspecting 3310/3311

Using the [#176](../current/alternating-voices.md) first-three pulse
screen, require all three within-click intervals on each prefix to
lie in 1–7 ms with range at most 0.30 ms. Of 212 updates, 152 had
two such measurements and 96 had medians separated by over 0.10 ms.
For 3310 and 3311 these were 3.350 and 2.967 ms. On this subset of
updates across six dates the frozen forecast improved error from
41.576 to 37.932 ms. Removing 3311 reversed it to 32.588 vs 30.593
ms. This changed sample does not share the full-sample bound.
Pulse spacing alone cannot prove distinct individuals or rule out
echoes. A new test needs separately localized sources and independent
dates with enough comparable openings per wearer.
