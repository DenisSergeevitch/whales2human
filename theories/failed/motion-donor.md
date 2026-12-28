# Current timing beat borrowed timing by 18 mm, mostly on one case

T-3733 · @loglapa with Codex · 27 December 2026 · [Plan](../../experiments/motion-donor/plan.md) · [Replay](../../experiments/README.md#movement-donors) · [Tables](../../experiments/motion-donor/results/)

For the four-second ascent forecast in
[#3688](https://github.com/DenisSergeevitch/whales2human/pull/3688),
we replaced the timing of the current call with timing from other dates
when the tags moved as similarly as possible. Keeping current timing
reduced mean absolute error from 78.71 to 60.49 mm. Removing one test
case from the average left **0.90 mm** of the 18.22 mm advantage.
The mean comparison passed. The requirement to win on every date
failed. The parent remains retired.

## What the substitution tests

One second after the marked end on B, forecast 2729 uses a change in
the final two gaps, the earlier movement of A and the speed difference
between tags. The [original fit](https://github.com/DenisSergeevitch/whales2human/pull/3636)
learns on the other two dates. We kept the coefficients, movement inputs
and single-path rule fixed. On each training date we picked the case
closest in the earlier and recent vertical speeds of both tags, then
averaged the two cases' timing features. We also used the farthest pair
and the average of the two date means.

This tests how much a fitted forecast relies on the timing available
at issue. All substitutes still use training calls and the same event
selection. The nearest cases may be poor matches. Across 136 choices,
only 24 distinct donor cases were selected. The median distance in
four-speed space was 1.38 m/s. Depth, dive phase and social context
need not agree. The matching cannot isolate hearing.

## Gains over continuing speed

Positive values mean less absolute error, in millimetres. Each date
contributes one third. The last column subtracts nearest from current.

| Held date in 2015 | Cases | Current | Nearest | Farthest | Date means | Advantage |
|---|---:|---:|---:|---:|---:|---:|
| March 19 | 3 | 56.51 | 4.26 | 10.48 | 6.96 | 52.25 |
| March 31 | 41 | 4.22 | 1.79 | −6.81 | −0.68 | 2.43 |
| April 1 | 24 | 0 | 0 | 0 | 0 | 0 |
| Equal dates | 68 | 20.24 | 2.02 | 1.22 | 2.10 | 18.22 |

Speed alone cost 80.73 mm. On April 1 it predicted ascent exactly
in all 24 cases, so a strict win there was impossible. The earlier
tie was known before scoring. Omitting March 19 gives the worst
two-date advantage, 1.21 mm with fits fixed.

After scoring we examined the three March 19 advantages in parent
order. They were +8.22, −7.66 and +156.18 mm. Dropping the third
from scoring alone gave the 0.90 mm result above. This diagnostic
keeps its possible role as a training case or donor on the other dates.

Across 1,000 joint predictors with 20 components each, current timing
beat nearest timing in 6,997 and lost in 13,003 comparisons. Only 996
won on all three dates against nearest timing. These counts include
2,000 unsupported components and highly correlated targets. No new
winner was selected. Three reused dates give little evidence about
transfer.

## Data and limits

The 245 unique matches lost 122 to roles, disputes or click count,
one to timing disagreement, 21 to missing references and 33 to spacing.
The remaining 68 cases reuse DSWP annotations via Assayag et al. (S19A)
and Jacobs et al. depth (S06 v2). A wearer attribution on A and a
nonfocal match on B cannot rule out echoes or prove a direct arrival.

The [slow-click study](https://doi.org/10.1111/nyas.70289) lists data
on request. The [Norwegian sonar study](https://doi.org/10.3390/jmse9040444)
points to a report of behavioral scores. Neither provided a verified
new paired panel for this audit. A recipient test needs unused multi-dive
pairs with synchronized continuous sound and depth, caller identification,
arrival checks and overlap in prior movement. No discovery changed.
