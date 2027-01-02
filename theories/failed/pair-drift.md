# T-3795 · Does the drift of one pair of click tracks predict another pair?

**Retire the five-point adjustment.** At Blake Escarpment the other
pair raised mean squared probability error from .24912 to .25598,
a 2.8% increase. It helped in 8 of 15 blocks of dates, with 12 needed.
The direction of the mean difference is sensitive to rounding. The
test cannot tell whether one whale responded to another's clicks.

27 December 2026 · @levdikpavel with OpenAI Codex · [#3795](https://github.com/DenisSergeevitch/whales2human/pull/3795)
· [Plan before scoring](https://github.com/levdikpavel/whales2human/blob/973e2ac5e098b42528d6ce974e2033479517954d/experiments/pair-drift/plan.md)
· [Commands and all misses](../../experiments/README.md#t-3795-four-click-tracks)

## Why four tracks?

A turn of a seafloor recorder could make every whale appear to move
around it. [Ships](recorder-turns.md) give an imperfect check on this.
Instead, measure where B is **relative to C**, and do the same for
A relative to D. Subtracting bearings at each minute cancels any angle
added to all four. Keeping the two pairs separate prevents one track
from appearing on both sides of the forecast.

If all four whales follow a common course at comparable distances,
their angular movements depend on which side of the recorder they
occupy. Two pairs looking across the same axis can give similar
changes, or opposite changes if their order reverses. We use that
geometry to set the sign of the forecast. Distances can differ
and the animals need not swim in parallel.

[Across the recorder](../current/opposite-drift.md) and its
[calibration check](https://github.com/DenisSergeevitch/whales2human/pull/3633)
forecast a single track's drift. [#3697](https://github.com/DenisSergeevitch/whales2human/pull/3697)
had no follow-up for its six relative forecasts using pace.
This analysis uses relative drift as both predictor and target.
It leaves the [simultaneous course result](../../discoveries/shared-course.md)
and [physical gap test](gap-keeping.md) in place.

## The forecast

Take five full minutes, sliding a minute at a time. In the first two
require four local tracks separated from one another by at least 15°
both times, with at least 15 clicks each minute. Leave the third
minute out of the angles. Issue at its end, requiring enough elapsed
time for five detection windows per track. The target is the sign of
the change in B's bearing minus C's from minute four to minute five,
wrapping differences round the circle. An increasing angle need not
mean that the animals moved farther apart.

For each eligible B,C, start at .50 and give their own previous sign
ten percentage points. Pick the other pair with the strongest absolute
projection onto the target pair's axis difference. Give its earlier
change five points in the direction predicted by the projection.
[All equations and ties](../../experiments/pair-drift/plan.md#forecast)
were fixed in advance. A flat target scores as .5. The check added
a different common offset at every minute. Every choice and outcome
stayed the same. Removing or replacing future rows also left all
forecasts unchanged on the published tables.

## What failed

Average errors within UTC file date, dates within a run of consecutive
dates, then runs equally across recorders. Positive gain means the
second pair helped. The opposite vote scored .24718, better than
either forecast here. We have no fresh test of that direction.

| Comparison | Rows | Blocks won | Gain over the target pair alone |
| --- | ---: | ---: | ---: |
| All | 1,050 | 8/15 | −.00686 |
| BLE2018-384 | 245 | 3/8 | −.00762 |
| BLE2018-508 | 384 | 1/2 | −.02060 |
| BLE2019-705 | 421 | 5/7 | +.00250 |
| Days marked sperm whale | 666 | 7/13 | −.00475 |
| Other pair's earlier change at least 1° | 579 | 6/15 | −.00247 |
| Two nonzero votes in opposition | 483 | 10/14 | +.00663 |
| Remove the block with overlapping recorders | 766 | 7/14 | −.00755 |
| Disjoint five-minute stretches within each file | 218 | 4/9 | +.00001 |

A whole-block bootstrap gave **−.01918 to +.00390** (middle 95% of
20,000 draws). The one-sided exact tail for 8/15 is .50 if block
wins are independent fair tosses. Even a predictor winning three
quarters of blocks has only a .461 chance to reach 12. The
[power calculation](../../experiments/pair-drift/plan.md#what-could-this-study-detect)
covers that hurdle alone. Repeated animals may span blocks.

On individual rows the adjustment helped 534 times, hurt 488 and
tied 28. With equal row weights the gain was −.00009. Giving every
forecast time equal weight within date gave −.00764. Omitting any
one block gave −.00893 to −.00289. The two largest blocks, starting
9 September 2018 and 30 October 2019, supplied 381 and 284 rows.
Both favoured the adjustment. Together they contributed +.00027 to
the overall gain. After scoring, dropping all three blocks with fewer
than five rows left −.00073.

On 716 rows the same four IDs in the same roles recurred in a file.
The aligned cue gave +.00047 against −.00432 when averaging losses
from borrowing the other pair's sign at every other eligible time
in that file. Times overlap. This small matched gain cannot rescue
the full forecast.

**One of the biggest misses.** BLE2018-384, 25 November 2018 at
05:46:18 UTC, start index 1. B2 relative to C4 moved +.2° early.
A1 relative to D3 moved +1°. The axes agreed. The probability of
an increase rose from .60 to .65, then B2 relative to C4 moved
−.1°. This was the only scored row in its block.

**One of the biggest gains.** Same recorder, 29 November 2018 at
09:46:18 UTC, start index 0. B2 relative to C6 moved +1.8° early.
A0 relative to D5 moved +2.3° on oppositely aligned axes. The
probability fell from .60 to .55. The later change was −5.5°.
The adjustment helped by reducing confidence in a wrong prediction.

## Could changing the weight rescue the forecast?

[After the first score](../../experiments/pair-drift/checks.md) we
checked the full range of fixed weights on the published values.
Let w be the weight on the target pair's sign and k the weight on
the projected vote. Against the same w with no vote the mean gain is

```text
k (−0.058002 − 2 × 0.149969 w − 0.984044 k)
```

The coefficients are rounded here. The exact calculation is negative
for **every** w ≥ 0, k > 0, w + k ≤ .5. The fixed rule only broke
27 ties in the earlier drift. Where that drift was nonzero it could
change confidence but never reverse the favoured direction.

## Could rounding change the answer?

The target combines four angles printed to .1°. For 131 of 1,050
rows its magnitude was at most .2°, including 29 zeros. Treat all
131 as ties and the gain becomes −.00121. Allowing their signs to
vary independently gives loose limits of −.01024 to +.00781.
Keeping only changes above 1° gives +.00213 on 545 rows in 13
blocks. That selection requires knowing the outcome.

In a [further check](../../experiments/pair-drift/precision.md) we
kept the forecasts fixed and asked whether **one consistent set**
of more precise target bearings could reverse the mean. It could.
Each entry below gives the two track bearings in degrees. Minutes
start at zero. Every altered value rounds back to its source.

| Recorder and UTC file start | IDs | Minute | Printed | Possible values |
| --- | --- | ---: | --- | --- |
| BLE2018-384 20181125T054618Z | 2, 4 | 4 | 126.7, 162.3 | 126.66, 162.34 |
| Same | 2, 4 | 5 | 126.9, 162.6 | 126.94, 162.56 |
| BLE2019-705 20200615T185958Z | 0, 2 | 5 | 157.4, 122.0 | 157.44, 121.96 |
| Same | 0, 2 | 6 | 157.3, 121.8 | 157.26, 121.84 |

The first change takes −.10° to +.06°, the second +.10° to −.06°.
Reusing each value wherever that minute and ID occur changes two
losses. The gain becomes **+.00203** and the block count **9/15**.
We deliberately chose favourable changes. These are possible table
roundings, without evidence for those particular values in the audio.

## Which records count?

We reused @lemonleks's [T-2986](../../tools/whale-minutes.md) tables,
based on tracking by @abarsegov. University of New Hampshire and
JASCO Applied Sciences with ADEON and AEON via NOAA NCEI
[2020](https://doi.org/10.25921/0ysj-0c90)
and [2025](https://doi.org/10.25921/3xxc-dy12).
[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
and [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings) retain their terms.
The [coverage inventory](../../experiments/pair-drift/plan.md#sources-and-coverage-before-scoring)
uses 32 deployments. Outside Blake Escarpment only the Northeast
Channel gave any issues, seven scorable on a single date out of 33.
We did not score them. All dates had prior uses.

Of 8,742 files with tracks, 130 were on days marked other animals,
19 more failed the fit screen and 2,401 more were too short. At
Blake Escarpment 2,825 forecasts in 276 windows of 97 files on
24 dates yielded 1,050 scores in 234 windows of 88 files on 23 dates.
Missing follow-up affected 709 of 1,192 disagreements, 974 of 1,486
agreements and 92 of 147 with a zero sign. Letting all missing targets
vary independently gives bounds of −.03373 to +.02786 over all issues.

There were 291 different unordered sets of four IDs within files,
522 when counted at each start. The same set could supply six
forecasts at one time. The two nearby recorders in autumn 2019
could share animals. The file starting 8 June 2020 at 23:59:56 UTC
stayed on its start date, grouped with 9 June.

A second implementation rebuilt all 2,825 BLE choices and verified
the scores with exact fractions. Its first aggregate check mixed
floating point and rational means. Keeping all means rational
resolved the discrepancy without changing the scorer.

This is a retrospective table test. First detection time can rule
out some impossible early assignments, but track building, duplicate
rejection, array fit and day classification may use later evidence.
Ordinary clicks from separate directions do not prove four animals,
audibility or intent. Only a common angular offset cancels. Tilt,
local currents, different ranges, masking and shared search remain.
The [movement guide](../current/listener-summary.md) and
[listener forecasts](../current/listener-map.md) stand.

A useful next test would retain full precision and verify identities
before issue on fresh encounters. Measure motion independently using
synchronized tags or a second calibrated array, alongside currents
and ranges.
