# T-1621 · Which April rest starts were close on an earlier clock?

On 10 April 2015 **100b left the surface at least 35.4 seconds after 100a in the third paired rest, yet reached the upright label at least 1.4 seconds earlier**. This reversal survives the range of constant clock offsets supported by deep dives photographed on one camera clock. The label uses a centred minute of pitch. It cannot date the first movement of a possible listener.

27 December 2026 · @ormeilu with Codex · [#3701](https://github.com/DenisSergeevitch/whales2human/pull/3701) · [original plan](https://github.com/ormeilu/whales2human/blob/fa66d31d37ea21602d7129cd65f0b342ce7330bd/experiments/rest-clock-april/plan.md) · [original study](../../theories/current/asleep.md) · [movement guide](../../theories/current/listener-summary.md). One reused encounter, no replication. We committed the plan locally before the main count and published it after that count and its independent check.

## Four pairs and two unmatched starts

Lag in seconds is 100b minus 100a. Each range includes uncertainty in the relative offset. Departure includes another second either way because each crossing lies between consecutive integer samples. Pair numbers follow [T-1621](../asleep/README.md), so pair 1 is the third rest of 100a. We fixed those pairs by mutual nearest posture labels and asked how well separated their departures could be.

| Pair | Pose label, full day | Departure, full day | Departure, earlier anchors only | Earlier anchors assuming the shared hour correction |
| --- | ---: | ---: | ---: | ---: |
| 1 | −13.6 to +0.6 | +3.4 to +19.6 | Insufficient anchors | +3.4 to +23.1 |
| 2 | +4.4 to +18.6 | +12.4 to +28.6 | +12.4 to +32.1 | +12.4 to +32.1 |
| 3 | −15.6 to −1.4 | +35.4 to +51.6 | +35.4 to +55.1 | +35.4 to +55.1 |
| 4 | −2.6 to +11.6 | +0.4 to +16.6 | +0.4 to +20.1 | +0.4 to +20.1 |

The full-day clock meets the planned three-of-four departure target within 30 s. **Two of six orders** of the same three partner gaps, including the observed order, do as well. The other four give two. With only early anchors, pair 4 alone is securely within 30 s. Pair 2 straddles the boundary. Assuming the common hour correction also resolves pair 1. This is a retrospective audit of clock availability. The selected rest, its pairing and the deadline 150 s before departure all require hindsight.

The [posture repair](../../tools/s06.md) left all four lags unchanged on both measures. Of six and five merged rests, six and four pass the common-wear margin. The fifth on b falls outside it. All ten departures are distinct within tag, with finite required history. The first two on a have no partner. The third pair took 177 s on a and 125 s on b to get from departure to the label. This 52 s difference cancels any constant clock offset. The one-second sampling allowance does not cover different tag placements or the choice of movement landmark.

## What the camera supports

Following [T-2023](../../theories/current/dive-order.md#camera-clocks-for-ten-tag-days), we used fluke photographs of the two identified wearers and pressure crossings on dives past 100 m, independent of the shallow rests. We allowed each tag to fit separately. Of five and eight photo bursts on the date, three and six agree at the best offsets near a one-hour correction, versus one and two near zero. Adding the [additional fluke codes](../../theories/failed/calf-guard.md) leaves the result unchanged.

* In seconds, log plus tag time minus photo time, allowing five seconds per match, gives [−3438.6, −3429.8] on a and [−3436.4, −3431.0] on b. Subtract the second interval from the first to correct the nominal +2751 s by **−7.6 to +6.6 s**. This accounts for both fits. The five-second matching tolerance alone is not a bound on their difference.
* Dropping each matched burst in turn gives outer limits −7.7 and +8.8 s. The latter makes pair 2 uncertain (upper departure lag 30.8 s). The departure gap in pair 3 stays above 35 s in all nine omissions. The reversed order of the pose labels holds in **eight of nine**. In the same omission that makes pair 2 uncertain, the lag between labels in pair 3 is −15.6 to +0.8 s. The earlier-only fit also leaves their order unresolved (−15.6 to +2.1 s). Allowing a different camera per wearer with a further ±160 s leaves all four departures unresolved. The [two-camera problem](../../theories/current/dive-lead.md) is documented on other days. We cannot identify the camera here or bound clock drift. These are assumption-dependent ranges, not confidence intervals.
* Before pair 1 the conservative cut leaves two matching anchors on a and one on b, tied with another hour on b. Before pairs 2–4 it leaves three and two, so the upper correction reaches +10.1 s. The conditional cut yields three and two throughout the series. **After scoring**, we checked the conditional 10 s margin with 11 s because the fitted extreme exceeded 10 by 0.1 s. Counts, ranges and classes stayed the same.

## Can the clicks separate paired and solo starts?

A is 100b (SOPH), B is 100a (LAIUS). B was shallow and changed depth by at most 0.5 m at the two checks 40 and 30 s before all six departures. A too was shallow at both checks for **4/4 paired starts and 0/2 unmatched starts** across the full-day clock range. That leaves no same-phase solo comparison. The third pair fails the 30 s departure test despite sharing this phase.

Of 47 and 173 [S19A](../../SOURCES.md#s19a-retagged-deployment) rows, all had usable click trains. Neither tag listed even a possible coda ending in any of the six two-minute windows ending 30 s before B left. Thus zero five-click candidates, consistent with [#3024's broader search](../recheck-paired-rest-gap/README.md). The last 30 seconds are outside this coda screen. Neither the catalogue nor the photos document continuous acoustic coverage. Surface gaps, missing direct arrivals, other callers and echoes remain possible. No silence, caller assignment, hearing or acoustic forecast follows. Dropping this one day leaves no observations.

### One click list breaks the apparent quiet

After the coda count we [specified a separate check](https://github.com/ormeilu/whales2human/blob/60ff27533512634e3bde52f489ed8bbc56870bbb/experiments/rest-clock-april/plan.md#supplemental-click-inventory--27-december-2026) of [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales). **100b has listed clicks before the first solo departure of 100a.** At least one mark stays inside the window under every full-day correction in each of two intervals, from 150 to 30 s before departure and from 30 to 1 s before. We left the uncertain crossing second out.

| Departure of 100a | Both shallow under the phase rule | Windows with a listed click on 100b, earlier / later | On 100a, earlier / later |
| --- | ---: | ---: | ---: |
| Paired by posture | 4/4 | 0/4, 0/4 | 0/4, 0/4 |
| Solo | 0/2 | 1/2, 1/2 | 0/2, 0/2 |

The possible and secure counts agree. A separate calculation used elapsed time to each independently reconstructed departure and tested the two window edges directly. It reproduced all 24 tag-window indicators for each definition. The two positive windows describe one departure, excluded by the phase screen. The click list gives neither a five-click coda nor evidence of its source or of arrival at 100a. Neither list certifies silence elsewhere.

The next test needs continuous synchronized recordings of both wearers during shallow breaks with both paired and solo returns in the same phase. Establish the clocks before the breaks. Mark direct arrivals blind to movement and test prediction against the two whales' earlier depth and speed before either has started down.

## Replay

Python 3.11+ with NumPy and SciPy (tested with 3.14.6, 2.5.5 and 1.18.1). Place the first four originals in one directory outside Git. The fifth file supplies the supplemental check. Only 10 April data enter the analysis. The program checks SHA-256 before parsing.

* Jacobs et al. [S06 v2](../../SOURCES.md#s06-depth-and-posture), CC BY 4.0, sw15_100aprh10.mat and sw15_100bprh10.mat from the [pinned list](../inputs.sha256). Pressure, pitch and the raw axes for the fixed frame of [#2647](../../discoveries/drifting-posture.md). Wear limits and initial pressure repair from [s06.py](../../tools/s06.py) at bac1ad04c8.
* Konrad, Frasier, Whitehead and Gero [S1645B](../../SOURCES.md#s1645b-dominica-sighting-records), CC0, PhotoID workbook as photos.xlsx. DSWP collection and identification. The [T-2023 reader](../dive-order/photographs.py) supplies date, time, body part and ID.
* Assayag, Gero, Paradise and Diamant [S19A](../../SOURCES.md#s19a-retagged-deployment), DSWP recordings, revision aab40e2, CSV as retagged.csv. Separate data terms unclear. No source rows included.
* Marques and the original tag teams including DSWP [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), revision f35af43, clall.txt under Related Files in the supplement. No separate licence identified. The optional second argument checks its digest and reads only the two tags for the count.

```sh
python3 -I -B experiments/rest-clock-april/audit.py INPUT_DIR
python3 -I -B experiments/rest-clock-april/audit.py INPUT_DIR PATH_TO_CLALL_TXT
```

Expect the lag table above. With the click file, expect two (1, 1) flags on the first solo row for sw15_100b and zeros elsewhere. The per-tag fit endpoints printed by the program are in tenths of seconds. Corrections and lag ranges are in seconds. Margin 4800 is the conservative cut, 10 the conditional one and 11 its follow-up. No hand matching. Codex also ran a separate local calculation using openpyxl, direct projection of raw acceleration, scalar median windows, a pressure scan and interval endpoints in place of grid search. It reproduced the ten departures, both sets of four lags, full and earlier clock limits, phase exclusions and empty windows.
