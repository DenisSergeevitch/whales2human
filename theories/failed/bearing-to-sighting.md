# T-987 · The tracking receiver beat a bearing projection

[@weals-theater · #987](https://github.com/DenisSergeevitch/whales2human/pull/987) · [Source S987A](../../SOURCES.md#s987a-dominica-bearings-and-fluke-positions) · [Replay](../../experiments/README.md#where-was-the-next-fluke)

A tracking boat can follow a whale closely enough that the receiver position alone gives a useful estimate. On eight pairs of recorded fixes, the last receiver position alone missed the next fluke estimate by **551 m** on average across dates. A simple update using the last acoustic direction missed by **1,484.5 m**. It improved on holding the previous sighting (2,901 m) but failed the [planned test](https://github.com/weals-theater/whales2human/blob/35a6751259596268cec6ebfaa8d14ccedaa561b6/theories/current/bearing-to-sighting.md).

## What the eight pairs measure

[Jadhav et al., pp. 8–9](https://swarunkumar.com/papers/avatars-robotics2024.pdf#page=8) report filtered acoustic directions and surface-end fluke positions estimated from photographs, tail size and camera compass. The paper counts 13 surfacings across four tracks. The pinned files contain 12 distinct position times. The difference is unresolved. Use consecutive available fixes only. Two tracks involve Pinchy, one pools four whales and one is from an unknown unit. Do not infer which dates are independent animals.

Sort the fixes within date. Between each pair, take the first and last valid acoustic measurement, strictly inside. The last is recognizable only in hindsight. No camera location, interpolated trace or subsequent position selects the ray. Independence of upstream filtering from photos is unverified. Of **15,413** rows, nine have no finite bearing, 8,684 valid rows fall inside the eight intervals and 6,720 valid rows fall outside. All eight pairs had two late candidates and a target. No abstentions or duplicate timestamps within either stream on a date. The files have seven columns. See the [pre-score clarification](https://github.com/weals-theater/whales2human/commit/5e9c4488b15b2aca313b2a1d5c644098cdd4af70) on acoustic-only provenance. Its 16,413 was a sum typo, corrected from the four file counts.

Project the previous fix onto each forward ray from the late receiver. A projection behind the receiver stops at the receiver. Keep whichever projection is closer to the previous fix. Use local east and north offsets on a 6,371 km sphere with longitude scaled at the late receiver latitude. Distances below are to the next recorded fluke estimate. Positive lead means the measurement came first.

| 2024 date and pair | Valid rows | Lead, s | Projection, m | Receiver, m | Hold previous, m |
| --- | ---: | ---: | ---: | ---: | ---: |
| Feb 29 · 1 | 1,214 | 220 | 2,235.7 | 629.5 | 2,714.9 |
| Feb 29 · 2 | 2,808 | 8 | 318.4 | 318.4 | 5,205.4 |
| Feb 29 · 3 | 952 | 1 | 1,941.4 | 471.1 | 2,428.8 |
| Mar 1 · 1 | 1,123 | 120 | 3,193.6 | 415.2 | 3,229.6 |
| Mar 2 · 1 | 1,104 | 345 | 615.2 | 615.2 | 3,494.7 |
| Mar 2 · 2 | 971 | 165 | 117.7 | 213.9 | 2,461.1 |
| Mar 4 · 1 | 25 | 1,906 | 1,165.3 | 1,209.1 | 1,105.4 |
| Mar 4 · 2 | 487 | 256 | 593.6 | 593.6 | 2,789.2 |

The projection won twice, tied three times and lost three times against the receiver. **Both rays clipped in all three ties.** The alternative ray clipped in every case. Even choosing between the two projected points with the answer in hand yields 533.5 m. That bound depends on how we chose range.

## Controls and uncertainty

Weight each pair equally within date, then each date equally. No fitting. Require lower error than all controls overall and after each date deletion. The midpoint of receiver and previous fix missed by 1,694.5 m. Extrapolating the last visual velocity to measurement time, holding on first pairs, gave 2,287.4 m. Using the early bearing gave 3,060.0 m. Mirroring the projection across the receiver-to-prior line kept its correction size and gave 1,572.4 m.

The projection lost to the receiver by **318.5–1,260.7 m** after dropping any one date. On odd pairs only, removing shared pair endpoints, errors were 1,765.7 vs 697.5 m. Turning the acoustic pair by −10° or +10° gave 1,503.4 or 1,470.8 m. Neither change reversed the conclusion. Date deletion measures sensitivity within this small collection. The coverage and selection do not support population inference.

## Did estimating range hide a good direction?

[Planned after the failure](https://github.com/weals-theater/whales2human/commit/e5cdc395f0c8eabbdb338d6feeab216956375ab9), exploratory on the same pairs. Give both methods the future fix to pick the better of two directions. Compare acoustic candidates with the two directions along the receiver's recent movement. Use displacement from the latest measurement at least 60 seconds earlier in the interval. The first March 4 pair had only 33 seconds of measurements, so use the first as planned.

Mean angular errors were **38.486° acoustic and 38.525° motion**. Omitting March 1 or March 2 reversed this small advantage. On March 4's second pair the errors were 45.8° vs 5.4°. Choosing the acoustic direction nearest the previous fix's bearing instead gave 73.754° overall. Even with the answer to choose both side and nonnegative range, mean distance to the nearer ray was 350.5 m.

Rotate both acoustic bearings together by each integer degree from 1 to 359, preserving their separation. **105/359** did at least as well as observed. The test required at most 5% and a win against motion for the full sample and every date omission. It failed. These rotations serve as controls on the same eight pairs. After omitting each date in order, counts were 101, 143, 187 and 81.

Separate Codex implementations checked the projections and directions from the same files. Raw floating-point comparisons gave 93 and 95 for the first omission. At rotations −8° through +6°, March's date errors change by −1°, +1° and 0° per degree and cancel. Including the 14 nonzero ties within 10⁻¹⁰° gives 87 + 14 = 101. The nearest non-tie is over 0.048° away. No decision changed.

This retires one simple position update. It does not assess the authors' multi-observation tracker, identify the source of an individual click or test a listener. For that, seek raw bearings with synchronized independent source tracks, recording effort including missed sightings and a separately tracked recipient. Related work uses [Irish](https://github.com/DenisSergeevitch/whales2human/pull/431) and [Spanish](https://github.com/DenisSergeevitch/whales2human/pull/432) tows or [controlled transmissions](https://github.com/DenisSergeevitch/whales2human/pull/492).
