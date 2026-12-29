# A backward instrument check on every other scheduled date

28 December 2026 · after the first-peak comparison of 12 January 2024

We found 190 long matches on 12 January, 46 complete sets, one inconsistent when taking the strongest Top peak and none inconsistent with the first three-channel agreement. On those 190, the residual RMS fell from 3.605 to 1.786 m. Dropping the largest two original errors, the change is only about 1.951 to 1.793 m. No claim yet about another date.

## Inventory before the new scoring

From the [WhaleSonic release](https://doi.org/10.3929/ethz-b-000722140) use start and duration in the 82 recording names in SHA256SUMS.txt and the 180 sorted voltage keys. The left-closed, right-open intersection gives 66 keys in nine recordings. Retain the 51 already studied separately. Inspect the other 15 regardless of inclusion in earlier comparisons. The file manifests and channel availability below are known. The source teams and release terms are the same. All days have been used for research and this is a control involving the same equipment. No new whale behavior or independent population.

| UTC date in 2023 | Zero-based keys | Recorders | Views |
|---|---|---|---:|
| 26 November | 67–71 | C,D | 10 |
| 27 November | 78–81 | A,B,C,D | 16 |
| 30 November | 82 and 83 in separate files | A,B,C,D | 8 |
| 1 December | 87 | A,B,D | 3 |
| 28 December | 113–115 | A,B,C,D | 12 |

[T-2351](../second-drive/plan.md) reported November 26 support on C in a different test and two distant December 28 transmissions. [T-2684](../drive-contrast/README.md) reported November 30 support on C. [T-3142](../key-search/README.md) had already found matching keys 80 and 81 for starts 78 and 79 and none for 80 or 81. We know those results. Use the entire 27 November as a separate key control. Do not renumber. The two December dates overlap recordings of other studies, including S09 wideband audio and pace analyses. We have inspected the schedule but no new pressure or delay scores here.

## Check, including failure

Repeat the [January long-window test](front-plan.md) unchanged on the 33 non-November-27 receiver views. Use the same instrument times, only Top for strongest, at least two other sensors for the early consensus, 200 ms white noise from 7.120 s, delay 0..650 ms, ±45 ticks, 0.15, 1469.1 m/s, 950 µs hardware delay and 1 Hz positions at 7 s. For the wrong-key control use the next *global* voltage key cyclically within the non-January catalogue (0–128) since two files have just one key. These data use only one second of each wave. Include every scheduled opportunity in the coverage, whether in range or not. Report separately the predeclared range stratum where the clock-plus-distance prediction exceeds 650 ms. No adjustments from positions.

Predict a 25 percent RMS reduction on common accepted views **with all original assignments retained**, at least two dates contributing and improving, no wrong-key acceptance. Fewer than two dates are inconclusive, otherwise any missed criterion fails. Report also after dropping each date, ignoring the single largest original error and deleting the two largest January errors. Give the envelope reading separately. No trial-level standard errors. Do not choose a new peak threshold. Include any files not covering all four sensors without treating absent sensors as negative evidence.

## Extra diagnostics

* Score all five dates with a 0..2650 ms search, taking three seconds of pressure at 7 s and the same one-second voltage. A longer search is motivated by the >1.8 km ranges on 28 December. Score November 27 against all four November 27 keys, including the expected +2 possibilities. A new match to a different trigger needs independent verification.
* For the final (17th) key in each January file all 12 Top windows were below threshold for the listed signal. Stored drive values are not constant and range estimates for these windows are all below 800 m. Search all 180 voltage keys at those 12 windows and the 16 November 27 windows (original 650 ms grid). Require at least 0.15 on Top, with at least two other sensors within 45 ticks to support a candidate. Report all eligible keys per event and counts by buoy, even on failure. The first search grid is unchanged. A missing match cannot identify the physical reason. Compare the 17th keys to a separate second of the shared sweep only after a new plan.
* Check timing numerically by a different filter/FFT implementation including both sides of the January correction. Never use a reassignment to remove a missed test.

## Channel inventory correction before scoring

The first acquisition stopped at a missing Tetra-B stream. The manifests show Tetra-B absent at Rec-D for keys 82 and 87, and Tetra-Top absent at Rec-B for key 83. No new transfer score or waveform peak had been inspected. Keep Top plus two other sensors as written. For 82 and 87 on D both remaining side sensors must agree. Keep 83/B among the 33 scheduled comparisons as missing, with no replacement. Verify the three absences directly in the archive. Earlier data and cutoffs are unchanged.

## Corrected inventory, still before transfer scores

The previous paragraph misread the stream list for 83/B. The assertion of a missing Top failed before any transfer scoring. A programmatic comparison of all expected and present channel names on the remaining files showed **no missing Top anywhere**, only missing Tetra-B on 82/D and 87/D. Retain 83/B normally. This restores the original 33 opportunities. No replacement, threshold change or loss of a receiver.
