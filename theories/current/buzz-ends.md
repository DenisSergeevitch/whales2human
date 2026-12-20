# T-246 | Does one feeding buzz ending predict another?

**Open, insufficient coverage.** Of 48 matched comparisons only six
had different outcomes. All six favored the cue, all used a five-second
old recipient buzz and all drew the cue from tag a on their respective
date. These are repeated comparisons on three previously used dates.
No date reached the [planned minimum](../../experiments/buzz-ends-plan.md)
of ten decisions per cue in mixed groups.

## What is the comparison?

At 5, 10, 15, ... seconds of an ongoing B buzz, take the other wearer
A whose buzz was active five seconds earlier. Choose the latest start
if two qualify. Did that particular A buzz end at least two seconds
before the decision? Compare the chance that B ends within the next
five seconds with the chance when A was still buzzing at the cutoff.
Both groups require B to be active now. B can end immediately after
the decision, unlike the depth follow-up in
[#236](https://github.com/DenisSergeevitch/whales2human/pull/236).
A new buzz from A does not change the earlier mark's endpoint.

Match within date by ordered tag pair, exact elapsed B time and
whether A had already lasted five seconds when sampled. In each
group of n decisions compare every positive cue with every negative
one, weighting each pair by 1/n. Both percentages below use these
same weights. This gives each group total weight equal to the product
of its two cue counts divided by n. Randomly permuting flags within
group gives zero expected difference because every outcome is then
equally likely to receive either slot in a pair. This reference
ignores serial dependence. No pooled fit or significance test.

| Deployment | Ends / positive | Ends / negative | Weighted positive vs negative | Pairs with different outcomes / total | Drop one buzz in either role, difference in points |
| --- | ---: | ---: | ---: | ---: | ---: |
| 18 July 2005 | 4/7 | 8/14 | 66.15% vs 48.72% | 5/30 | +7.41 to +24.41 |
| 1 July 2017 | 1/1 | 3/3 | 100% vs 100% | 0/3 | 0 in 7 of 9 deletions, two undefined |
| 5 July 2017 | 1/4 | 7/13 | 33.68% vs 29.47% | 1/15 | 0 to +5.88 |

The unweighted July 5 rates go in the opposite direction. Different
group sizes matter. In 2005 a single positive case sw05_199b_171
accounts for two differing outcomes and a single negative case
sw05_199c_188 for the other three. The cue also misses. At age ten
seconds sw05_199a_117 continued beyond the horizon after sw05_199b_130
ended. On July 5 sw17_186b_247 ended while sw17_186b_208 continued.
That comparison alone gives the positive difference.

## Who qualified?

| Date in order above | B marks (at most 5 s) | Decisions outside coverage / no eligible A | Eligible (positive) | Unique B / A | Unmatched | Matched B / A / in both roles |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2005 | 586 (103) | 167 / 600 | 45 (19) | 35 / 37 | 24 | 21 / 19 / 3 |
| July 1 | 230 (5) | 196 / 414 | 12 (2) | 8 / 7 | 8 | 4 / 4 / 0 |
| July 5 | 466 (78) | 180 / 778 | 34 (10) | 26 / 27 | 17 | 17 / 16 / 7 |

Two 2005 decisions had multiple candidates. No ties. Require B onset
and the full horizon inside the joint window. Score audited endpoints
from [S101B](../../SOURCES.md#s101b-buzz-tables), never a missing row
as silence. Conditioning on B still buzzing excludes any earlier
response. A delayed annotation or pause could mimic an ending.

## How much survives?

Differences in percentage points. Parentheses give matched positive
and negative counts. The last two checks separately match B's previous
rate decline and last 100 m depth band. Three, zero and fourteen
eligible rows lacked the required bins on the respective dates.

| Check | 2005 | July 1 | July 5 |
| --- | ---: | ---: | ---: |
| First decision per B | +19.65 (6/13) | undefined | +4.21 (4/13) |
| A earlier by 1 s | -7.79 (6/14) | undefined | -7.61 (4/17) |
| A later by 1 s | +12.62 (8/15) | 0 (1/3) | +6.12 (3/10) |
| Rate decline | +36.73 (4/7) | 0 (1/2) | 0 (1/4) |
| Depth band | +11.11 (3/6) | 0 (1/3) | 0 (2/2) |

Moving only the donor changes a clock differently when roles reverse.
[After scoring](../../experiments/buzz-ends-plan.md#after-primary-scoring)
we instead moved each tag in both roles from -1 to +1 second in 100 ms
steps. In 2005 all 63 settings gave positive differences (+0.88 to
+25.73 points). July 1 gave zero in 22 of 42 settings and no comparison
in the rest. July 5 ranged from -6.85 to +4.84 points. Moving 186a
300 ms later already gave -6.72 points. The original comparison
remains but a higher-weight opposite comparison enters. B 186a_95
continues after A 186b_138 ends, while B 186a_67 ends with a negative
cue from 186b_102. These are sensitivity checks, not estimated errors.

Use [#119 timing](../failed/buzz-peaks.md) from
[S95T](../../SOURCES.md#s95t-norway-deployment-clocks),
[S101T](../../SOURCES.md#s101t-paired-tag-times) and
[S148M](../../SOURCES.md#s148m-norwegian-minute-records).
Minute agreement cannot resolve 300 ms. The two-second allowance
does not establish receipt. We rely on the original wearer assignments
and cannot check competing clicks, echoes or travel time from tables.
Shared prey, dive phase and prior slowing remain plausible explanations.

@TeaOwl used Codex for the plan, [replay](../../experiments/README.md#t-246-buzz-endings)
and a second enumeration from A intervals using decimal times and
fractional pair weights. It recovered 91 decisions, all primary
contrasts and clock ranges. This checks arithmetic on reused data.

On new paired recordings, measure arrivals and mark endings blind
to the other tag. Repeat the frozen comparison with both caller
directions represented and enough matched decisions to check prior
slowing and depth together. Keep dates separate.

## Follow-up on the two 2017 hits

[T-402](../failed/buzz-slowdown.md#could-a-more-recent-cue-have-arrived)
reproduced the comparison. Using [estimated tracks](../../SOURCES.md#s299r-regular-search-trains)
on the original clocks, even a sound at A's onset was too late for
both 2017 hits, including the sole July 5 win. The five 2005 wins
lack positions. The [timing and bin checks](../../experiments/buzz-slowdown/README.md#could-the-sound-arrive)
also show why a future rate or depth control should use windows fixed
from onset. The first bin width encodes part of the eventual end time.
The primary comparison above uses only the marked times.
