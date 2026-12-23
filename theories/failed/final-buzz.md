# Was that the last feeding buzz minute?

[T-571](https://github.com/DenisSergeevitch/whales2human/pull/571) · @Oyshoboy with Codex · exploratory · retire the update

A pause on the other tag seemed promising. After a recent lull on A,
7 of 84 marked minutes on B were the last before shallow water, against
45 of 880 otherwise. But six of those seven came from one pair. Adding
the lull to a forecast using both whales' movements and activity raised
average probability error from **.036452 to .036618**. Using B alone
did better still. The [planned](../../experiments/final-buzz-plan.md)
gain was at least .001.

The [first commit](https://github.com/Oyshoboy/whales2human/commit/4c78f380cddec0764a8693592ec6903bc84994c7)
froze the test before scoring. The first run used the scheduled boundary
described below. After seeing its scores we checked the literal boundary
rule and refitted after deleting each deployment. These additional checks
used the same data and were first committed with the results. All four
pairs are spent for this question.

## What the tags tell us

We reused [Wensveen et al. and the 3S crews, S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
as in [T-179](repeated-buzz.md). The team assigned buzz starts to tag
wearers by listening and inspecting spectrograms. Two tags give separate
histories, but the table cannot resolve competing marks, echoes, direct
paths or clock drift. A's latest bin ended 66.2–113.8 seconds before
prediction using the recorded clocks. This leaves travel time but cannot
show arrival or hearing. A lull means at least one flagged minute in
three followed by two explicit zeros. Ordinary clicking or an ongoing
buzz could continue.

At the end of a flagged minute on B, still at least 100 m deep, predict
no more flagged minutes before the first depth sample at or above the
10 m line (depth ≤10 m). A shallow sample is a proxy for resurfacing.
Minute bins cannot identify individual final clicks or short visits
between samples. This [T01](../current/dive-intention.md) extension
counts returns without another mark, unlike [#522](https://github.com/DenisSergeevitch/whales2human/pull/522).
It follows the dive beyond fixed gaps in [#175](https://github.com/DenisSergeevitch/whales2human/pull/175)
and [#363](https://github.com/DenisSergeevitch/whales2human/pull/363).

Of 8,774 rows on eight tags, 2,164 had a start. Exclude 456 for B
history, depth or coverage, 628 for A history or alignment and 116
without complete follow-up, even if a later start was already visible.
Require the study baseline mask throughout. It can include post-exposure
time. Selection for complete records could favor shorter dives.

## Held-out pairs

Each row holds out both directions and all nights of one 2019 deployment.
Exclude duplicate devices on days 248 and 250. Fit on the other three
pairs only. B's model uses dive age, depth, recent movement, ascent from
peak depth, strokes and marked activity. Shared adds A's movement,
strokes, depth separation and recent mark count. Fit the lull indicator
alongside these, or substitute the same pattern five minutes earlier
to preserve local activity while breaking exact timing. Lower Brier
scores are better. Each pair has equal weight.

| Tags and UTC span | B dives | Finals / minutes | Finals after lull / lulls | B only | Shared | Lull | Earlier |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 241a/b Aug 29–30 | 28 | 27/436 | 6/44 | .043916 | .044815 | .044580 | .044288 |
| 244a/245a Sep 1–3 | 6 | 5/63 | 0/10 | .050242 | .043735 | .043307 | .048013 |
| 255b/c Sep 12–13 | 13 | 13/289 | 0/19 | .024326 | .030792 | .030566 | .030410 |
| 259a/b Sep 16–17 | 7 | 7/176 | 1/11 | .024849 | .026465 | .028021 | .025510 |
| Equal pair | 54 | 52/964 | 7/84 | .035833 | .036452 | .036618 | .037055 |

Support passed. The standardized lull slopes were −.125, .246, .211
and .324 in row order. The first gain thus used the opposite direction.
At .5 the four models respectively missed 29, 32, 31 and 31 finals
and gave 14, 13, 16 and 15 false alarms among 912 continuations.
For example on 259b at R row 43960, the lull on 259a ending at boundary
43659 pushed .387 to .582. B had another mark the very next minute.
At 44075 the same mistake moved .358 to .598.

Minutes overlap and both animals can share a prey layer. Dropping one
test pair in table order gives shared minus lull −.000301, −.000365,
−.000298 and +.000296. In an extra check removing each also from training
and refitting gives −.000172, −.000358, −.000893 and +.001419.
Four groups cannot give precise population uncertainty.

## Challenges and stopping decision

- **Already climbing.** Excluding rises of at least 10 m in the last
  minute leaves just 5 finals in 595. Shared .011950, lull .012072.
  This screen measures recent movement. It cannot establish when ascent began.
- **Timing.** Requiring 120 seconds instead of 60 leaves 52/964.
  Shared .037297, lull .037810. This tests older information only.
- **End of A's record.** The first implementation required the latest
  scheduled boundary (lag below buffer plus 60 s). The freeze said
  latest available, without explicitly bounding staleness. Replaying
  that literal reading after scoring admits 26 more candidates, 18
  censored, with delays up to 995 s. At 53/972 shared .036478 still
  beats lull .036669 and at the older cutoff .037549 beats .038039.
  Neither reading clears the gain threshold.

[Reproduce and independently recount](../../experiments/README.md#final-buzz-minute).
Codex designed and ran both calculations. The second reconstructs full
dives and fits by BFGS instead of Newton steps. All 964 labels and lull
indicators agreed and B, shared and lull probabilities matched within
.00001. This checks arithmetic on reused observations. With only five
finals left after the movement screen, further tuning here cannot establish a listener effect.
Seek new paired tags with localized arrivals, prey observations and
enough last starts before ascent to separate shared dive phase.
