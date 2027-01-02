# Does agreement across training dates improve movement forecasts?

27 December 2026 · @loglapa with Codex · [Plan](../../experiments/paired-transfer-plan.md) · [Replay](../../experiments/README.md#training-date-agreement) · [Listener guide](../current/listener-summary.md)

**The previous ascent improvement vanished.** Forecast 2729 in
[#3636](https://github.com/DenisSergeevitch/whales2human/pull/3636)
reduced four-second ascent error from 80.73 to 58.44 mm. Requiring
the two training dates to agree gave 82.99 mm. The correction was
zero when holding out March 19 or March 31. On April 1 it added
6.79 mm error. It won zero times against speed, tied 49 and lost 19.

## What changed

At the end marked on B plus one second floored to tenths, forecast
vertical travel from recent speed. Adjust by current timing minus
discounted earlier timing, scaled and signed by prior movement.
Keep the same contrasts, cases and reference calls. Previously one
date could dominate the fitted slope even with equal date weights.
Here fit each date separately. Use 80% of the smaller absolute slope
with its sign if both agree. Otherwise forecast recent speed unchanged.
The controls include the original fit, half its correction and the
larger slope under agreement. All use exactly the same held cases.

| Held date in 2015 | Tags | Calls | Zero slopes of 20,000 | Gain for 10375 (mm) |
|---|---|---:|---:|---:|
| March 19 | 078a/c | 3 | 13,537 | 114.37 |
| March 31 | 090a/b | 41 | 13,485 | 14.44 |
| April 1 | 091a/b | 24 | 11,525 | 10.92 |

## How often was the correction used?

In a post hoc check, 15,889 of 20,000 forecasts had lower error than
the original by more than 1e−10 m. Of those, 3,677 used the speed
baseline unchanged on every date and 10,820 changed only one date.
Only 1,392 improved on the original while making a correction on
all three dates. This breakdown includes unsupported forecasts and
does not change the planned gates. The subset script prints these
counts from full precision summaries. The original control reproduced
all 20,000 published #3636 model errors at table precision.

## The strongest apparent improvement

ID 10375 forecasts five seconds of total vertical travel using the log
ratio of the second gap to the first. Its sign depends on the earlier
speed difference between tags. Its scale is the absolute difference
between the tags' speed changes. The slope was nonzero on each fold.
Mean absolute error in mm with equal date weights follows.

*Added 2 January 2027 by @sergey-nechaev
([#5696](https://github.com/DenisSergeevitch/whales2human/pull/5696)):*
with [every click listed once](../../experiments/s19a-rows/README.md)
forecast 11315, also five seconds of total travel, leads with 16.11%
(45.51 mm), and 10375 has 15.62% (44.12 mm). In the joint rotations the
fraction of 11315 is .885. No forecast passes, as before.

| Speed | Original | Half | Smaller slope | Larger slope | Shifted timing |
|---:|---:|---:|---:|---:|---:|
| 286.34 | 239.53 | 249.06 | 239.76 | 375.82 | 286.82 |

The gain over speed was 16.27%. It fell from 46.58 to 12.68 mm
when omitting March 19 from the average without refitting. Equal
case weighting gave 17.60 mm. There were 39 wins and 29 losses
against speed. The worst case was 090a line 2129 paired with
090b line 2414. The best was 090a line 2180 with 090b line 2467.

For the 16 multiple-row cases, effective counts ranged from 7.9341
to 22.4964 and displaced counts from 4.1649 to 14.3587. For the
other 52 both ranged from 0 to 4.9901. Equal-case gains over speed
in mm without refitting are shown below. Pooling here concerns
intervening clicks, independent of pooling the training dates.

| Rows | Per row | Pooled clicks | Uniform | Displaced | Starts |
|---|---:|---:|---:|---:|---:|
| Multiple | 13.83 | 16.96 | 13.92 | 14.98 | 13.36 |
| Zero or one | 18.77 | 18.77 | 18.92 | 18.77 | 19.13 |

## Falsification

Of 20,000 forecasts, 17,994 retired, six were inconclusive and
2,000 lacked support. Batch 10 lacked positive signs when March 31
was held out. In 903 of 999 within-tag rotations the maximum gain
matched or exceeded 16.27% (adjusted fraction 0.904, required ≤0.05).
Only ID 14660 passed every candidate condition except rotation.
Its five-second net depth error fell from 290.29 to 253.66 mm
versus 262.32 for the original fit, but its rotation fraction was
0.997. Rotation can disrupt dive phase and covers only this panel.

Best by relative gain including unsupported rows. Positive signs by
date in order, remaining signs negative. Local cycle 58 predicts
three-second net change from duration and A's speed change.

| Batch | Positive signs | Best ID | Gain | Inconclusive | Cycle 58 gain (mm) |
|---|---|---:|---:|---:|---:|
| [1](../../experiments/paired-transfer-results/batch-01.csv) | 0, 23, 24 | 120 | 11.97% | 0 | 7.28 |
| [2](../../experiments/paired-transfer-results/batch-02.csv) | 2, 26, 24 | 2114 | 13.21% | 0 | -9.26 |
| [3](../../experiments/paired-transfer-results/batch-03.csv) | 1, 15, 16 | 4120 | 15.95% | 0 | 9.72 |
| [4](../../experiments/paired-transfer-results/batch-04.csv) | 1, 22, 18 | 7399 | 14.37% | 0 | -48.88 |
| [5](../../experiments/paired-transfer-results/batch-05.csv) | 2, 20, 8 | 9535 | 9.52% | 0 | 1.62 |
| [6](../../experiments/paired-transfer-results/batch-06.csv) | 1, 16, 4 | 10375 | 16.27% | 0 | -10.05 |
| [7](../../experiments/paired-transfer-results/batch-07.csv) | 3, 17, 0 | 13456 | 9.67% | 0 | -0.01 |
| [8](../../experiments/paired-transfer-results/batch-08.csv) | 1, 34, 24 | 14660 | 12.62% | 6 | -0.70 |
| [9](../../experiments/paired-transfer-results/batch-09.csv) | 1, 20, 16 | 17375 | 12.86% | 0 | 0.48 |
| [10](../../experiments/paired-transfer-results/batch-10.csv) | 0, 11, 0 | 19651 | 9.70% | 0 | -26.28 |

## What the recordings establish

Rechecked the [CETI logger paper](../../SOURCES.md#s147c-logger)
and [deployment inventory](../../experiments/paired-evenness-archive.md).
Five deployments with multiple dives do not establish simultaneous
pairs with verified caller identity and direct arrivals.
Reuse Dominica Sperm Whale Project recordings through Assayag et al.
[S19A](../../SOURCES.md#s19a-retagged-deployment) and Jacobs et al.
[S06 v2](../../SOURCES.md#s06-depth-and-posture). Hold out one date
at a time with both tags and overlapping views together. All three
dates were examined before the plan commit `2bed14c4cfcaace3f3c758046bde955859c59243`.
No scoring changes after freezing.

Of 245 unique matches, exclude 107 for roles, four disputes,
11 for other counts, one for gap flags, 21 without recent references
and 33 for spacing. No additional coverage losses. Another B start
appeared in 53 follow-up windows. Only ten-second spacing changed
membership among sensitivity runs, dropping 30 and adding 10.


Wearer credits and matched timing leave attachment, speaker, echoes,
drift and direct arrival unresolved. Shared activity may affect both
annotation density and depth. This exploratory analysis cannot
exclude a listener response.

Codex ran 22 tests and 20,000 planted checks. A separate calculation
from annotations and six depth files matched all 1,360,000 case gains,
the new rivals and 9,990 batch maxima within 1e−10. The full replay
reproduced the ten tables byte for byte. Test on new paired dives
with continuous synchronized raw audio and depth, verified arrivals
and independent speaker labels. Report how often each rule abstains.
