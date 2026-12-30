# Two offsets and a third click

[T02 report](../theories/failed/two-offsets.md) · [Original plan](two-offsets-plan.md) · [Shared mark and mean discrepancy plan](two-offsets-mean.md) · [Replay](README.md#two-offsets)

## Prior work and source overlap

[Schulz et al. (2008)](https://doi.org/10.1016/j.anbehav.2008.07.032) ([S131S](../SOURCES.md#s131s-coda-matching-study)) studied overlap and matching in sperm whale exchanges. [Sharma et al. (2024)](https://doi.org/10.1038/s41467-024-47221-8) ([S01](../SOURCES.md#s01-dominica-dialogues)) described timing variation in coda exchanges. Both motivate checking whether the previous interval predicts a later click. The forecast and the comparison of two timing explanations here are ours.

[#448](../theories/failed/interleaved-start.md) used A2 to predict B2. [#459](../theories/current/paired-cut.md) studied a later wait on two acoustic paths without secure identity. [#88](../theories/failed/third-click.md), [#308](../theories/failed/pace-choice.md) and [#1394](../theories/failed/continuation-time.md) tested later timing in other eligible series. [#1690](../theories/failed/entry-context.md) matched the phase of a first and a continuing mark. Here we insist on two interleaved openings and test whether separately responding to each lead can copy an interval forecast. All dates in the primary and alternative tag selections are reused. Earlier and later are disjoint in date. No new encounter is claimed.

Use [Assayag et al. S19A](../SOURCES.md#s19a-retagged-deployment) for times, excerpt and focal role. For the shortened REC sw061b00 restore the unique excerpt value at the exact tag and onset in S01. Of 838 rows, four have two matches agreeing on REC. The others have one. Missing labels cannot supply either role. Local roles and retrospective coda boundaries are assumed for scoring. The screen does not independently check direct paths, emitter, attachment, duplicated annotations or echoes. A recording need not contain every click.

| Exclusion in order | Earlier | Later |
| --- | ---: | ---: |
| Focal openings | 955 | 198 |
| Invalid first gap | 0 | 0 |
| Other than two competing marks in the window | 832 | 172 |
| Wrong role, row or rank | 33 | 6 |
| Invalid A opening | 0 | 0 |
| Insufficient timing margins | 39 | 12 |
| Kept | 51 | 8 |

No A row occurs twice. All 59 have a marked B3 strictly inside the 600 ms limit and waits between 5 and 595 ms. This gives no evidence on the chance of stopping at B2. None had another row's mark in the next 10 ms. Checking every excerpt on the tag for competitors in the selection window changes nothing. A later mark could still arrive earlier at a different location. These checks do not imply isolation.

## Was the cue available?

Using [#1352](../theories/failed/arrival-time.md), assume correctly assigned direct arrivals, B’s reception and emission points each within 15 m of the tag, recorder rate within 100 ppm, a 1,400 m/s sound speed floor and up to 15 m/s motion. The endpoint allowance is 15,000/1,385 ms. Let L(t) = t/1.0001 − 10 ms for a recorded separation in milliseconds with ±5 ms per mark. Subtract two endpoint allowances for the A1-to-B1 and A2-to-B2 leads. Subtract just one for B1-to-A2 because B1 emission precedes arrival on the tag. These are lower bounds under the assumptions. The rounded minima in that order are 13.935, 51.019 and 5.465 ms earlier, 77.828, 61.832 and 7.917 ms later.

| Sensitivity, all else fixed | Passing earlier /51 | Passing later /8 |
| --- | ---: | ---: |
| 10 m | 51 | 8 |
| 20 m | 50 | 8 |
| ±1 ms per mark | 51 | 8 |
| ±10 ms per mark | 49 | 7 |

In a post hoc check, compare d on the recorder against the difference between the interval arriving at B and the interval B emitted. Allow 20 ms for four picks, up to 1,200/9,999 ms for the clock on two gaps and three endpoint allowances. Two incoming reception offsets can differ by twice the allowance. Two nonnegative emission delays can differ by one. This deliberately conservative 52.611 ms bound preserves the sign in six earlier and three later cases. Three earlier and one later remain beyond 40 ms in the same direction. Failure of an outer bound does not show reversal is feasible. These are conditional calculations, with no established 50 ms reaction time.

## Forecast results

All entries are mean absolute errors in ms, using the [fixed rules](two-offsets-plan.md). C is the quarter pull limited to 10 ms. The two-lead rule here caps each lead at 150 ms before differencing and dividing by four. History adds B's median previous gap change to the opening, with no change when unusable. History + C adds both before clipping.

| Tag | Calls | Repeat | C | Opposite | Linear | Two leads | History | History + C |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 106a | 2 | 43.66 | 38.04 | 49.29 | 38.04 | 40.15 | 69.28 | 63.65 |
| 061b | 23 | 26.66 | 24.64 | 29.70 | 25.65 | 25.82 | 22.38 | 19.12 |
| 078a | 6 | 41.98 | 39.95 | 44.02 | 39.71 | 41.86 | 35.31 | 32.98 |
| 085a | 13 | 31.12 | 30.64 | 32.40 | 29.97 | 30.65 | 27.57 | 24.67 |
| 090a | 7 | 29.78 | 28.03 | 31.67 | 28.03 | 29.19 | 15.28 | 14.19 |
| **Earlier dates** | **51** | **34.64** | **32.26** | 37.42 | 32.28 | 33.53 | 33.97 | 30.92 |
| 091a | 1 | 3.58 | 6.42 | 13.57 | 6.42 | 3.58 | 3.58 | 6.42 |
| 103a | 6 | 8.82 | 12.27 | 6.98 | 17.04 | 10.36 | 8.10 | 9.89 |
| 134a | 1 | 91.18 | 101.18 | 81.18 | 113.81 | 101.11 | 24.05 | 14.05 |
| **Later dates** | **8** | **34.52** | **39.96** | 33.91 | 45.76 | 38.35 | 11.91 | 10.12 |

No eligible cases on 114b, 119a, 097a, 100a, 115b or 133a. C beats repeat on 33/51 and 1/8, no ties. Pooling calls saves 1.732 ms earlier and loses 4.195 ms later. With equal day weights, dropping one date leaves savings of +1.571 to +2.857 and −6.726 to −3.149. Dropping one case gives +1.957 to +2.806 and −6.726 to −3.149. The earlier improvement over linear ranges from −.223 to +.193 after a date omission. Adding C to history saves 3.043 and 1.789 ms. Omitting the single case on 134a turns the latter into a 2.317 ms loss. With calls pooled, adding C to history loses .447 ms later. One to three previous openings were available for 48/51 and 7/8. Pulling toward B's own median previous opening gives 32.657 and 37.630 ms.

Using the [alternative tag choices](two-offsets-plan.md) gives 39 earlier and seven later cases, losing 1.487 and 6.726 ms against repeat. With the looser 25, 25 and 20 ms screen there are 71 and ten, saving 2.789 and losing 2.086 ms. A change of tag can change both the wearer and the encounter. Counts of days and cases above do not justify inference across whales.

## Move the common mark

If B2 is picked 5 ms late, d shrinks by 5 ms while the next gap minus the first shrinks by 10 ms. Even perfectly equal true intervals can reward the quarter pull by 1.25 ms. We held membership fixed. A shift s changes b to b+s, d to d−s, and the target to target−s. The primary positional uncertainty already includes ±5 ms at B2. We did not add it again.

| Allowed changes to B2 | Earlier saving, ms | Later saving, ms |
| --- | ---: | ---: |
| Common −5 ms | 1.810 | −5.474 |
| Common +5 ms | 2.466 | −1.694 |
| Separate choices of −5, 0 or +5 | .422 to 3.826 | −8.169 to .775 |
| Any common shift within ±5 | 1.810 to 2.471 | −7.177 to −1.694 |
| Any separate shifts within ±5 | .385 to 3.826 | −8.597 to .775 |

The last two rows follow the first scores. The loss difference is piecewise linear. Test the interval endpoints, both saturation boundaries, and all points where a forecast meets its target or a prediction cap. For common shifts use the union of the breakpoints. These are sensitivity ranges, not confidence intervals. Varying other marks or rebuilding the roster is outside this calculation.
