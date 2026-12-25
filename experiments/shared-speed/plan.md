# Do fewer strokes after shared clicks mean slower travel?

25 December 2026 · @alexalexalex333000-ctrl with Codex · exploratory audit

[Closest #2885](https://github.com/DenisSergeevitch/whales2human/pull/2885)
found a larger fall in stroke count than at other breaks on the same
sw19_241a/b pair as [#2612](../../theories/failed/shared-effort.md)
and [#2648](../click-imprint/paths.md). Slowing should lower a separate
speed estimate after the train more than after comparable histories on
the same continuous trace. A whale could instead glide at similar speed.

## What could this study detect?

This checks whether a fixed forecast of slowing applies to the actual
minute of the stroke result. One spent deployment off Norway including
29 and 30 August 2019, all tags and annotations together. No training
or reserve. Omitting it leaves zero. We cannot estimate power for a
listener response or interpret a miss as exclusion of one. Use 0.10 m/s,
equivalent to 6 m of travel in one minute, as a simple operational
forecast step. Require half that step in the mean matched contrast.
No biological threshold or progress claim. Seen #2612 and #2885 stroke
outcomes, other timing and dive studies including #1372, #300 and
#1338, #2648's local speed bounds around trains 30–31, plot layout,
time coverage and spacing (up to 11.41 s). No event speed scores yet.

## Inputs and selection

Keep originals private. Check SHA-256 before scoring. The S429C and
S160W rules below follow [#2612](../shared-effort/plan.md).

| View | Release and coverage | Group |
| --- | --- | --- |
| [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) clall.txt | 266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2, both lists, whole deployment | 241 |
| [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) Supplementary_data.Rdata | aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8, mtab pressure and stroke minutes on both tags | 241 |
| [S300F](../../SOURCES.md#s300f-norwegian-depth-plots) Appendix B | 2cfbbfaf3ab2542139d7bcd93977c110463ae1442be606290e8c674a20178c19, pp. 182 and 195, only within plotted lines | 241 |

Sort unique finite S429C times with finite z per tag. Put b on a by
adding 4230 s, then both on UTC by adding 30765.4 s from 29 August
midnight ([#505](../../theories/current/pressure-time.md)). Require
four consecutive a gaps >0.2 s, b start in [a−3,a+3) and each gap
difference <0.002 s absolute. Pool all five pairs of each success.
Sort unique pairs by a then b and append to the last created compatible
train (a step ≤60 s, delay step <0.020 s absolute), else start another.
Keep ≥12 pairs. At the first pair compare each preceding gap with
the median of its next three. Absolute natural log ratio <0.1 on A
and >0.2 on B assigns A provisional maker. Otherwise abstain.

k is B's first minute start ≥10 s after the later twelfth mark.
Use numeric datetime minus 1567036800. Require four consecutive
minute starts ending at k on B, at A's latest start ≤k less than 60 s
old and at B's last complete minute ending strictly before the earlier
first mark. Verify the first twelve pairs and role on the prefix.
Keep earliest k per UTC minute then earliest train in creation order.
Require identical 26 locators to #2612. Recheck matching at b shifts
±60 and ±120 s. [#2612](../../theories/failed/shared-effort.md)
found no fully stable order at ±1 s and ±50 ppm. Keep both orders
and also show nominal A-first. Assume attachment as in [S164F](../../SOURCES.md#s164f-double-deployments).
Two lists do not establish independent detectors, direct arrivals or
the caller. Missed marks, echoes and a third source remain possible.

## Speed and comparison

Follow [#2648's axes](../click-imprint/paths-plan.md). PyMuPDF 1.26.4
get_cdrawings zero-based blue paths 165–195 on page 182 for a and
173–194 on 195 for b, inclusive. Use the first vertex and successive
endpoints. Grey grid RGB components strictly between .86 and .88.
First to last of 18 verticals starting at y strictly between 380
and 410 with height >120 give 11 to 28 h UTC relative to 29 August.
Top to bottom of four horizontals longer than 240 at y in [139,213]
give 3 to 0 m/s. Linear axes. Integrate the polyline exactly over
each window and divide by duration. No bridging paths, extrapolation
or gaps >12 s. Require a single uninterrupted trace from t−78 to
k+60 where t is the first B mark.

Predict mean speed over [k,k+60] from B's mean over [t−48,t−18],
with and without subtracting 0.10 m/s (floor zero). Earlier mean
uses [t−78,t−48]. Check predictions after removing vertices at or
after t. Let D be target minus forecast baseline and P baseline
minus earlier mean. Compare error gain (absolute error of baseline
less that of lowered forecast), D, P and D−P. Also count stroke
falls at k from the last B minute ending strictly before t−3, as
in #2885. Show D on those falls, never select by them for the forecast.

For each eligible case shift t and k together by integer minutes
±4 through ±20 within the same B path. Require identical coverage.
Drop shifted windows [t−78,k+60] containing any B mark of any
five-pair match. Require B depth at the last start ≤t−18 and one
minute before, for both actual and shifted. Minimize sum of absolute
differences in baseline speed /0.2, P /0.2, depth /100 m and its
one-minute change /20 m. Tie by smaller absolute shift then earlier.
Allow reuse. Record unmatched. This retrospective comparison preserves
local motion approximately and cannot guarantee silence. Rebuild
coverage and matching after ±5 s common shifts of chart times, a stress
test for plot alignment. No clock fitting.

Require ≥10 matched, both roles and ≥4 blocks (split the 26 at
successive k gaps >600 s). Else abstain. Retire this speed forecast
if mean gain ≤0, no greater than shifted gain, or mean D contrast
(real minus shift) >−0.05 m/s. Otherwise require negative D contrast
in each direction, among nominal A-first, with each block removed,
at both chart shifts and after subtracting the P contrast. Missing
or failed guards leave it inconclusive. Report omissions, coverage,
all misses and a second calculation from source. Speed from flow noise
may reflect tag angle, smoothing or noise. A forecast cannot resolve
reaction onset or separate sonar and shared dive conditions.

Run `python -I experiments/shared-speed/run.py CLALL RDATA APPENDIX`.
Publish only derived comparisons and locators.
