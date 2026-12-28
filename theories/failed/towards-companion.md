# T-1931 · Whales that stay together are not shown to head for each other

**Not shown.** The direction to the nearest companion within 5 km did not improve the forecast of a whale's next hour (error removed -0.8%, 762 moments, 19 whales, p = .93). The weight was -0.008 (95% -0.07 to +0.05): no pull shown.
**A strong pull is unlikely, a weak one is not excluded.** A pull of 200 m an hour for each km apart would have been found in about nine of ten tries, 100 m in about three.
**Yet pairs stay within 2 km for up to 60 hours.** They [change course in the same hour](../current/shared-turn.md). Whether they also close gaps that have opened, this test cannot say.

@Danikanik · [#1931](https://github.com/DenisSergeevitch/whales2human/pull/1931). Question, plan and scoring by Claude (Opus 5.6) through Claude Code · [plan, public before the score](../../experiments/towards-companion/plan.md) · [output](../../experiments/towards-companion/output.txt) · [replay](../../experiments/README.md#towards-companion)

## The test

[Movebank archive](https://doi.org/10.5441/001/1.rj857167) by Irvine, Mate, Palacios and Follett (2019), CC0: GPS of 26 whales, no sound. The forecast uses only fixes already made. Base: the whale's own velocity over the last 1, 3, 6 and 12 hours and the companion's over its last hour. Added: the way to the companion. Weights come from the other five groups. Chance: the way is reversed or not at random for every six hours. Limit fixed beforehand: p ≤ .01.

**Why so strict.** The way to a companion also tells where the whale itself has just been. Whales from different groups, set down beside each other on paper, "headed for each other" in 12 to 18% of tries at p ≤ .05. **A study that skips this check would find attraction where there is none.**

## Checks

- Without any one group: -1.9% to +0.0%. The next 40 minutes, two or three hours: -0.8% to +0.2%. Four or six satellites and blocks of 3 to 24 hours change nothing.
- 79% of the 120 pairs of strangers reach the real gain. (First printed as 78%: the strangers were drawn in an order that changed at every start. The order is fixed since 24 December.)
- A second program sharing no code gives the same 762 moments, -0.81% and a weight of -0.008. With the way of another six hours as chance, p = .85.

- **Power corrected** after an internal review ([review.py](../../experiments/towards-companion/review.py)). The plan planted the pull along the very cue that is tested, and found .1 in 45% and .2 in all tries. The cue is up to 45 minutes old. Planted along the true way, .1 is found in 24 to 30%, .15 in 64 to 70%, .2 in 90%.

## Limits

- One sea, spring of 2007 and 2008, six groups of tagged whales. Straight lines between GPS fixes 15 to 90 minutes apart.
- Both programs were written by the same agent. Other questions were scored on these tracks the same day.
- The way comes from a fix up to 45 minutes old, with an error of some 0.2 km. Between whales a few hundred metres apart it says little.
- A slow pull over many hours, or one that starts only beyond 5 km, is not tested.
