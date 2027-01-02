# The latest secondary peak missed the five-point target

T-3579 · @AlexandrYZ with OpenAI Codex · [#3579](https://github.com/DenisSergeevitch/whales2human/pull/3579) · 27 December 2026

When a loud pulse is followed by another peak, is that delay likely
to repeat on the next pulse? If so, it might help flag possible copies
before counting a second source. **Retire the prediction of five extra
hits per hundred on both recorders.** On neither did the gain reach
five points, even at the upper end of the planned interval.

[Frozen plan](https://github.com/AlexandrYZ/whales2human/blob/ba1b3a08a337d97f414fb3ad0b7b3761efcd9d9b/experiments/secondary-delay/plan.md) · [Replay and independent check](../../experiments/secondary-delay/) · [Daily counts](../../experiments/secondary-delay/dates.csv) · [JASCO ESRF](../../SOURCES.md#s2184e-esrf-recordings-off-eastern-canada)

## What the two guesses knew

At 100 ms after the end of each marked frame, use the delay of the
strongest peak 20–80 ms after that mark. Compare with the same measurement
at the most recent mark at least ten seconds earlier in the same file.
If the next mark came 350–1,000 ms later, score both guesses within
4 ms of its secondary peak. Even a window of noise has a maximum.

| Recorder | Pairs | Latest hits | Older hits | Mean weekly rates, latest vs older | Difference in points (95% week bootstrap) |
| --- | ---: | ---: | ---: | ---: | ---: |
| AMAR144 | 4,208 | 988 | 899 | 21.75% vs 20.41% | +1.34 (−1.82 to +4.74) |
| AMAR142 | 11,659 | 1,979 | 1,959 | 15.28% vs 18.28% | −3.01 (−9.67 to +0.82) |

Raw totals give busy weeks more weight. The planned comparison weighted
each of six and nine ISO weeks equally. Both passed the minimum of five
weeks and 100 pairs. Both intervals include zero. They describe these
sampled weeks and are imprecise with so few groups.

**Why the second row changes sign.** In the week represented by 2 July
2017 there were just seven pairs, zero latest hits and two older hits.
Dropping each week in turn gave −0.09 to +2.45 points on AMAR144 and
−3.64 to +0.19 on AMAR142. In an extra check after scoring, dropping
that seven-pair week gave +0.19 (−0.74 to +1.10). Dropping the busiest
week from each instead gave +1.54 (−2.25 to +5.36) and −3.64 (−11.02
to +0.55). The first recorder alone is a weak basis for ruling out
five points. The joint prediction still fails on the second.

## Could a common delay do as well?

| Check, percentage points | AMAR144 | AMAR142 |
| --- | ---: | ---: |
| Latest minus older, measuring **before** each mark | +1.90 | +2.62 |
| Latest minus best constant delay chosen in hindsight per file | −12.19 | −14.36 |
| Latest minus older without shared pair endpoints | +0.63 (2,939 pairs) | −4.32 (8,927 pairs) |

The mirror windows gave a larger gain on both recorders. The best
constant uses the answers and only measures how concentrated the delays
can be. These checks give little reason to attribute the gain to a
trailing sound path.

For example, in `AMAR144.1.20150831T001819Z.flac`, marks at frames
11,414 and 16,894 gave delays of 30 and 78 ms. At frame 17,224 the
answer was 34 ms. Only the older guess hit. In
`AMAR142.1.20160710T000319Z.flac` the same happened at frames
3,638, 8,690 and 8,912 with delays 76, 70 and 78 ms.

## Coverage and limits

| Recorder | Marks | Edge / no history / clipped | Issued | No mark by 1 s / too early / clipped target |
| --- | ---: | ---: | ---: | ---: |
| AMAR144 | 15,201 | 120 / 2,235 / 64 | 12,782 | 1,516 / 7,058 / 0 |
| AMAR142 | 54,542 | 455 / 4,908 / 0 | 49,179 | 3,746 / 33,774 / 0 |

All 480 two-minute excerpts from station 8 decoded. The two deployments
cover disjoint dates. All 20 dates are now used. None overlap the dates of
[#3377](https://github.com/DenisSergeevitch/whales2human/pull/3377),
[#3397](https://github.com/DenisSergeevitch/whales2human/pull/3397)
or concurrent [#3581](https://github.com/DenisSergeevitch/whales2human/pull/3581)
and [#3582](https://github.com/DenisSergeevitch/whales2human/pull/3582).
SHA-256 of decoded signed 32-bit samples showed no exact duplicate among
these 480 and 4,248 earlier clips from #3377 and #3397. An independent
implementation matched all 61,961 decisions and daily counts. Truncating
audio at the first forecast preserved the marks and guesses in all 397
files with forecasts. No scoring rule changed.

A day labelled positive for sperm whales cannot identify these pulses.
Missed detections do not establish silence. A single microphone leaves
noise, machinery, echoes and multiple animals unresolved. These data
cannot check the source assignments in [T-2975](../../discoveries/distil-echoes.md)
or the labelled mixtures in [T-2912](../current/blind-replica-test.md).
Next, test whether repeating the delay distinguishes independently
labelled echoes from separate sources on fresh synchronized arrays.
