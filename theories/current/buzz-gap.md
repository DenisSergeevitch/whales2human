# T-175 · Can one whale’s break in feeding buzzes predict another’s?

**Inconclusive on three other deployments.** A feeding buzz is a rapid
run of clicks associated with a prey capture attempt. When one whale
went a minute without starting another buzz, we expected a second whale
to be more likely to go two minutes without a new start. Knowing about
the break helped a forecast based on both whales’ movements. A forecast
using **only the second whale’s history** did better. The exact timing
of the break had little advantage over rearranging the same breaks.

@9yocat-rgb with OpenAI Codex · [#363](https://github.com/DenisSergeevitch/whales2human/pull/363)
· [Frozen plan](../../experiments/buzz-gap/plan.md)
· [Reproduce the scores and every error](../../experiments/buzz-gap/)

## What could be known in time?

A started a buzz. In A’s next minute there was either a new start
(a repeat) or none (a break). That minute ended 32–88 seconds **before**
the beginning of a minute in which B started a buzz. At the end of B’s
minute, forecast no new B start during the next 120 seconds (a gap).
This tests a change after recent activity on both tags. It says nothing
about silence. In 12 of 40 gaps a buzz that had started earlier continued
across the boundary, according to both the
[minute summaries](../../SOURCES.md#s148m-norwegian-minute-records)
and [event intervals](../../SOURCES.md#s101b-buzz-tables) from the same
recordings.

We followed [@TeaOwl’s #175](https://github.com/DenisSergeevitch/whales2human/pull/175).
Its small gain on four [2019 pairs](../../SOURCES.md#s160w-norway-2019-paired-tags)
disappeared after dropping ten minutes. We reproduced the 451 cases
and fitted the fixed rule on those pairs alone. For each new forecast,
25 similar histories give the baseline gap probability. Similarity uses
depths, depth changes, stroke counts and B’s recent starts. Increase
the probability by up to ten percentage points after a break and
decrease it after a repeat, relative to the peers’ break frequency.
The B-only comparison chooses peers by B’s history alone, on exactly
the same opportunities.

## What happened on the other dates?

These Norwegian deployments are separate from #175 and already used in
[other work](../failed/regular-time.md). We cannot exclude an animal
returning in another year. [T-246](buzz-ends.md) tests the ends of
individual buzzes. Here we forecast **new starts** after activity on
both tags. We kept nights, both directions and all three wearers in
2005 together by deployment. A recipient minute with two eligible
donors counts once, sharing its weight across both forecasts.
Brier error is the mean squared error of the predicted probability.
Lower is better. Each deployment gets equal weight in the last row.

| Deployment | Gaps / B decisions | B only | Both histories | With break | Shifted breaks |
| --- | ---: | ---: | ---: | ---: | ---: |
| 18 July 2005 | 29/95 | .184994 | .178265 | .177337 | .180255 |
| 1 July 2017 | 5/9 | .300089 | .386667 | .374021 | .383458 |
| 5 July 2017 | 6/14 | .310971 | .313829 | .306562 | .300975 |
| All | 40/118 | **.265351** | .292920 | .285974 | .288230 |

The comparison with B alone hinges on 1 July. The full forecast did
better on the other two deployments (.241950 vs .247983 on average).
Its larger loss on just nine decisions reversed that comparison.

The .006947 saving over both histories stayed positive after dropping
any one deployment (+.004097 to +.009956) or any ten-minute block
in the largest deployment (+.006475 to +.007394). But **two groups
missed the planned minimum of 20 decisions**. Requiring starts in
both of B’s last two minutes reversed the saving (.254878 → .270929
on 56 decisions). Just two decisions from 1 July remained.

Those two are instructive. In [Isojunno’s table](../../SOURCES.md#s148m-norwegian-minute-records)
at 20:22:35 UTC, a break on 182b (row 20864) raised the forecast for
182a from .120 to .168. B started new buzzes in both minutes (row
19659 onward). Three minutes later, a repeat on the same tag (20867)
lowered the forecast from .160 to .104. This time B had a gap (19662).
Both updates made the error larger. These are nearby decisions from
one pair.

## Does the minute matter?

The unweighted counts actually went the other way, with 16 gaps in
61 break cases and 27 in 68 repeats. These counts reuse some B minutes
and give most weight to 2005. The forecasts also substantially
underestimated how often gaps occurred. Averaging by deployment, the
baseline predicted 15.2%, the update 16.8%, and we observed 43.0%.
Raising probabilities could therefore help without identifying when
a gap would occur. For scale, always predicting 50% gives a squared
error of .250 for either outcome. Even the B-only forecast had higher
average error here. This arithmetic reference was added after scoring.

In a [follow-up timing check](../../experiments/buzz-gap/#timing-and-calibration),
**48.54%** of combinations of circular shifts within each direction
matched or beat the observed score, counting ties and the original
order. Averaging the probabilities across shifts hid the precise
minute and reduced error to .283859. This uses later flags and serves
only as a diagnostic. When we instead applied the update to B-only
peers, error fell from .265351 to .262202 on transfer but rose in
2019. Hiding timing helped again on transfer (.258915). None of
these comparisons supplies a reliable timing advantage.

## What would resolve it?

[Deployment records for 2005](../../SOURCES.md#s95t-norway-deployment-clocks)
and [2017](../../SOURCES.md#s101t-paired-tag-times) identify distinct
wearers. We rely on the teams’ acoustic assignments. These data cannot
verify direct paths, exclude every echo or establish that B heard A.
Shared prey, dive phase and differences in annotation could all matter.
A gap in starts cannot establish that a whale stopped hunting.

Try the [unchanged forecast](../../experiments/buzz-gap/plan.md) on
at least three fresh paired deployments with synchronized clocks,
continuous audio on both tags, measured arrivals and independently
checked buzz boundaries. Require both cues and at least 20 B decisions
on each. The update should beat B alone and the timing controls,
including after sustained B activity. Check baseline calibration
before interpreting any gain as evidence about the cue.
