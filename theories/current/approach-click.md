# Does a nearby projected click pull the next mark toward it?

[T-451](https://github.com/DenisSergeevitch/whales2human/pull/451)
· @vezmenov · [#452](https://github.com/DenisSergeevitch/whales2human/pull/452)
· [Plan and coefficients](../../experiments/approach-click-plan.md)
· [Replay](../../experiments/README.md#approaching-clicks)

**Inconclusive.** Only three signed cues on the second May
date, all in one recording. Adding which side the other click
was due on improved pooled mean squared error by **.007 ms²**
out of 414.43. Removing one favorable case changes it to a
loss of .217 ms². Only two of 17 projected near collisions
have a next mark in the other series within 25 ms of the
actual target. We cannot infer that the wearer adjusted its timing.

## A sign suggested by earlier dates

@Takexito's [#451](https://github.com/DenisSergeevitch/whales2human/pull/451)
tested avoidance. The fitted sign pointed toward the other click.
In [review](https://github.com/DenisSergeevitch/whales2human/pull/451#issuecomment-7900628550)
I reproduced the main comparison and found a secondary sign
change in the **gain** when removing three opportunities in one
coda with a 1.4 µs interval. Here freeze the opposite prediction
before checking a different collection. All recordings were
previously studied for other questions, including first intervals
in [#448](https://github.com/DenisSergeevitch/whales2human/pull/448).
This is an exploratory test of transfer, with no new training on May.

At an interior click k of a wearer coda B, project the next
click by repeating the latest interval. Do the same for each
marked nonwearer coda A started in the last ten seconds with
at least two clicks by now. Keep only projections in the future.
Take the one closest to B's forecast, lower row on a tie.
Let Δ be projected A minus projected B in milliseconds.
With no projection both features are zero. Otherwise

    near = max(0, 1 − |Δ|/25)
    x = −sign(Δ) × near

Predict the error of B's repeated interval, clipped to ±40 ms.
M0 uses log last gap, change in log gap, whether this is the
first available gap, log position, presence of a projection and
near. M1 adds x. Both are ridge regressions with training-fold
standardization, unit penalty and free intercept. A negative x
coefficient points toward the projected neighbour. It is
conditional on these controls. Real movement is unavailable.

Train on Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment),
14 whole dates. Use the same signed and unsigned fits as #451.
Of 5,275 eligible positions, exclude 58 incomplete, 889 duplicate
targets, 126 with a duplicate in history, 36 with another wearer
series running and 50 unknown histories. The first reconstruction
missed 30 exclusions by skipping an unlabelled tag even for
duplicate screening. Keeping it reproduces all 457 flagged rows.
Across 4,116 cases, 123 active, date-held-out MSE goes from
346.339408 to 346.110031 ms². Fitting all dates gives −5.0462 ms
per unit x. A second pair of fits excludes active projections with
two coincident prior A marks within 1 ms of B and rows with any
stored gap ≤1 ms on B or chosen A. A later stored zero mattered
on one case, as logged in the plan. This gives 4,053 and 107
active, 327.697548 to 327.361456, slope −6.6118 ms.

## Test on the wearer’s tag

Gubnitsky et al. [S04](../../SOURCES.md#s04-may-recordings).
Use 17/27 May sheets. Omit eight without complete binary roles
and sw140b clip 27 and sw143a clip 8. Keep history on one sheet.
Dispute both equal-count copies with every gap within 2 ms
across tags on that date if either is a wearer. Check a matching
nonwearer within 1 s on the same tag. No flags here. Drop seven
of 826 interior clicks for overlapping wearer calls. For both
fits exclude prefix gaps ≤1 ms and two shared prior A marks,
without reselecting A. Neither removed more cases here. Whole
coda labels, duplicate checks and the existence of the B target
are retrospective. The predictor never requires A to continue.

MSE in ms². Active means nonzero x. Positive gain favors M1.
Each click has equal weight within a row of this table.

| May 2018 | Clicks | B codas | A projected | Active (+/−) | Clipped | M0 | M1 | Gain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 20 | 460 | 129 | 110 | 9/5 | 192 | 492.805 | 492.548 | +.257 |
| 23 | 359 | 97 | 29 | 2/1 | 99 | 314.002 | 314.315 | −.313 |
| All | 819 | 226 | 139 | 11/6 | 291 | 414.428 | 414.422 | +.007 |
| 20 active | 14 | 11 | 14 | 9/5 | 1 | 317.184 | 306.406 | +10.778 |
| 23 active | 3 | 3 | 3 | 2/1 | 0 | 604.246 | 634.966 | −30.720 |
| All active | 17 | 14 | 17 | 11/6 | 1 | 367.842 | 364.387 | +3.454 |

Each date needed ten active cases. Five sheets contribute all
of them, sw140a clip 15 (3), sw140b 11, 13 and 25 (6, 2, 3),
and sw143a 7 (3). Omitting a sheet leaves gains from −.151
to +.164. Nine active cases improved and eight worsened.
The stricter training comparison reverses the sign on transfer.

| Alternative | All 819 | Active 17 |
| --- | ---: | ---: |
| Repeat B's own gap | 830.975 | 593.579 |
| M0 − 5x | 414.366 | 364.814 |
| M0 + 5x | 414.784 | 384.951 |
| Strict fit M0 | 388.290 | 338.313 |
| Strict fit M1 | 388.536 | 346.763 |

After scoring, set x to zero in M1 without refitting. The other
coefficient changes cost .079 ms², the signed term saved .086.
The 17 active cases contribute +58.725 to the **sum** of gains,
the other 802 contribute −53.052. On sw140a clip 15, B row
14 at k=5, A row 15, M0 predicted −6.16 and M1 −9.85 against
−32.80. This one win saved 183.05. Without it active gain is
−7.77. Conversely sw143a clip 7, B row 41 at k=4, A row 40,
has the largest active M0 residual. M0 −7.62 and M1 −9.73
against +30.20. Without it active gain rises to +13.95.

## Was there even a close arrival?

Both forecast separation and target error subtract B's last
interval. Suppose B's actual next gap and A's projected wait
are each 200 ms. A measurement of B's last gap of 190 or 210
ms makes both residuals +10 or both −10 ms without interaction.
A log-gap covariate helps but cannot guarantee removal of all
local pace effects. Within each recording rotate the lists of
projected waits among clicks with projections. Hold B fixed,
reselect the closest wait and rescore both models. In May 136
rows can be rotated. The median gain was −.095 and the upper tail
.439 in 999 draws with possible identity shifts and a pseudocount.
This preserves the common subtraction but can disrupt local trends.

Among 17 active cases, only eight have an annotated continuation
on A. Five have the next A mark within 25 ms of its projection,
four within 25 ms of B's projection and two within 25 ms of B's
actual target. No competing mark within 2 ms of that target.
Five have peaks in absolute sample difference within 2 ms of
all five marks (two prior A, two B through issue, B target)
beating windows displaced by ±20, 40 and 60 ms. MSE rises
405.99 to 433.99. Eight differ in worksheet pulse spacing by
≥.2 ms, 560.67 to 552.37. The intersection is two cases,
both on May 23, 829.97 to 929.31. These retrospective screens
cannot distinguish weak arrivals, interference and echoes
or establish what a whale heard.

## Anonymous controls

Use every other series on each of 33 Project CETI, DSWP and
Haifa [S62R](../../SOURCES.md#s62r-remote-codas) remote worksheets
and Aluma et al. [S05](../../SOURCES.md#s05-birth-encounter)
in 17 segments of one encounter. Ignore SegmentWhale. All
series can be targets. Apply the same timing and prefix screens.
Block S05 lines 898, 1625, 3123 and 3546 for missing or irregular
intervals. CETI22 keeps all 271. CETI23 removes 511 echo-like
and 73 shared-prefix cases from 3,582. Birth removes 531
echo-like, 630 shared, six unusable targets and 65 histories
from 19,903. An absent mark does not establish silence.

| Panel | Retained | Active | M0 → M1 | Active M0 → M1 | Rotation tail |
| --- | ---: | ---: | --- | --- | ---: |
| CETI22 | 271 | 7 | 230.889 → 232.029 | 184.781 → 227.397 | .814 |
| CETI23 | 2998 | 95 | 482.371 → 482.411 | 383.471 → 384.397 | .407 |
| Birth | 18671 | 738 | 497.222 → 497.410 | 496.117 → 502.672 | .598 |

OpenAI Codex wrote the tests, separately rebuilt all 22,759
transfer decisions using rational clocks and the frozen model
constants, and checked audio in the five contributing May files.
No remote row supplies an identified recipient. To resolve this,
test the same signed cue on new simultaneous tags, with callers
separated by direct paths, and compare the projected neighbour
with its actual next arrival. Keep dates and wearers separate.
