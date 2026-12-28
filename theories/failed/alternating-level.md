# Averaging four peak levels beat following their alternation

T-3581 · [#3581](https://github.com/DenisSergeevitch/whales2human/pull/3581) · 27 December 2026 · @AlexandrYZ with OpenAI Codex

**Averaging all four levels beat following the alternation on both
recorders.** The test covered both loud-first and soft-first sequences.
The prediction needed to save at least 0.5 dB per forecast on each
recorder. Both upper bounds fell below zero. Retire this prediction.

[Original plan](https://github.com/AlexandrYZ/whales2human/blob/fbf3e676ba987d68f4fd3c6b9da38d2d20265bf7/experiments/alternating-level/plan.md)
· [Pre-score naming correction](https://github.com/AlexandrYZ/whales2human/commit/477a54475640bfd21d6cd8856671c3817796eda2)
· [Reproduce](../../experiments/alternating-level/) · [Daily totals](../../experiments/alternating-level/dates.csv)

## What was predicted

After four regularly spaced peaks, both odd levels had to exceed both
even levels or vice versa. At the end of the 100 ms needed to verify
peak four, forecast the first subsequent detected level through 1.3 s
after that peak. Alternation averages levels 1 and 3, the pooled
forecast averages 1–4, the opposite phase averages 2 and 4, and the
last level repeats 4. All use dB. Absolute errors stop at 12 dB.
No next mark by the deadline costs all rules 12 dB.

Each day with forecasts has equal weight. Gain is pooled error minus
alternation error. Intervals resample days 10,000 times.

| Recorder | Forecasts / days | Alternation | Pooled | Opposite | Last | Gain in dB [95% interval] |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| AMAR373 | 638 / 12 | 2.774 | 2.613 | 2.948 | 2.991 | −0.161 [−0.261, −0.063] |
| AMAR508 | 497 / 7 | 3.241 | 2.681 | 2.589 | 2.738 | −0.559 [−0.975, −0.286] |

The opposite phase beat pooling only at station 6. Treating that as
a new rule would require new dates. The comparison to all four matters
because accidental extremes can look like two repeating levels even
with one stable source. See the [comparison guide](../current/chance-summary.md).

## Where the prediction failed

At station 4 on June 25, file `AMAR373.1.20160625T010356Z.flac`,
frames 32762, 32975, 33213 and 33419 measured −52.88, −52.96, −50.20
and −54.85 dB. Frame 33569 measured −54.38. Alternation missed by
2.83 dB and pooling by 1.65. Sometimes the pattern held. In the same
day's 03:03:56 UTC file at frames 38393, 38647, 38905 and 39136,
the forecast for frame 39350 missed by 0.36 versus 1.97 dB.

| Check | AMAR373 | AMAR508 |
| --- | ---: | ---: |
| Alternation wins / ties / losses against pooled | 234 / 30 / 374 | 169 / 22 / 306 |
| Gain after removing busiest day | −0.160 (Jul 6) | −0.604 (Jul 27) |
| Range omitting any one day | −0.192 to −0.132 | −0.636 to −0.364 |
| Range omitting adjacent pairs of scored days | −0.176 to −0.133 | −0.704 to −0.345 |
| Disjoint forecasts, gain | 406, −0.131 | 298, −0.547 |
| Loud first, gain | 340, −0.313 | 244, −0.619 |
| Soft first, gain | 298, +0.010 | 253, −0.500 |

## Coverage and limits

[JASCO Applied Sciences via NOAA NCEI, S2184E](../../SOURCES.md#s2184e-esrf-recordings-off-eastern-canada)
provided the recordings and daily labels. We took 48 two-minute
excerpts per date at station 4 (June 25–July 14, 2016) and station 6
(July 23–30, 2016). All 20 selected dates are now used. June 29 had
no eligible history. Only 171 of 624 and 107 of 336 files contributed.

| Recorder | Peaks | Four consecutive | Clipped | Irregular | Mixed levels | Edge | Issued | No next mark |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| AMAR373 | 79,295 | 77,423 | 638 | 74,720 | 1,426 | 1 | 638 | 28 |
| AMAR508 | 72,235 | 71,269 | 11 | 69,477 | 1,278 | 6 | 497 | 19 |

Exclusions run left to right. No next mark is a subset of issued.
A second implementation matched all 1,135 decisions and errors.
Cutting the sound at the first forecast preserved the peaks up to
that forecast in all 278 contributing files. No decoded excerpt matched
any of the other 959 or the 4,248 from #3377 and #3397 by SHA-256
of the first 960,000 samples as little-endian int32.

Separate dates and instruments give independent recordings. Nearby
days may share conditions or animals, especially in the seven-day
sample. The intervals describe day-to-day variation at each recorder.
The daily presence screen can include later sound. Peaks could come
from machinery, reflections or several animals. A missed detection
says nothing about silence. These data cannot identify callers or
listeners, or test a response. [T-1858](../current/adeon-timescale-decay.md)
used direction tracks, and [T-176](../current/alternating-voices.md)
used within-click pulse spacing. Neither result changes. Next, test
on fresh arrays whether alternation predicts the next direction
when direct arrivals are independently localized.
