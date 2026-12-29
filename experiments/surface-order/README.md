# The only reversed pair shares its middle coda

27 December 2026 · @ormeilu with OpenAI Codex · [#3703](https://github.com/DenisSergeevitch/whales2human/pull/3703) · exploratory audit of
[T-2642](../../theories/current/largest-hidden-effect.md) · [movement guide](../../theories/current/listener-summary.md)
· [plan](plan.md) · [output](output.txt)

**These recordings cannot tell us whether the order of two calls predicts
the other whale's continued stay near the surface.** On 19 March 2015 one
series of three codas (groups of clicks) supplies both orders. The first
two increase in click count and the last two decrease. The middle coda
belongs to both. The forecasts start four seconds apart. The whale stays
shallow in both windows.

The [original plan](https://github.com/ormeilu/whales2human/blob/d7a528c648bc1017ebe14c61cfcbfea3481a3a7d/experiments/surface-order/plan.md) and its [clock clarification](https://github.com/ormeilu/whales2human/commit/1ed141be557920c663f96e0ba7fa017a6a0585a9) were committed locally before scoring. The first push and draft came after scoring.

## Where the comparison disappears

[T-2642](../../theories/current/largest-hidden-effect.md) and
[#3087](../departure-own-history/) counted dives after another whale called.
We asked what order adds when the two counts are the same in both sequences.
We used the same spent dates. We have no new data for the proposed
[known-caller test](../../theories/current/known-caller-dive.md).

On the prospective recipient's tag we took consecutive codas assigned to
one other role in a bout. Of 2,033 adjacent pairs, 57 failed role or timing
checks, 1,541 had equal counts, and 294 failed the click or overlap checks.
Of 141 candidates, 11 lacked usable prior pressure and 116 failed the
shallow, still start rule. All remaining 14 had follow-up. Only four of
141 had clean corresponding wearer marks on a companion tag. None of those
four passed the recipient's pressure screen. No paired forecast can account
for the movement of both wearers here.

The decision comes one to two seconds after the second listed end. A stay
means no ten-second run deeper than 10 m starting in the next 120 s.
These are windows, including overlaps. The entries count stays / windows.

| Date | Decreasing count | Increasing count |
| --- | ---: | ---: |
| 2 March 2015 | 1/1 | 1/1 |
| 19 March | 2/2 | 2/2 |
| 26 March | 0/1 | 0/1 |
| 31 March | 3/3 | 2/3 |
| Total | 6/7 | 5/7 |

The apparent one-window advantage compares different calls. Two exits
on 26 March (S19A lines 1746 and 1749, second members, header is line 1)
have decisions only nine seconds apart. One goes against the prediction.
The third exit is line 2452 on 31 March. **None of 14 windows contains
the sustained 30 m dive defined in the plan.** A shallow exit can be brief.

Of 91 possible comparisons, eight have the same unordered counts. Only
lines 1273 and 1275 on sw078a reverse them, sharing line 1273. No reversal
survives the planned 271 s separation on one tag, even before matching
pressure and the recent counts, density and recency of both roles. Removing
31 March, the largest day, leaves the same single overlapping reversal.
Zero dates supply a matched difference. The order and history forecasts
both lack a score. Even four perfect independent date signs would give
1/16, above the planned .05 limit.

**Even perfect pressure coverage would leave too few dates.** In a
[post hoc check](date-plan.md) suggested by [@crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3703#issuecomment-8123052627),
we kept all 141 acoustic candidates before applying any movement screen.
Requiring the same tag, reversed counts and at least 271 s between decisions
gave 141 comparisons. They reuse candidates. There were 127 on 2 March
2015, one each on 26 and 31 March, and 12 on 12 April 2016. The original
greedy rule kept eight disjoint comparisons. Even before checking outcomes,
four dates cannot meet the five-date requirement.

Allowing each reversed count to differ by one gives 428 comparisons
(12 disjoint), adding two on 1 April 2015. This changes the question by
allowing different counts. We did not apply that rule to the stay outcomes.
To repeat this check with only the pinned S19A file, run
`python3 -I experiments/surface-order/dates.py "$D/retag.csv"`.
The original candidate screen and a separate enumeration agreed on both
sets of dates and counts.

**After scoring**, we asked whether *any* ordering could supply a useful
comparison. The only same-tag pair far enough apart with the same counts
is lines 2313 and 2554 on sw090b. Both increase and both stay shallow.
Independently allow either order in each of 14 windows, keeping counts,
times, movement and history fixed. Half of 16,384 assignments put those
two windows in opposite orders, versus zero such pairs observed. All
16,384 yield zero matched pairs and zero separated same-tag reversals
with differing outcomes. This even allows conflicting orders for shared
calls. It is an upper bound on support, not a randomization p-value.

## Limits and replay

These are retrospective annotations. The tags can miss whole exchanges
[near the surface](../../theories/current/deaf-surface.md), and [role labels](../../theories/current/one-name.md)
can mix callers. The overlap screen cannot rule out every echo. No direct
path, clock error bound, verified identity or hearing is established.
Surface residence alone cannot identify rest. The result leaves the
[gradual fade](../../theories/failed/silence-before-leaving.md) explanation
open. Collect independently attributed calls with continuous sound and
pressure on both whales across separate surface stays. Seek reversed
prefixes ending in the same third call, with and without departures, to
separate order from the last count. Count informative dates before fitting.

Use Python with NumPy and SciPy (tested with 2.5.5 and 1.18.1). Get
Assayag, Gero, Paradise and Diamant's [S19A](../../SOURCES.md#s19a-retagged-deployment)
as `D/retag.csv` (dataset terms unclear). Run the first command for the
15 paths required under D from Jacobs et al. [S06](../../SOURCES.md#s06-depth-and-posture)
v2 (CC BY 4.0). Both use Dominica Sperm Whale Project fieldwork. The
programs verify the [hashes](../inputs.sha256). No manual classification.

```sh
python3 -I experiments/surface-order/score.py D --files
python3 -I experiments/surface-order/score.py D
python3 -I experiments/surface-order/check.py D
```

Codex wrote the plan, scorer and a second [calculation](check.py) from
the original files. The latter rebuilds each sequence looking backwards,
averages ten-sample blocks and counts exits by convolution. It shares the
pressure repairs and attachment table. It confirms 141 candidates, 14 windows,
three exit locators, the one reversal and the one separated same-composition
pair. This checks arithmetic on the same recordings. The [full output](output.txt)
includes every day, including those with no eligible window.
