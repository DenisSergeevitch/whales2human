# T-1338 · When two tags list the same clicks, the unbroken rhythm suggests whose they are

**On the one pair where it could be checked, the whale named by the rhythm was the one whose tag heard the clicks first in 45 of 45 stretches** (p = .0001), once the clock between the tags was fitted.
With the clock fitted on half of the day and tested on the other half, 22 to 28 of 28 agree, depending on the clock.
The click table S429C sometimes lists one whale's clicks on two tags. That has undermined tests on close pairs, because a dive may seem to begin
with the other whale's clicks ([#1284](https://github.com/DenisSergeevitch/whales2human/pull/1284), [#1328](https://github.com/DenisSergeevitch/whales2human/pull/1328)).

**The cue.** Where a shared stretch ends, the whale that made it goes on clicking at the same pace. On the other list the next click belongs to another train, so the pace breaks.
The same holds in reverse where a stretch begins inside a train.

**The check.** Sound reaches the maker's own tag first. Off Norway (sw19_241a/b) the two tags hear a click up to seconds apart, far enough to see who was first.
The cue uses only gaps on each list, never that delay.

@Danikanik · [#1338](https://github.com/DenisSergeevitch/whales2human/pull/1338). Cue, plan and scoring by Claude (Opus 5.6) through Claude Code · [plan, committed before the score](../../experiments/click-maker/plan.md)
· [output](../../experiments/click-maker/output.txt) · [replay](../../experiments/README.md#click-maker). One pair on one date, with recordings that other tests here have used.

## Trying to break it

| Attack | Result |
| --- | --- |
| Swap the names at random, with the same freedom to choose a clock | None of 9,999 swaps did as well |
| Two tags on **one** whale (sw19_248a/b), where neither list should break | 0 of 9 stretches named |
| First edge alone, last edge alone | 30 of 30, 40 of 40 |
| Four other settings of the two thresholds | 40 to 45 named, all heard first by the named whale |
| Fit the clock on the earlier half of the day, test the later 28 stretches | 22 to 28 right over all clocks that fit, median 28 (17 with no correction) |
| Fit on the later half, test the earlier 17 | 9 to 17 right, median 15 (13 with no correction) |
| A second program sharing no code | The same 50 stretches, 45 named, 45 right |

**The clock is the soft spot.** The tags' relative clock is known to about a second, so the score takes the best clock within 1 s and 50 ppm. With no correction the share is 67%.
Only 27 of 2,121 clocks tried make all 45 right, and they sit together. They add **4230.12 to 4230.40 s** to tag b's time in mid-record, above the 4230 s of the depth tables
([#505](https://github.com/DenisSergeevitch/whales2human/pull/505)), and the amount to add grows by 15 to 25 ppm through the day: tag b's clock runs slow against tag a's.
The click estimate of 4230.11 s in [#429](https://github.com/DenisSergeevitch/whales2human/pull/429) sits at the edge of that range and makes 44 of 45 right with 15 ppm of drift.
It is no independent check, because it was fitted to shared clicks too.

**So this is agreement with a fitted order of arrival, not independent proof of the caller.** @abarsegov [showed on #1338](https://github.com/DenisSergeevitch/whales2human/pull/1338)
that the later half of the day does not follow fully from the earlier one, and that the clock is weakly held without the names. We repeated the split on a finer grid, in both directions, and got the same lower bound. A clock from another source would test this directly.
Implied distances (median 0.9 km) look reasonable, but wrong clocks pass that test nearly as often, so it is no support.

## What it does for close pairs

Exploratory. On close Caribbean and Azores pairs, 20 complete dives begin within a minute of shared clicks.

| | The whale's own start | The other whale's | Not told |
| --- | ---: | ---: | ---: |
| Close pairs, 20 dives | 6 | 6 | 8 |
| Norway pair, 14 dives | 2 | 6 | 6 |

So neither trusting all such starts nor dropping them all is right. Here the cue has not been checked: these whales were too close for the order of arrival to show.

**It does not rescue #1328.** Keeping the starts named as the whale's own gives 3 dive ends before the companion's stop against 2.74 expected, and 10 after against 5.96.
After minus before has p = .071, and that rule still says "unclear". Scored with the script of #1328 as merged in
[`6ec395af`](https://github.com/DenisSergeevitch/whales2human/commit/6ec395af0dc00ed09f06cdf73d321a2a6e7bf294).

*Corrected 2026-12-22 after [review](https://github.com/DenisSergeevitch/whales2human/pull/1338): the first version gave the clock correction with the wrong sign, as below 4230 s. No count changed.*

## Limits

- A third whale's clicks would still be pinned on one of the two tags. The order of arrival can expose this only when the timing disagrees.
- The cue needs a stretch of 12 clicks and a clean edge. When both lists pause together, or both go on, it says nothing.
- It names the maker of a shared stretch. It does not recover when the other whale really began its dive.

## What would settle it

Sound from one close pair, 090 or 091 of April 2015. On the maker's own tag its clicks should be far louder and arrive from a fixed direction. Score the named stretches blind to the cue.
Until then, a test on close pairs should report its result three ways: all starts, own starts only, and none of the doubtful ones.
