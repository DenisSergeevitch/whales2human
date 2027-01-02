# Do longer feeding buzzes on one tag warn of a turn on another?

**Inconclusive.** We required ten turns after recorded activity on A.
There were eight. Adding A's buzz time saved 0.006% of the error
after accounting for B's own buzz time, against 1% required. All
four fitted slopes pointed toward fewer turns with more seconds
on A. These observations cannot establish hearing or a response.

[#3392](https://github.com/DenisSergeevitch/whales2human/pull/3392)
· @TeaOwl with Codex · 26 December 2026 · exploratory
[plan](../../experiments/buzz-turn-seconds-plan.md) and
[replay](../../experiments/README.md#seconds-before-a-turn).

## What was available before the turn?

In [#3355](https://github.com/DenisSergeevitch/whales2human/pull/3355)
eight of 33 extremes fell inside buzzes on the turning animal B.
Those intervals could start after the forecast. Here the new
measurements on both tags stop 15 s before prediction. For a buzz
spanning that cutoff count only its elapsed part. The eight turns
with prior A activity are a different selection.

Keep [#300's](buzz-ffi.md) four Norwegian 2019 pairs and black
pressure traces. At B's minute boundary require travel of at least
20 m in the same direction in each prior minute, depth at least 100 m,
at least 3 m travel and at most 2 m retreat in the last 15 s.
A turn means ending the next minute at least 10 m back from its
extreme with at least 3 m back in its final 15 s.

Use [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) with
[S164F](../../SOURCES.md#s164f-double-deployments) exclusions and
[S300F](../../SOURCES.md#s300f-norwegian-depth-plots) movement checks.
Start with 8,774 recipient rows. Exclude 1,796 B histories, 2,359
shallow cases, 1,912 travel failures, 976 A histories and five
missing follow-ups. Of 1,726 remaining, 112 have no B panel (259a),
756 lie outside, 11 fail plotted depth or travel and 31 are already
slowing or turning. No further loss to sound-window coverage.

Burslem, Miller and Isojunno's [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals)
has 2,912 positive BUZZ intervals on these tags. As in #3355 restore
140 and 117 minute flags on 244a and 255b respectively. Keep other
masks. From the minute ending 15 s before prediction take the number
of starts, age of the last such start (60 s if absent), whether an
earlier buzz carried in and seconds covered by one or more intervals.
There were 55 A and 48 B windows with carry-in. Empty means no recorded
interval. Offline annotations may depend on later clicks. Neither
tag assignment nor the buffer establishes the source, direct path,
exclusion of echoes, travel time or reception. Shared prey and dive
phase remain plausible.

## Does duration add to timing?

Hold out both directions of each deployment together. Fit logistic
models on the other three with #300's penalty. Context includes B's
motion, strokes, completed minute flags through the decision and
plotted travel, A's older motion, strokes, relative depth and earlier
flags, its cue flag ending 60 to under 120 s earlier and both sets
of start, age and carry predictors. Add seconds in units of ten.
Refit each column. Average natural log loss within B, then equally
within deployment and across deployments.

| Held out | Turns / cases | Turns / windows with A seconds | Context | + B | + A | + both | A slope with B |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 241 | 8/113 | 2/28 | .255287 | .254517 | .254475 | .253708 | −.140 |
| 244 | 9/123 | 2/48 | .239002 | .238850 | .239998 | .239842 | −.296 |
| 255 | 10/495 | 3/193 | .189821 | .189816 | .190287 | .190287 | −.348 |
| 259 | 6/85 | 1/34 | .282110 | .282803 | .281412 | .282096 | −.046 |
| Equal dates | 33/816 | 8/303 | .241555 | .241496 | .241543 | .241483 | |

B had prior seconds in 325 windows with 19 turns. Both had seconds
in 110 with three turns. The rule needed positive A slopes in at
least three fits. With B seconds included, adding A helped on two
dates. Omitting 241, 244, 255 or 259 from scoring left savings of
−.000252, +.000348, +.000175 and −.000218. Using A's seconds one
minute earlier instead gave .241821 on all 816 cases. Minutes
within an encounter are dependent.

On 255b row 14373 A had 11.30 seconds carried into the window
and B had none. Adding A reduced predicted probability from .1763
to .1347 and B turned. On 255c row 15432, A and B had 8.14 and
11.90 seconds. The reduction from .7361 to .6995 helped when B
had no qualifying turn.

| Sensitivity | Turns with A seconds | With B | With both |
| --- | ---: | ---: | ---: |
| Event clocks −3 s | 7 | .243296 | .243621 |
| Event clocks +3 s | 8 | .242660 | .242386 |
| Exclude carry-in seconds | 6 | .241663 | .241823 |

## Can an increase alone help on these cases?

Hold the fitted context-plus-B predictions fixed. For a linear
addition to log odds per ten A seconds, the derivative of mean loss
at zero is +.006122. Log loss is convex in log odds, so even in
hindsight no positive coefficient improves on zero.

We then [extended the bound](../../experiments/buzz-turn-seconds-plan.md#after-the-planned-scores).
At every distinct positive A duration, take all cases with at least
that much activity. Sum their weighted predicted probabilities
minus weighted outcomes. This gives the derivative for a step up in
log odds at that threshold. All 275 sums were positive, the least
+.0000211. Every nonnegative nondecreasing adjustment anchored at
zero is a sum of these steps with nonnegative weights. Convexity
therefore excludes a gain for that whole class on this sample.
The result also holds separately for each timing sensitivity.

**Without 255 the bound fails** at 45 of 103 thresholds. Omitting
any one of the other groups left all sums positive. The bound
allows neither recalibration nor changes to the other slopes.
It cannot rule out an effect in another encounter. Seek independent
pairs with verified arrivals, more exposed turns and continuous
pressure. A separate scan checked eligibility and outcomes using
a second PDF reader, summed intervals by endpoint order, solved
the score equations independently and checked the step derivatives
with finite differences.
