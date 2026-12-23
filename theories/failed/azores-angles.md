# T01 · Nearby codas did not predict a longer break between dives

A whale might stay shallow to socialize. On four dates in the
Azores in 2010, raising the chance of a long break after another
whale's clicks **made forecasts worse on every date** when we
limited the cue to earlier plot columns. The whale stayed above
500 m through the deadline after 2 of 28 such marks and 5 of 33
other opportunities. A missing mark cannot establish silence.

[Plan and changes](../../experiments/azores-angles-plan.md) ·
[Replay](../../experiments/README.md#azores-dive-breaks) ·
[Question](../current/dive-intention.md) ·
[Oliveira et al., S365O](../../SOURCES.md#s365o-azores-arrival-angles)

## A clock check before scoring

The two figures on p. 2863 show different time scales. Figure 1
distinguishes the tag wearer's own codas (orange) from those
attributed to other animals (crosses) using arrival angles at two
hydrophones. Figure 2 plots depth and the wearer's own codas.
The team's attribution can draw on later usual clicks as reference.
A cross could represent any nearby whale. An echo or a change in
tag angle could confuse attribution. Neither a particular sender
nor the recipient's perception can be established here.

Use orange marks alone to join the plots. Take the horizontal
center of each cluster, allow 10 minutes and match in order without
replacement. Use the printed axes first, then the fivefold conversion
suggested before extraction by Table I and the plotted extent.
Keep the left origins fixed. No offset fitted against depth.

| Tag | Fig 1 / Fig 2 groups | Printed units | Fig 1 × 5 | × 5 shifted −30 / +30 min |
| --- | ---: | ---: | ---: | ---: |
| 211b | 8 / 8 | 2 | 8 | 0 / 0 |
| 222a | 6 / 6 | 2 | 6 | 1 / 1 |
| 222b | 12 / 12 | 2 | 10 | 1 / 1 |
| 226a | 5 / 9 | 1 | 5 | 0 / 0 |
| 228a | 8 / 7 | 1 | 7 | 1 / 1 |
| Total | 39 / 42 | 8 | 36 | 3 / 3 |

The conversion passed on all tags. This is an inferred relation
between printed scales. The largest paired discrepancy was 9.52
minutes. Marks overlap and each cluster can include several codas.
These images are unsuitable for timing a short exchange.

## A decision after returning from depth

Use the median vertical ink position in each depth column.
After at least ten columns at ≥500 m take the final deep column
as reference. At column +13 (about 15 min later), the whale must
have stayed above 500 m and be shallower than 300 m. Predict no
return to ≥500 m by column +26, about 15 min ahead. This can
include dives shallower than 500 m. Of 72 deep runs, two were
short, three lacked an observed crossing, five lacked coverage
and one was already ≥300 m at issue. The remaining 61 decisions
included 12, 6, 9, 15 and 19 from the five tags respectively.

Motion starts at .20, or .10 at depth ≥100 m. Add .15 if the
previous deep phase lasted at least 40 min. Shared adds .15 for
a visible wearer coda 6–36 min before issue. Add .20 for another
whale's coda in the same interval. No fitted parameters. Score
mean squared probability error within each date and average the
four dates equally. Keep both August 10 tags together. No new
holdout once these plots have been read. Different data from
[the Dominica test](../current/dive-intention.md) and
[the 2020 Azores test](azores-turn.md).

## Why the first score needs a correction

The planned midpoint method found 1/12 delays after a cue and
6/49 otherwise. Motion .095507, Shared .114266, updated .136503,
always add .20 to Shared .194275. Only August 16 improved,
by .001053. Rotating flags within tags had mean .132651 and a
lower tail of .719 including the observed score. Changing the
deadline to about 25 or 35 min after the reference also lost
(.157600 → .166503 and .105288 → .128184). Dropping tiny dark
clusters removed one cue, giving .135451. A visual reading with
a ten-minute guard gave .104717 → .116331 on 61 trials.

**The first method can include future ink.** For example 222b
columns 438–491 span about 80 min. Their midpoint depends on marks
later than some decisions. The method also picked up frame ticks.
Preserve that initial result as a check of the plots only.

For the follow-up, require at least ten dark pixels in any seven
consecutive columns wholly inside the earlier interval, nine
pixels inside the frame. Use the same rule with orange pixels for
B. No later columns enter these two indicators. The printed marks
have width. The end of an actual coda is still uncertain.

| Date | Delay after cue | Other delay | Motion | Shared | With cue | Always add |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Jul 30 | 1/6 | 0/6 | .09000 | .12438 | .17604 | .22938 |
| Aug 10 | 0/12 | 1/3 | .07950 | .13400 | .26467 | .26733 |
| Aug 14 | 0/5 | 1/10 | .06200 | .08000 | .12400 | .16533 |
| Aug 16 | 1/5 | 3/14 | .15053 | .16908 | .18803 | .19961 |
| Equal dates | | | .09551 | .12686 | .18818 | .21541 |

At 222b column 165 the trace was near zero at issue. Both types
of marks raised .20 to .55. Six columns later the trace was
already at about 597 m. At 228a column 990, a cue without a
wearer mark raised .20 to .40 and the animal stayed shallow.

The error increase was .0382–.0754 leaving one date out. Over
999 rotations in tag order the average was .175390, lower tail
.955 with the observed case included. Rotations wrap gaps and
can move calls between dive phases. Repeated dives and common
conditions limit independence. There are only seven delayed returns.

## Could a smaller increase work?

For fixed cases with cue flag F, outcome Y and Shared forecast S,
the saving for an increment k before clipping is
`2k mean[F(Y−S)] − k² mean[F]`. Weight dates equally.
The two means are −.105888 and .474123. **Every positive increase
up to the probability ceiling loses.** A post hoc .10 decrease
scores .110427 vs .112589 for decreasing every forecast. Both
lose to always predicting no delay (.106798) and to Motion.
The high Shared forecasts make a downward correction attractive
even without a cue.

| Check on earlier columns | Cases | Cued | Shared | With cue |
| --- | ---: | ---: | ---: | ---: |
| Shallower than 100 m | 31 | 18 | .22917 | .28764 |
| No deepening over three columns | 12 | 7 | .27438 | .33604 |
| 10 min guard | 61 | 24 | .12549 | .17614 |
| 15 min guard | 61 | 13 | .11477 | .14014 |
| Incoming times −5 min | 61 | 29 | .12686 | .17850 |
| Incoming times +5 min | 61 | 25 | .12686 | .17790 |
| Shallowest ink per column | 64 | 27 | .18779 | .20987 |
| Deepest ink per column | 9 | 5 | .48563 | .48396 |
| Exclude black ink and widen right margin | 60 | 27 | .11514 | .18400 |

The deepest-ink alternative keeps very few issues and favors
raising **all** predictions (.32063). The plot can mix symbols
and ticks with the depth line. In particular the late 211b case
at column 772 includes tick ink near 500 m in the last two
outcome columns. Filtering near-black pixels alone kept all
scores. A ten-pixel right margin removes that apparent success.
The cue residual mean then falls to −.125869.

A second image reader, dynamic programming for the clock and a
backward search from candidate issue columns reproduced the original
clock counts and all 61 decisions including outcomes. The later
stress tests reuse these images. Retire this adjustment. A fresh
test needs raw time-stamped arrivals on a calibrated depth clock
and repeated surfacings with comparable movement and own calling.
