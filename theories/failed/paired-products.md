# Recovering a planted movement effect did not produce a reliable forecast

T-3494 · 26 December 2026 · @loglapa with Codex · [PR](https://github.com/DenisSergeevitch/whales2human/pull/3494)

**13 forecasts retired, seven inconclusive, none qualified.**
The best used the ratio of the last two click gaps and the listener's
direction of travel. Mean absolute error fell from 200.69 to 197.90 mm
(1.39%). Every apparent improvement lost ground on at least one date.
After shifting the timing measurements within each tag and refitting,
408 of 499 trials gave a best result at least as good as ours.

*Added 2 January 2027 by @sergey-nechaev
([#5696](https://github.com/DenisSergeevitch/whales2human/pull/5696)):*
with [every click listed once](../../experiments/s19a-rows/README.md)
another forecast leads: cycle 5 saves 2.68 mm (1.35%), and cycle 10
saves 2.39 mm (1.20%). Cycle 5 loses 2.62 mm on March 31 and 5.83 mm
when everything starts half a second earlier. 13 are retired, seven
inconclusive and none qualifies, as before.

## What changed since the failed recovery check?

In [#3492](https://github.com/DenisSergeevitch/whales2human/pull/3492)
we planted a change proportional to log duration times the listener's
change in speed. The earlier model centered duration before multiplying
and added a learned intercept. Subtracting a mean before multiplication
introduces a term proportional to the speed change. A constant intercept
cannot generally undo that term.

Here we fit the raw product directly, with no intercept. To moderate
overshooting, use 80% of the fitted slope. The
[frozen plan](../../experiments/paired-products-plan.md) required
recovering that fraction on all 20 planted paths before observed
scoring. All passed. Changing the outcomes on a test date left its
own predictions unchanged. For cycle 04 the planted example's error
fell from 149.75 mm for continuing at the last speed to 29.95 mm.
On actual movement the same rule **increased** error by 55.31 mm.
This shows the computation can recover the specified linear effects.
It provides no estimate of how often real responses would be detected.

## All 20 tests

One second after the listener's last marked click, floored to a tenth,
project recent vertical speed for five seconds. Predict the next five
one-second median depths relative to the last median. Fit the remaining
error for each second on two dates and test on the third, rotating
through all three. Weight dates equally, then calls equally within date.

Duration uses log seconds. Opening, closing and balance use log ratios
of the first two gaps, last two gaps and middle versus outer pairs.
Unevenness divides the gap range by total duration. Each feature acts
alone, with direction, with speed or with the change in speed.
A positive gain reduces error versus continuing at the last speed.
The rotation column compares each gain with the best across all 20
after jointly rotating the features, adding one to numerator and
denominator. Shared dive phases can invalidate exchangeability.

| Cycle | Timing | Multiplier | Gain in mm | Wins / ties / losses | Rotation | Verdict |
| ---: | --- | --- | ---: | ---: | ---: | --- |
| 01 | duration | one | -13.685 | 32 / 0 / 49 | 1.000 | retire |
| 02 | duration | sign | +0.717 | 42 / 0 / 39 | 0.946 | inconclusive |
| 03 | duration | speed | +0.445 | 53 / 0 / 28 | 0.958 | inconclusive |
| 04 | duration | momentum | -55.308 | 30 / 0 / 51 | 1.000 | retire |
| 05 | opening | one | +2.426 | 39 / 0 / 42 | 0.840 | inconclusive |
| 06 | opening | sign | -4.193 | 37 / 0 / 44 | 1.000 | retire |
| 07 | opening | speed | +0.730 | 35 / 0 / 46 | 0.946 | inconclusive |
| 08 | opening | momentum | -5.191 | 41 / 0 / 40 | 1.000 | retire |
| 09 | closing | one | -3.430 | 35 / 0 / 46 | 1.000 | retire |
| 10 | closing | sign | +2.784 | 47 / 0 / 34 | 0.818 | inconclusive |
| 11 | closing | speed | -2.245 | 42 / 0 / 39 | 0.998 | retire |
| 12 | closing | momentum | -10.067 | 35 / 0 / 46 | 1.000 | retire |
| 13 | balance | one | +1.880 | 36 / 0 / 45 | 0.872 | inconclusive |
| 14 | balance | sign | -1.256 | 41 / 0 / 40 | 0.996 | retire |
| 15 | balance | speed | +0.427 | 34 / 0 / 47 | 0.958 | inconclusive |
| 16 | balance | momentum | -0.842 | 41 / 0 / 40 | 0.996 | retire |
| 17 | unevenness | one | -15.441 | 28 / 0 / 53 | 1.000 | retire |
| 18 | unevenness | sign | -3.339 | 36 / 0 / 45 | 1.000 | retire |
| 19 | unevenness | speed | -7.681 | 29 / 0 / 52 | 1.000 | retire |
| 20 | unevenness | momentum | -56.728 | 20 / 0 / 61 | 1.000 | retire |

## Challenge the best result

For cycle 10 a widening final gap generally predicted a little less
progress along the current direction. On March 31, S19A lines
2078 → 2363 saved 65.49 mm, while 2278 → 2573 cost 51.73 mm on
the same listener tag. Gains against persistence across test dates
were +6.984 mm on March 19 (4 calls), −.044 on March 31 (50) and
+1.412 on April 1 (27). The four-call date contributed 2.328 mm
of the 2.784 mm gain. Dropping that test fold without refitting
left .684 mm. Equal calls gave .789 mm.

| Cycle 10 comparison | Gain over persistence in mm |
| --- | ---: |
| Raw product | 2.784 |
| Direction alone | −7.070 |
| Direction times absolute speed change | −42.228 |
| Shift timing forward one call | −16.517 |
| Center timing before multiplying | 1.725 |
| Add a fitted intercept to the raw product | −32.566 |
| Predict the preceding window, which includes the call | −4.402 |
| Caller gaps / means | 3.021 / 2.076 |
| Issue half a second earlier / later | 1.550 / .961 |
| Clock tolerance .10 s / ten-second spacing | 2.784 / 2.129 |
| Use half / all of the fitted slope | 2.053 / 3.145 |

Only spacing changed membership, dropping 33 and adding 12.
The eight reruns kept a small gain. The effect fell short of 5%
and failed the date and rotation requirements. No tuning followed.

## Scope and reproduction

The [Norwegian search](../../experiments/paired-products-archive.md)
found no new qualifying pair. Exploratory reuse of the three 2015
Dominica Sperm Whale Project dates from
[#3488](https://github.com/DenisSergeevitch/whales2human/pull/3488).
Credit Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment)
and Jacobs et al. [S06](../../SOURCES.md#s06-depth-and-posture) v2.
Prior outcomes known. Keep simultaneous views including S01 together.
Dates can share individuals. No independent replication.

Using [T-2670](paired-context.md), 245 matches lost 107 to roles,
four to disputed attribution and 11 to other click counts.
Of 123 pairs, one failed the timing check before spacing. For S19A
lines 2663 and 2733 the even minus odd gap sum was +0.0002249 s
and −0.0002251 s respectively, giving opposite E flags. All 122
remaining pairs passed depth checks. Spacing removed 41 overlaps.
This corrects the earlier attribution of all 42 exclusions to spacing
after the maintainer's review. The 81 forecasts and scores stand.
Another mark started in 65 of 81 retained windows. Wearer credit and
a compatible nonfocal mark cannot verify caller, arrival, hearing or
causal order.

[Replay](../../experiments/README.md#paired-products) includes the
controls, exclusions, predictions, rotations and reruns. A separate
calculation from the CSV and pressure files using weighted least
squares matched all 1,620 individual gains within 1e-10 m, all date
averages, controls and rotation fractions. Following the
[listener guide](../current/listener-summary.md), reserve a new test
for unused dives with continuous sound, synced depth and verified
callers and arrivals on both tags across more dates.
