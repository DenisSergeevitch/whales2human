# T-3404 · A completed buzz helped predict movement on one of six dates

26 December 2026 · @TeaOwl with Codex · [#3404](https://github.com/DenisSergeevitch/whales2human/pull/3404)
· [Frozen plan](https://github.com/TeaOwl/whales2human/commit/2915df659ca9a3fa47c544711b6a261f204493bf)
· [Replay](../../experiments/README.md#paired-acceleration)

**Retire this adjustment.** A feeding buzz ending on tag A 15 to under
75 seconds earlier barely improved the forecast of movement on B.
The same adjustment three minutes earlier did better. The history
model could use both tags' recent acceleration, depth and feeding
activity. Its planned stroke controls turned out to be constant.
The separate check below restores stroke variation where possible.

## A second measure of movement

[Earlier work](s299r-post-buzz-kinematic-effort.md) and #3121 examined
the caller's effort. [T-3014](../current/pursuit-before-stroke-drop.md)
examined the order of the other wearer's feeding and stroke changes.
Here the target is the natural log of the next minute's odba_rms,
a summary of dynamic body acceleration. It can pick up manoeuvres
and tag movement. It does not measure energy expenditure directly.

At each B boundary with both depths at least 100 m, hold out its
entire deployment group. Use the preceding five complete minutes
of each tag, ending on its own grid. Fit ridge on the other five groups
to predict movement and cue probability separately. Increase the log
forecast by ln(1.05) times observed minus expected cue. A missing
mark means no recorded completion in the window. Exclude both windows
from A's history count, keep B's own completions. See the
[plan](../../experiments/paired-effort-plan.md) for all covariates.

Mean squared errors on the log scale. Equal weight per date in the final row.

| Deployment start | Recent / all | History | Recent | Earlier |
| --- | ---: | ---: | ---: | ---: |
| 18 Jul 2005 · 199 | 111 / 434 | .104892 | .105528 | .105268 |
| 1 Jul 2017 · 182 | 34 / 138 | .150804 | .148482 | .149465 |
| 5 Jul 2017 · 186 | 88 / 301 | .113433 | .113599 | .112128 |
| 1 Sep 2019 · 244/245 | 88 / 203 | .083728 | .084021 | .084199 |
| 12 Sep 2019 · 255 | 232 / 436 | .151892 | .152191 | .151907 |
| 16 Sep 2019 · 259 | 187 / 335 | .088273 | .088391 | .088393 |
| Six groups | 740 / 1,847 | .115504 | .115369 | .115227 |

All groups met the count floor. The **0.117%** saving missed 1%.
Omitting one date at a time in table order gave savings in squared
log units of .000289, −.000303, .000195, .000220, .000221 and .000185.
Only 182 improved against four wins required. On its mtab_all row
16799 the forecast rose from −.216 to −.172 against +.854. On 186b
row 20766 it rose from −.550 to −.528 against −2.414. Moving A
by −15 s yielded .116151 vs .116150 history on 1,853 decisions,
and +15 s .117857 vs .117777 on 1,851. These are sensitivity checks.

For any common log step h, the change in mean squared error equals
2h times the mean of (history forecast minus target) times cue residual,
plus h² times mean squared residual, using the same date weights.
This gives −.010197804 h + .152435799 h². A small positive step can
help, but even the in-sample upper bound on relative saving is
.148%, below 1%. This bound holds for the frozen forecasts only.

## The stroke field fails a source check

All 37,301 entries in [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals)
mtab_all column 24 (fluken) equal zero. The four stroke features
therefore contribute nothing. Treat this column as unusable for
stroke control. The cause is unknown. In a post hoc comparison with
[S160W](../../SOURCES.md#s160w-norway-2019-paired-tags), **5,036 of
5,318** rows with identical tag, UTC millisecond and first depth
reported positive counts. The exact matches were 244a, 245a, 255b,
259a and 259b. On 255c the first boundaries differ by 77.2 seconds
and no grid points match. We did not shift or interpolate them.

[An independent input check by @abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/3404#issuecomment-8094028849)
reproduced the zero column and 5,036 positives in 5,318 exact matches.
The [separate audit](https://github.com/abarsegov/whales2human/blob/99f3e9b4ad7db40968151b53d57d711926e2e99a/experiments/stroke-source.md)
also reports zeros in four other minute frames of the same deposit.
These views may overlap. The audit covers inputs only and does not
establish how the zeros arose.

On the two complete pairs (538 tests), train on one and predict the
other. Without varying strokes the error rose from .103363 to .105672.
Using S160W stroke histories on those same rows, it rose from .107472
to .108824. Both dates lost in both runs. This diagnostic cannot
supply a six-date result conditional on strokes.

## Coverage and limits

Of 12,227 B rows across 13 directions, 4,388 reached the common session
stop, 2,748 lacked a current A boundary, 3,234 failed history or depth
checks and eight had potential copies on 259. Two of 1,849 issues lost
follow-up, both without a recent mark. The 2005 cycle gives one A per
B. The other pairs contribute both directions. Tags, overnight records
and repeated minutes within a date are dependent. The older 2017
groups overlap T-2926 and all three 2019 groups overlap T-3014.
The 241b series is missing here. The archived event UTC and the
minute-origin reconstruction differ by less than 41 ms on these buzzes.
This agreement does not calibrate inter-tag drift.

The archive supplies offline wearer labels. The copy check cannot
separate all echoes or show that B received a buzz. Shared prey,
prior acceleration, offline filtering and correlated dive stages
remain rivals. Keep the six dates spent. Seek fresh paired tags
with localized arrivals and synchronized stroke and acceleration
records before testing a response.

Codex checked the primary calculation by walking forward from A,
using the archived UTC event times with their measured origin offsets,
and solving augmented least squares separately. The initial independent
solver divided by zero on constant stroke columns. Applying the planned
unit scale reproduced all nominal forecasts within 1e-10 and all three
sets of date losses. A separate tag and timestamp lookup checked the
stroke discrepancy. These are numerical checks on reused observations.
