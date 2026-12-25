# Matching the caller's speed after fast clicks did no better than shuffled labels

[T-599](https://github.com/DenisSergeevitch/whales2human/pull/599)
· @TeaOwl with Codex · 2026-12-21 · exploratory ·
[plan](../../experiments/pace-adjustment-plan.md)

**The timing test failed.** After five fast clicks we predicted that
the other whale would move vertically at a speed halfway between the
two animals' earlier speeds. Otherwise we kept its own speed. This cut
mean absolute error from 0.08632 to 0.07277 m/s. But moving the fast
labels along each pair's sequence gave 0.07269 m/s on average. One
near-surface call supplied 83% of the improvement over B alone and
its label could never move. On the other fast date every fast link
occurred during a descent by B. Shared descent can explain the gain.

[Review by @siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/599#pullrequestreview-6440231752)
prompted the breakdowns below. [#612](https://github.com/DenisSergeevitch/whales2human/pull/612)
reuses these 97 links, prior speeds, B outcomes and within-direction
rotations, including the March 19 singleton. Its plan disclosed these
scores. Across links, B's gain from always using the midpoint and
the B-minus-A gain D in #612 correlate at r = .772. D includes B's
gain by definition. The two analyses do not constitute replication.

## Which whale moved?

[T01](../current/paired-descent.md) found that fast openings often
accompanied dives already underway. [T-49](../current/convergence.md)
tested whether the depth gap narrowed. Here we score only the potential
recipient B's next speed. We never use the caller A's later movement as
part of that outcome. [#41](https://github.com/DenisSergeevitch/whales2human/pull/41)
addressed variation in one tag's speed.

Use the [paired reader](../../experiments/paired_descent.py) on
[Sharma et al.](../../SOURCES.md#s01-dominica-dialogues) and
[Jacobs et al.](../../SOURCES.md#s06-depth-and-posture). Each recorder
supplies its own arrival times and pressure. At click five on B, use
the four preceding gaps there. Under 500 ms in total is fast.
Measure each whale's earlier signed downward speed over five seconds
ending one second before its first mark. Use the last sample at or
before each time. On B start five 10 Hz samples after the click-five
index and take the depth change over the following 50 samples divided
by five. Each depth is the median over five samples ending there, so
even the first outcome median uses only samples after click five.

The shared state could make A's speed useful throughout a descent.
Compare with carrying B's speed forward and with always using the
midpoint. No fitting. Each date gets one vote, then each link on that
date. On the seven reused development dates 3,030 rows on 13 tags
contained 17,053 marks and 2,697 usable openings. Matching four gaps
within 2 ms gave 283 candidate links. Four lacked an anchor and six
fell outside the most populated one-second offset bin. Of 273 unique
links, 45 credited both wearers, 114 neither and 17 had competing
marks. The other 97 agreed on tempo and had coverage in both tests.

## Errors and leverage

Mean absolute error in m/s. The last column counts improvements over
carrying B's speed forward among fast openings. Slow predictions stay
unchanged under the conditional rule. Fast only and Slow only give
equal weight to dates containing that tempo, two and three respectively.

| Date | Links | Fast | B alone | Always midpoint | Midpoint if fast | Fast wins |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 21 | 0 | .03672 | .03937 | .03672 | 0 |
| 2015-03-19 | 4 | 1 | .13360 | .18003 | .09971 | 1 |
| 2015-03-31 | 72 | 24 | .08864 | .07155 | .08186 | 18 |
| All dates | 97 | 25 | .08632 | .09699 | .07277 | 19 |
| Fast only | 25 | 25 | .23206 | .15412 | .15412 | 19 |
| Slow only | 72 | 0 | .05974 | .09117 | .05974 | 0 |

The rule cleared the planned .01 m/s margin over both controls on
average and helped against B alone on both fast dates. On March 31,
however, using both whales' speeds regardless of tempo did better.
Deleting dates in table order leaves savings against B of .02033,
.00339 and .01694. Against always using the midpoint these become
.03501, −.00383 and .04148.

### How weighting changes the ranking

Giving each link equal weight reverses the order of the two midpoint
rules. March 19's three slow links alone contribute +.02677 m/s of the
conditional rule's .02422 equal-date advantage over always using the
midpoint. The other dates partly offset that saving. The equal-date
score remains the planned comparison.

| Per link | B alone | Always midpoint | Midpoint if fast |
| --- | ---: | ---: | ---: |
| All 97 | .07926 | .06906 | .07282 |
| Fast 25 | .09518 | .07022 | .07022 |
| Slow 72 | .07373 | .06865 | .07373 |

### March 31 by B's earlier downward speed

Savings are B-alone error minus always-midpoint error, in m/s.
Intervals include the lower bound and exclude the upper bound.
Wins count links with a strictly smaller midpoint error.

| Prior speed (m/s) | Tempo | Links | Mean saving | Wins |
| --- | --- | ---: | ---: | ---: |
| Below −.3 | Slow | 12 | −.01550 | 3 |
| −.3 to .3 | Slow | 30 | +.02378 | 19 |
| .3 to .9 | Slow | 2 | +.06079 | 2 |
| At least .9 | Slow | 4 | +.02328 | 2 |
| At least .9 | Fast | 24 | +.02035 | 18 |

The midpoint also helped slow openings during descent. Only the
ascending group lost on average. The [planned speed check](../../experiments/pace-adjustment-check.md)
uses the midpoint when B is descending at least .9 m/s, regardless
of clicks. It scored .083629 across dates and .08057 on March 31
against .08864 from B alone. The four slow links in the fastest
descent band give little leverage to separate tempo from motion.

### Which targets overlap?

For each B tag, compare successive starts, then greedily retain
the earliest interval that clears the last retained end. With f
the fifth-click sample, the original endpoints f+5 through f+55
allow touching. Forty-one overlap their predecessor. The 68 retained
(20 fast) score .11770, .09833 and .09295 in table order, a .00539
margin over always using the midpoint. Including the first median's
support from f+1 and allowing touching gives 50 overlaps, 64 retained
(18 fast) and a .00365 margin. Prohibiting even one shared target
sample gives 53 overlaps, 63 retained (17 fast) and a .00345 margin.
Earlier speed histories can still overlap.

The six fast losses were S01 rows 2477/2189, 2103/2389, 2111/2397,
2113/2399, 2115/2400 and 2307/2604 (A/B). At 2477/2189, A and B
were descending at 1.152 and 1.116 m/s. B slowed to 1.100. Following
A increased absolute error from .0162 to .0341 m/s. Moving all
measurement windows 15 s earlier with labels unchanged gave .08823
for B alone, .08904 always and .09937 conditional. There was no
corresponding average improvement then.

## Can the particular placement of fast calls explain the gain?

Rotate fast labels by all nonzero offsets in time order within each
caller-recipient direction. A singleton stays fixed. On March 19 the
only fast call was also the only call in its direction. Only March 31
had movable labels, 24 fast among 72. The mean rotated error .072688
beat the actual .072765. This fails the planned requirement to beat
the rotation mean. Preserving B's prior descent state (at least .9 m/s
or below) left just 13 movable positions including nine fast, all
090b to 090a. That mean was .072985, only .00022 worse than observed.
The two-fast-date requirement was met by one fast link on March 19
and 24 on March 31. Only March 31 tests timing through rotation.

[Additional checks after scoring](../../experiments/pace-adjustment-check.md)
enumerated combinations of shifts across mixed groups. Respectively
392/696 and 5/12 shifts did at least as well. These are descriptive
counts. Timing shifts can break shared movement patterns and the
24 fast March 31 forecasts cluster in four descents in the parent
analysis. The 97 targets cannot serve as independent trials.

Even with hindsight, allowing any common fraction of the speed
difference from zero to one after fast calls gave at most **.000675 m/s**
over the corresponding rotation mean (.000607 preserving descent).
Both maxima occurred at one. Absolute errors and differences of their
averages are piecewise linear. Checking both endpoints and every
fraction where any row's prediction equals its target covers the whole
interval. Against B alone the best conditional saving was .02406 at
one, while the best unconditional fraction was zero. This bound applies
only to this family and these rotations.

## The shallow case

At 1350/1501 on March 19, B was rising at .447 m/s, A at .176.
B subsequently rose at .066. The midpoint cut error from .381 to
.245 m/s. But at click five B was just 1.014 m deep. Holding that
depth through the half-second delay and limiting forecast rises to
the surface capped both predictions at .203 m/s upward. Both errors
became .137. At its original weight of 1/12 this link supplies
.011295 of the .013556 m/s saving over B alone (83.3%). Setting
its gain to zero without reweighting leaves .002261, below .01.
Applying the cap throughout gives B alone .06522, midpoint if fast
.06296 and always midpoint .08737 m/s.
Pressure offsets and motion in the delay make this a sensitivity check.

Role 1 is a provisional wearer credit. The matching bin uses whole
recordings. Echoes, timing errors and disputed credits remain possible
([T-297](../current/pair-range.md)). The one-second margin cannot
establish propagation time or hearing. Missing marks cannot prove
silence. Seek separate encounters with both tempos in the same
direction and movement state, independent caller positions and room
to keep moving at the earlier speed.

[Replay](../../experiments/README.md#t-599-vertical-speed-matching).
Codex independently matched openings by a four-dimensional gap search,
read pressure medians directly, enumerated rotations and checked the
optimal fractions by weighted medians on the same records.
