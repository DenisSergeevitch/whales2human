# Which assumption rules out 41 early returns?

T-4977 · [#4977](https://github.com/DenisSergeevitch/whales2human/pull/4977) · 29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

**The answer depends on how a return is timed when both sides start.**
With both [row repairs](https://github.com/DenisSergeevitch/whales2human/pull/4592),
the [old argument](../race-ranks/README.md#keeping-the-clock)
no longer excludes 41 early returns. The narrower model that was
actually fitted in [T-3462](../race-ranks/plan.md) still does. It
requires at least **42.1857** in expectation on this list, even allowing
different rank pairings in every window. This small discrepancy does
not survive all date omissions.

[Original decision](plan.md) · [Fits](result.txt) · [Three targets](middle.md)
· [Influence of dates](dates.md) · [Source versions and replay](replay.md)

## What is counted?

On 13 reused Dominica dates, look one second after an eligible wearer
label W starts. A different label C must have been active in the
preceding 15 seconds. A non-copy C start between 10 ms and one second
after W makes this a **joined** window. No C there means **plain**.
Use the [same validity, near-tie, copy and disputed-wearer rules](../race-ranks/plan.md#fixed-inputs-and-clock-construction)
and @venglov's [censoring correction](../after-overlap/score.py).
C pools the earliest of the other labels, including a newcomer.
Count C if it supplies the next labelled start in the 15 seconds
after the decision. Early means in the first three of those seconds.
The original and repaired labels are retrospective. Conditioning on
a resolved window selects future outcomes. This is a comparison of
counts, with no live forecast or claim that a particular whale heard
another.

| Input | C wins, joined | C wins, plain | Early C, joined | Old lower bound | Fitted family, lower bound |
|---|---:|---:|---:|---:|---:|
| Original | 98/262 | 323/544 | 38 | 45.133 | ≥47.0636 |
| Repeated clicks removed | 98/263 | 325/547 | 38 | 45.068 | ≥46.9659 |
| Also split joined rows | 100/266 | 326/553 | 41 | 40.030 | ≥42.1857 |
| Split using S01 onsets | 100/266 | 326/553 | 41 | 39.968 | ≥42.1162 |
| Delete 77 original rows instead | 96/249 | 318/538 | 36 | 41.053 | ≥42.9663 |

In all versions 8 joined and 32 plain decisions lack a labelled
winner. The [counts by date](rosters.txt) include those exclusions.
For the full repairs this leaves 266 of 274 and 553 of 585.
To reproduce the census, use the [same command](replay.md#replay)
with [rosters.py](rosters.py) in place of reproduce.py.

The old column is displayed to nearest .001. The new lower bounds
round down. Both readers agree in the [full output](result.txt).
Inserting split parts adjacent to the original instead of appending
them leaves the repaired results unchanged. Removing the 77 affected
rows also changes histories. Its marginal-only result **36 against
41.052715** differs from 36 against 43.35 in
[the T-4592 register at 9e9b5eaf](https://github.com/sergey-nechaev/whales2human/blob/9e9b5eaf65ec86cfd3a466a3d534e61078825874/experiments/s19a-rows/sentences.csv).
The latter numbers also occur in a [different calculation](../race-ranks/extra.txt#L33-L34)
omitting all of date 090 from the original instead. The decision
under deletion is unchanged. [Replay](replay.md) specifies exactly
which lines were removed here.

## Why matching two totals is easier than three

With the corrected table a single 64-bin rank pairing fits both
overall totals to numerical precision. Its smallest larger arm error
on the original table was 0.18539 percentage points. The previous
study [already found a finer fit](../race-ranks/README.md).
No fit of those totals alone requires matching the early count.

Write F and G for the two fitted probabilities of a return by time u,
with w=F(15), c=G(15). The fitted family fixes the probability of
both starting to wc. It also keeps the distribution of a starter's
delay unchanged whether or not the other starts. The chance of at
least one start is d=w+c−wc.

* When C alone starts, its raw mass of early wins is (1−w)G(3).
* When both start, C has won early if by a time u through three
  seconds C has started and W has not. Even under the most adverse
  pairing the raw mass of that event is at least wG(u)−cF(u).

These two cases are disjoint. Add the first mass to the largest
second bound, including zero, and divide by d. The [integer
calculation](replay.md#what-the-integers-certify) uses only rate edges.
It proves the exclusion for the fitted clocks before requiring
any single shared pairing or matching the two overall totals.
A sample count can fall below its expectation. This is an exact-fit
test, with **no** significance or causal interpretation.

## What if a solo return can be timed differently?

[@vivogf independently checked the edge sums](https://github.com/DenisSergeevitch/whales2human/pull/4977#issuecomment-8185846802)
and derived sharp results for the single early count. With
window-specific laws either restriction relaxed alone admits 41.
Their [#4985](https://github.com/DenisSergeevitch/whales2human/pull/4985)
requires a common rank pairing within each recording, holding the
conditional timing laws fixed. That pooling imposes a stronger
restriction.

We require **all three targets** at once. With only raw return curves
fixed, a [constructive fit](corners.md) exists. Keeping the start
probabilities fixed as well, [the next test](middle.md) finds how
much a delay law conditional on solo or joint status must be allowed
to depart from the same side's law over all its returns. We measure
the largest difference in probability assigned to any set of delays
(total variation), taking the worst window, side and status.

| Split timing | Too little freedom | Sufficient for all three |
|---|---:|---:|
| Accumulated gaps | 6.329864% | 6.329871% |
| S01 onsets | 5.847257% | 5.847270% |

A first attempt also suppressed early wins in plain windows and
failed to certify the plain total. A [follow-up](middle-follow.md)
uses four regions of the fitted curves. One mixture per repair
works throughout the 819 windows. Each component reads only F and
G when applied, but the regions were selected using the known
groups and the mixture was fitted to known counts. It permits
different rank laws for different windows. It need not define one
timeline for overlapping forecasts. The numbers above resolve a
mathematical question about the fitted rates, with no estimate of
how much a real whale changes its timing.

## How much depends on the dates?

The [refitted sensitivity test](dates.md) fails. Removing 1 April
2015 or 12 April 2016 and retraining permits a match to the early
count alone even with fixed conditional delays and product overlap.
Removing the largest date instead leaves an exclusion, 12 against
at least 14.060 on 162 windows with accumulated starts. Giving each
date equal weight permits a match on the full set, while removing
a date with just two cases can reverse that answer. Reused dates and
uncertain onset and role labels preclude interpreting the gap as a
general behavioral law.

[Next test](../../theories/current/early-race.md) · [Joining guide](../../theories/current/joining-summary.md)
· [S19A](../../SOURCES.md#s19a-retagged-deployment) by Assayag, Gero,
Paradise and Diamant · [S01](../../SOURCES.md#s01-dominica-dialogues)
by Sharma et al. and Project CETI. Both reuse DSWP observations.
