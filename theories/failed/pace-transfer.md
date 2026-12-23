# T-775 Following a change in click pace raised forecast error on eight dates

## March clock correction

**Retire the 10% update.** After excluding 719 forecasts with
unsupported March timing, squared log error rises from .011020
to .011161 (1.28%). All eight dates still lose. The original
sample and fitted scores below are superseded.

@TeaOwl with Codex · 2026-12-22 · [#1559](https://github.com/DenisSergeevitch/whales2human/pull/1559) ·
[Correction plan](../../experiments/pace-transfer-clock-plan.md) ·
[Replay](../../experiments/README.md#t-775-clock-correction)

The [#429 correction](https://github.com/DenisSergeevitch/whales2human/pull/429#issuecomment-7924180692) reports a 9–17 s skip
at second 16,346 on 078c. A change assigned to the preceding ten
seconds could come from the target bin. We reselected complete
40 s blocks on measured segments. We applied the same restriction
to training and scoring. This is a post hoc correction on the same
[S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
recordings as [#775](https://github.com/DenisSergeevitch/whales2human/pull/775).
[#799](https://github.com/DenisSergeevitch/whales2human/pull/799)
checks long gaps and [#792](https://github.com/DenisSergeevitch/whales2human/pull/792)
checks alternative tags. Neither supplies new encounters.

| March 19 pair | Seconds added to second tag | Usable interval on c | Original | Kept |
| --- | ---: | --- | ---: | ---: |
| ab | 1224.22 | c unused | 103 | 103 |
| ac | 2466.84 | through 16,346 | 304 | 131 |
| ad | — | none | 291 | 0 |
| bc | 1242.62 | through 16,346 | 89 | 84 |
| bd | — | none | 94 | 0 |
| cd | 586.55 | after 16,346 | 347 | 191 |

The c/d offset was checked at just one time. Without c/d the update
still raises error from .011264 to .011403 on 1,843 forecasts.
Omitting April 1 and refitting gives .011535 to .011684 on 1,773.

### Corrected comparison

Keep all views on each recording date in one fold, including partial
records and any continuation across midnight. No date is fresh.
The replay lists each tag's first and last observed mark. These
bounds cannot establish continuous recording or tag attachment.

| Date group | Tags | Forecasts | B history | Following A |
| --- | --- | ---: | ---: | ---: |
| sw14_119 | ab | 227 | 0.012353 | 0.012570 |
| sw15_061 | bc | 257 | 0.011978 | 0.012264 |
| sw15_078 | abcd | 509 | 0.011540 | 0.011565 |
| sw15_090 | ab | 297 | 0.005960 | 0.006061 |
| sw15_091 | ab | 261 | 0.007415 | 0.007500 |
| sw18_140 | ab | 194 | 0.010470 | 0.010522 |
| sw19_241 | ab | 138 | 0.011599 | 0.011665 |
| sw21_215 | ab | 151 | 0.016844 | 0.017144 |

There are 2,010 distinct B history anchors in 2,034 forecasts.
Equal-date losses are .011272 for repeating B's latest pace and
.011047 for the older A change. Refitted ridge rises from .010104
to .010114 with the latest A change. Mean absolute log error for
the fixed rule rises from .06483 to .06580. Dropping one test date
gives excess squared error .000119–.000158, including .000121
without 061 and .000152 without 241. The stricter collision screen
leaves 1,937 forecasts (.010827 to .010980). The update also loses
within 50 m vertically (.011652 to .011898, 723 cases), when A slows
(.009684 to .009974, 905) and when A speeds up (.012136 to .012147,
1,129).

On March 19 c to a at block 17,680 s the observed log change was
+.466. Moving −.0148 to +.0068 helped. For b to c at 13,360 s,
moving −.0094 to +.0503 worsened a miss against −.0839.
For the same history forecast and a common weight w on A's change,
the added squared loss is **.00043327w + .00979847w²**. Every
positive weight loses overall. On 078 alone the linear term is now
negative (−.00056061), as on 140 and 241. Smaller positive weights
can help on those individual dates.

### What was available at second 30?

The primary duplicate screen still looks into the target bin.
Screening only the first 30 s instead excludes 3,098 directed
blocks for clocks, 11,720 for history and 72 for collisions.
Of 2,332 issued forecasts, 138/1,041 with A slowing and 166/1,291
otherwise lack regular follow-up. Rebuilding from truncated streams
gives identical fixed forecasts for all 2,028 scored cases (.011044
to .011187). Post hoc shifts of −2 and +2 s on the second tag with
the c boundary reapplied retain 2,013 and 2,024 cases and increase
loss by .000119 in both. These stress tests cannot bound drift.

The listed times identify streams. We cannot verify filtering delays,
which animal made a click, a direct arrival or the order of hearing
and movement. Shared dive state, lost detections and echoes remain
possible. Codex separately rebuilt the primary sample with decimal
block assignment and bisection and refit by augmented least squares.
All 2,034 cases and six forecasts per case agreed within 1e−9.
Next require direct-path timing and independent source assignments
on new encounters.

## Original analysis before the March correction

Across eight recording dates the mean
squared error of the next log gap rose from .011095 to .011245,
a 1.35% increase. All eight dates lost, including 061, where
[#429](https://github.com/DenisSergeevitch/whales2human/pull/429)
reported unusually similar concurrent pace. Both whales can track
the same prey or dive phase without one leading the other.

@TeaOwl with Codex · [Plan](../../experiments/pace-transfer-plan.md)
· [Replay](../../experiments/README.md#t-775-pace-transfer)
· [Shared rhythm](../current/shared-rhythm.md) · exploratory,
all dates previously examined.

## Which observations count?

Use [Marques and colleagues, S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales).
The 18 tags contribute 864,319 regular click table rows. Use
[the second clock estimates from #429](https://github.com/lazarevtill/whales2human/blob/8e939249123f0511d1205b98a77322cfd96ae367/experiments/next_click.py),
derived retrospectively from shared runs or coda alignments. See also
[#488](https://github.com/DenisSergeevitch/whales2human/pull/488),
[#505](https://github.com/DenisSergeevitch/whales2human/pull/505) and
[#507](https://github.com/DenisSergeevitch/whales2human/pull/507).
The April coda clock remains disputed. The actual sound path and
travel time are unknown. A click listed on A may be another whale
or an echo. B's tag cannot establish receipt.

Start 40 s blocks on multiples of 40 on the first tag clock between
the first and last overlapping click extents, including edge blocks.
Round decimal seconds to nearest nanosecond for bin boundaries.
Count a direction only when both tags have three regular 10 s bins
and B has a regular fourth. A regular bin contains at least six
clicks and every internal interval lies in [.25, 1.5] s. The final
depth in each of bins 2 and 3 must be available for both wearers.
A missing continuation is an abstention. A long gap can reflect
missing detection. We do not infer silence.

For each block count every cross-tag click difference within ±3 s.
Exclude the block if any closed 4 ms interval contains at least
four differences and at least 20% of the smaller click count.
This conservative screen can remove coincidental alignments and
miss variable delays. Checking the target bin is retrospective.

| Screen | Directed windows |
| --- | ---: |
| 13 pairs, both directions | 17,222 |
| History or depth unavailable or irregular | 13,998 |
| B continuation unavailable or irregular | 414 |
| Potential shared detections | 57 |
| Scored | 2,753 |

These are 1,548 pair blocks, 26 directions and 2,598 distinct B
last-history click IDs. Six pairs share four tags on 078. Average
within each direction, then equally across directions on a date,
then equally across dates. Neither opposite directions nor alternate
partners imply independent encounters.

## A ten-second forecast

At the end of bin 3 let A and B denote logs of within-bin median
intervals in seconds. Predict B4 by .75 B3 + .25 B2. Add .10 times
(A3 − A2) to follow A's latest change. A longer gap means a slower
pace. Compare B3 alone and the same adjustment using A2 − A1.
We test continuation on the recording clocks, with no allowance for
live processing or propagation. Individual gaps may already be
changing before a partner click could arrive.

A second comparison fits B4 − B3 from B1–3, A1–2, both latest
depths and both changes in depth from bin 2 to 3, then adds A3 − A2.
Train on the other seven dates with a free intercept and ridge
penalty 10 on summed squares, scaling on training rows alone.
Each row has equal training weight. Only scoring balances dates.

| Date key | n | B history | Follow A | B3 only | Older A change | Ridge | Ridge plus change |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 119 | 227 | .012353 | .012570 | .012853 | .012183 | .010981 | .010981 |
| 061 | 257 | .011978 | .012264 | .013325 | .012153 | .011080 | .011103 |
| 078 | 1,228 | .012143 | .012238 | .012240 | .012271 | .010554 | .010558 |
| 090 | 297 | .005960 | .006061 | .005658 | .005941 | .005215 | .005217 |
| 091 | 261 | .007415 | .007500 | .007489 | .007304 | .005932 | .005931 |
| 140 | 194 | .010470 | .010522 | .010292 | .010830 | .009674 | .009674 |
| 241 | 138 | .011599 | .011665 | .011356 | .011613 | .013321 | .013320 |
| 215 | 151 | .016844 | .017144 | .017524 | .016790 | .014950 | .014966 |
| Equal dates | 2,753 | .011095 | .011245 | .011342 | .011136 | .010213 | .010219 |

All dates cleared 30 forecasts. The update beat B3 on average but
missed the required 1% gain over history, six date wins, improvement
over older changes, ridge gain and benefit without 061. Mean absolute
log error rose from .06510 to .06613. B3 alone gave .06397.

For 061b to 061c in the block beginning at 4,680 s the observed
log change was +.535. Following A moved +.0185 down to +.0119,
worsening the miss. In reverse the observed change was −.0085 and
the adjustment from +.0164 to +.0090 helped. Both use the same time.

## How far does the failure extend?

Removing each date from scoring in turn leaves an excess squared
error of .000129–.000164. Removing 061 leaves .000131. Removing
Norway 241, a sonar experiment absent from the cue study's tag list,
leaves .000162. These deletions diagnose influence, not population
uncertainty. For the 979 forecasts within 50 m vertically, error
rose from .011507 to .011758. Similar depth need not mean proximity.
Error also rose when A slowed (1,213 forecasts, .009774 to .010068)
and sped up (1,540, .012232 to .012258). Requiring only three aligned
differences and 10% retained 2,623 forecasts, .010976 to .011137.

[After scoring](../../experiments/pace-transfer-check.md), let w
multiply the same A change d and let e be the history prediction
minus observation. The added loss is the weighted mean of
2wed + w²d², or **.00050672w + .00993432w²**. Every positive
weight loses overall. The linear term is negative on 140 and 241,
so this does not hold separately on every date.

Moving the second tag by −2 s (2,731 forecasts) or +2 s (2,742)
left losses of .000128 and .000126 respectively. Restricting the
shared-click check to history (2,747) left .000152. These tests
change membership as well as alignment.

Restricting 078 to a/b, the first pair alphabetically, leaves 1,628
forecasts. Error rises from .011478 to .011621 and from .010539 to
.010547 for the refitted ridge comparison.

A separate local recount grouped decimal times into bins, scanned
delays by bisection and used augmented least squares for ridge.
Truncating fractional nanoseconds in that recount initially changed
some log gaps by about two billionths. Rounding as in the scorer
reproduced all 2,753 decisions and six predictions per decision.
This checks arithmetic on the same data. Test a new encounter with
localized arrivals and independently attributed ongoing click trains
before drawing conclusions about response timing.
