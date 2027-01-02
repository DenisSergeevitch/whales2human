# Checks prompted by the first score

27 December 2026 · @dshvedov · after the [planned test](plan.md)

The 10° step lost on 204 graded minutes in six groups. Context loss
was .364931 and Recent .371323. Even the best common step saved
zero. Straight did better than either (.327760). Yet the separate
pair 241 went the other way (.310045 to .300715 on 26 minutes).
So did the 114 main rows whose last turn did not
share the sign of the proposed step. The original
decision stands. These are checks on the same scores with the answers
known. There is no new forecast or reservation.

1. Could a different constant strength **in each deployment group**
   reach the planned 1%? Apply the same analytic ceiling separately
   to each main group and average the six maxima in loss units.
   Divide by the original mean Context loss. This even lets the
   strength depend on the held-out answers.
2. Is the apparent gain on 241 spread out over the recording?
   Remove each distinct issue time once, both directions if present,
   with fits frozen. Show the range of gains. Count distinct times
   and report the full span. Compare the printed onset symbols with
   the 241 event clocks as a second check on the plot axes.
3. For the no-turn diagnostic the sign was taken before applying
   the angle gate. Repeat keeping every row outside the gate, since
   it has no actual step. For both readings report counts, wins
   by group and the range omitting each group from scoring. Also
   give the score excluding turns already in the proposed direction
   **before the start** of the selected buzzes (the two full minutes
   specified in the plan, requiring a measured turn). These subsets
   depend on a fitted prediction and need not retain class balance.

One agent separately reconstructed every main forecast and another
read the two plots. All 204 main keys and classes, and the 26 plot
keys and classes, matched. No field outcome was held back for
these checks. No change to the original gates or decision.

## Results

The maximum gain in loss units for 182, 186, 199, 244/245, 255 and
259 respectively was 0, 0, 0, .00000747, 0 and .01329592. Their
mean .00221723 saves **0.608%**. The formula uses C(cos d − 1) +
S sin d from the plan, with each group's own denominator and
d in [0, π/9]. For the common step C = .24375789 and S = −.01548320.
Both terms are negative for every positive d in the interval.

There were 20 distinct issue times on 241, 13:58:46.2 to 15:05:46.2
UTC on 29 August. Omitting one time gave gains between .00374 and
.01562. These forecasts can share the same dive. The independent
plot reader had already checked the blue onset symbols when we added
this check. Repeating it on pages 184 and 197 matched all 16 and 25
starts in order within 13 ms. Take the horizontal centre of each blue
fill in the depth panel as in [T-2964](https://github.com/DenisSergeevitch/whales2human/pull/2964),
with the panel and clock from [plot.md](plot.md). A common source for
the symbols and event table would give just this agreement.

| Keep opposite or zero signed turns | Recent / all | Straight | Own | Context | Recent | Always | Groups helped | Gain omitting one group |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Last turn, sign before gate | 63 / 114 | .3022 | .3456 | .3501 | .3460 | .3443 | 3 | −.00136 to .00936 |
| Also keep all outside gate | 75 / 133 | .3030 | .3438 | .3540 | .3500 | .3483 | 3 | −.00155 to .00853 |
| Turn before buzz start | 66 / 108 | .3283 | .3417 | .3786 | .3889 | .3848 | 2 | −.01743 to −.00388 |

For all three use the sign from Context toward A's last heading.
The first subset saves 1.17% against Context, but loses to Own,
Always and Straight. In group 255 it leaves only three recent rows
and no older row.

## Checking the wearing intervals

Added 27 December after the above results, before the following
refits. [S95T](../../SOURCES.md#s95t-norway-deployment-clocks)
Table 1 reports a rounded 13.1 h with both sound and motion for
199c. Applied continuously from 16:57:12 minus the known two-hour
offset, that reaches 04:03:12 the next day on the archive clock.
One selection with 199c as A, event 3301 at the 04:16:47.2 issue,
is later. It has a timed mark and measured motion. Section 2.2 says
the sensors could keep recording after the audio stopped. Repeat
the fit removing that issue.

Group 259 is the largest and the only one with a gain.
[S164F](../../SOURCES.md#s164f-double-deployments) Table 3.8 prints
a release at 08:57 for 259b on its attachment date, before tag-on
at 10:28:45. Moving the release to the next day would give about
22.47 h, still short of the printed 23.54 h. Table 3.4 continues
on the next date. The last listed BUZZ start on 259b (event 53,560)
also falls on 17 September at 08:48 UTC. We cannot assign an exact
release from this.
Use the archive clock as planned. To check dependence on this
and every other group, repeat the full fitting loop after removing
each group in turn. The original omissions held the forecasts fixed.
The no-199 refit was in the original plan.

Removing event 3301's issue left 203 grades. Loss went from
.367305 to .373442, a cost of 1.67%. Removing 259 left 142 grades
and a cost of 1.66%. Every refit still lost.

On rechecking the file, event 3301 starts at elapsed second 47,916
(13.31 h). Even after accounting for the two-hour offset, the last
BUZZ ends on 199a, b and c are about 18.02, 13.77 and 13.39 h from
the respective origins. The article gives 17.7, 13.6 and 13.1 h.
These sources disagree beyond rounding. We cannot independently
verify that late mark. The no-199 fit avoids the entire issue.

| Omit before fitting | Cases | Context | Recent | Cost |
| --- | ---: | ---: | ---: | ---: |
| 182 | 160 | .359271 | .363773 | 1.25% |
| 186 | 184 | .444518 | .448127 | 0.81% |
| 199 | 178 | .375094 | .380624 | 1.47% |
| 244/245 | 161 | .420803 | .423604 | 0.67% |
| 255 | 195 | .319760 | .327280 | 2.35% |
| 259 | 142 | .333875 | .339404 | 1.66% |

## Rechecking the strongest baseline

27 December 2026 · after seeing [@abarsegov's check](https://github.com/DenisSergeevitch/whales2human/pull/3943#issuecomment-8121065880)
on our first result. Their [plan](https://github.com/abarsegov/whales2human/blob/f36c1612b327476bc0dec902464311de91cae678/experiments/buzz-straight-plan.md)
and [report](https://github.com/abarsegov/whales2human/blob/11b07d123a7c28404526f7a4795e886415c66640/experiments/buzz-straight.md)
ask whether a weak fitted forecast hid a useful turn. Holding course
won on the same six groups, so this is a useful rival explanation.

Reproduce the reported 2.83% cost independently. Keep the 204
graded main rows from [the first result](https://github.com/dshvedov/whales2human/commit/7c8cb7dd34296d443064789aa583bd6b1bfaf774).
Measure the 20°–160° separation and the shorter turn from B's last
heading to A's last heading. Step 10° from B's last heading on
recent, older or either as before. Use the same loss, group weights
and common-step ceiling. Check the two A clock shifts (±15 s) with
rebuilt windows. Exclude 241 throughout this reproduction. A match
checks the calculation on reused data. Leave the primary decision
unchanged and flag any disagreement.

**Matched.** [checks.py](checks.py) reads the same deployments and
computes this comparison without fitting. A separate local recount
from the second implementation of the eligibility rules agreed.
The 92 recent and 59 older adjustments gave the following losses.

| A clock | Graded | Hold course | Recent | Older | Either | Recent cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Archive | 204 | .327760 | .337049 | .325332 | .334621 | 2.83% |
| −15 s | 205 | .319339 | .329929 | .319812 | .330402 | 3.32% |
| +15 s | 208 | .363865 | .366445 | .359616 | .362197 | 0.71% |

On the archive clock C = .297603059 and S = −.027454421.
Every fixed step toward A above 0° through 20° therefore lost
on this gate too. This ceiling applies to the unshifted cases.
The mean absolute miss rose from 39.11° to 40.17°. The earlier
window gave a small advantage over holding course on the archive
clock. It predicted no improvement on the −15 s clock.
