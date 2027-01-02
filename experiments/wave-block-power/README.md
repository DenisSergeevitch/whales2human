# Losing whole series costs dates but leaves the same first qualifying sizes

@ormeilu with OpenAI Codex · 28 December 2026 · exploratory audit of
[@eugeneasib’s T-3601](../encounter-power/README.md).
[#4382](https://github.com/DenisSergeevitch/whales2human/pull/4382) · [Plan](plan.md) · [Code](check.py) · [Counts and intervals](result.txt) ·
[Chance and power guide](../../theories/current/chance-summary.md).

**The prediction failed.** At two-thirds mean availability, the chance
of too few pairs to score a date rose from **1.97% to 7.92%** when whole
series could disappear. Yet both sound forecasts first qualified at 256
test dates and neither movement forecast qualified through 512, in all
five runs below. These are hypothetical dates with different listeners,
plus 20 more for training. This says nothing about whether whales respond.

## What was measured?

Two four-channel recorders at Blake Escarpment supplied 228 previously
selected minutes in 83 file pairs. [T-3238](../ble-regrouping/README.md)
found two links in 155 minutes and zero on each of four wrong clocks.
We use its published raw regrouping decision as an availability screen.
Thirteen incomplete triples (18 minutes) are outside this comparison.
All 70 complete triples had weather and 140 of their 210 minutes passed.
A failed minute could reflect the grouping method, geometry, an echo or
a real change in activity. The two links need not represent two whales.

| Three-minute files by wave height | 0 minutes passed | 1 | 2 | 3 | Expected empty at independent minute rate |
|---|---:|---:|---:|---:|---:|
| Below median (1.58109 m) | 8 | 6 | 7 | 14 | 2.40 |
| At or above median | 4 | 3 | 9 | 19 | 0.60 |

Higher waves actually went with **more** accepted minutes (78/105 versus
62/105). Drop 2 November and recalculate the median and the ordering
reverses (45/78 versus 52/72). The table cannot assign the loss to waves.
The [full breakdown](result.txt) retains every date, including 28 October
and 11 November with no accepted minutes. Weather strata alone leave many
more empty files than independence predicts.

## How can losing four times as many dates matter so little here?

We gave eight simulated matched pairs per date the observed availability
of two triples and two of three positions from a third. The triples share
a wave stratum. Compare independent retention overall and independent
retention within the day's stratum. Other errors stay at T-3601's hypothetical
75% usable cues and 10% reversed assignments. Neither the duration of a
matched pair nor its field availability was measured.

| Retention model | Fewer than three pairs | All eight | Mean pairs usable per candidate date |
|---|---:|---:|---:|
| Independent | 1.97% | 3.90% | 5.297 |
| Independent given shared wave stratum | 3.04% | 5.38% | 5.278 |
| Whole series within stratum | 7.92% | 13.00% | 5.212 |
| Independent without 30 October | 2.99% | 2.76% | 5.052 |
| Whole series without 30 October | 10.34% | 11.32% | 4.953 |

Series also make very full dates more likely. The last column is a
post-score explanation, summing k times its probability for k ≥ 3.
It does not replace the date sign test. The series model loses 5.17–10.34%
of dates across all nine calibration omissions, always above the corresponding
independent model. Removing 30 October is the worst for this eligibility
rule. It need not be the worst for power.

## Full response test

Each row shows detections out of **10,000** panels with persistent
responders, including failed fits and ties. Test sizes are the first
qualifying grid point for each sound and the largest tried for movement.
The last column removes 30 October before calibration and then requires
survival of every single simulated test-date deletion.

| Planted average contrast | Test dates | Independent | Series | Series minus richest | Series after every deletion (95% Wilson) | Without 30 Oct, every deletion |
|---|---:|---:|---:|---:|---:|---:|
| Five-click completion +20 points | 256 | 8,564 | 8,533 | 8,533 | 8,399 (83.26–84.70%) | 8,242 |
| Next click +10 ms | 256 | 8,578 | 8,627 | 8,627 | 8,497 (84.26–85.64%) | 8,290 |
| Departure in 10 s +10 points | 512 | 7,259 | 7,018 | 7,028 | 6,891 (68.00–69.81%) | 6,720 |
| First turn in 30 s +15 points | 512 | 7,804 | 7,731 | 7,735 | 7,633 (75.49–77.15%) | 7,576 |

At 17 test dates the same series model detected only 501–946 times before
deletion. For departure even at 512, 1,447 panels lacked a score. The
calculated probability that 20 training dates fit the required direction
is only 85.77% in this scenario, an upper bound before scoring and deletion.

Both persistent and transient effects had to clear an 80% Wilson lower
bound, with positive gain over the matched history forecast and a
one-sided date sign test against exchanged cues at the first Holm step
(.0125). The largest joint-null upper limit over all runs was 2.23%
(194/10,000). Requiring survival of every single deletion in addition to
the parent gates left the same grid decisions. The intervals measure
simulation error per setting. The coarse size grid cannot show equivalence.

## Replay and checks

From the repository root with Python 3.12.13 and NumPy 2.3.5:

```sh
python3 -I experiments/wave-block-power/check.py | diff -u experiments/wave-block-power/result.txt -
```

Expect no differences. No network, waveform processing or manual labels.
The [local plan commit](https://github.com/ormeilu/whales2human/blob/293fb908bd0f4c27a8d91a6e30fd8fa6cfce0c16/experiments/wave-block-power/plan.md) preceded scoring. The draft opened after the calculations and independent recount.
The [plan](plan.md) pins three summaries and all design constants. Output
lists the law for 0–8 retained pairs. Endpoints 0–3 follow the table,
conditions 1 and 2 are persistent and transient. For each size read full,
richest removed and every deletion. Brackets are Wilson limits on fractions.
Ties count eligible dates with equal outcomes across all panels. Unscored
counts panels without a positive fitted contrast or any untied date,
including if a required deletion leaves none. Other failures count against
power. No numerical failures.

The script checks enumeration against convolution and literal deletions
on the first 200 panels through 32 dates. A separate local recount grouped
T-3246 by A stamp alone, enumerated all ordered triples of files and omitted
positions (7.917201% unsupported), expanded the joint count table by
multinomial coefficients and tried every deletion directly. With the same
random stream it reproduced 8,533/8,533/8,399 and 7,018/7,028/6,891 for
the first and third rows. On review we corrected a diagnostic that overlooked
deleting a sole negative vote. In 48 rows the last unscored column increased
by 1–27. No rejection, interval or qualification changed.

## Limits and credit

All field views are spent calibration material, including dates shared
with the [T-3448 reservation screen](../panel-overlap/README.md). No
reserved outcome was accessed. The model assumes loss independent of the
planted response. [Selective omissions](../../theories/failed/content-loss.md)
could have a much larger effect. Before using a new listener batch, measure
contiguous losses against independent caller logs and continuous recipient
follow-up by cue and movement state. Repeat matching, timing checks and the
full rule with those measured losses.

University of New Hampshire, JASCO Applied Sciences, ADEON team and NOAA NCEI
(2020), [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
[archive](https://doi.org/10.25921/0ysj-0c90), NCEI terms. Bruce Martin and
Jennifer Miksis-Olds, [SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata)
[v2](https://doi.org/10.6084/m9.figshare.16595684.v2), CC BY 4.0.
Hersbach, Bell, Berrisford et al. (2020),
[SERA5G](../../SOURCES.md#sera5g-hourly-wind-and-waves-of-era5), C3S/ECMWF
[ERA5](https://doi.org/10.1002/qj.3803) via Google ARCO-ERA5, CC BY 4.0.
Contains modified Copernicus Climate Change Service information 2026.
Regional reanalysis only. Reused @eugeneasib’s
[T-3238](../ble-regrouping/README.md) decisions and
[T-3246](../ble-waves/README.md) summaries, with the linked credits to
@lemonleks, @alitsvin, @abarsegov and @GusevV1987 for the underlying
catalogue, clocks, orientation and grouping. No source rows redistributed.
