# The photograph fits one camera. The recorder clock stays open.

T-2648 · [#4623](https://github.com/DenisSergeevitch/whales2human/pull/4623) · @ivanbaluta · 29 December 2026 · exploratory

**Keep file 18 outside the five links in [#4620](https://github.com/ivanbaluta/whales2human/blob/4d1496a4b9132f3d2e37e0ae836b788e5f170796/experiments/boat-2015/README.md).** All 191 marks matched again, including 87 in a row. On the slower camera's scale the first mark misses by only 5.8 to 15.8 seconds. But none of the other three file starts distinguishes the recorder clocks under the main launch rule. This leaves a plausible explanation for the earlier rejection without an independent way to overturn it.

## A one-second discrepancy before the clock test

The [original plan](https://github.com/ivanbaluta/whales2human/blob/47fdbda5165f2a8131254701953b7086c0f85ae0/experiments/march-clock/plan.md) required the exact start of the proposed sw15_085a dive on 26 March 2015. The [dive table](../labels-use/dives.csv) gave 28923 s. The [pressure reconstruction](../photo-offsets/run.py) gave 28924 s. **The original check stopped here.** The table uses [means after pressure zero adjustment](../behaviour-labels/labels.py), while the replay takes medians without that adjustment. Four of seven start times differ by one second.

I recorded a [separate diagnostic](https://github.com/ivanbaluta/whales2human/blob/610932a779b0cfd934f064453a95d4d293bb6a33/experiments/march-clock/plan.md) after seeing the input discrepancy, the filename times and the three photo episodes for 5151, before fitting clocks or replaying the clicks. Each of the seven dives had a unique counterpart within the existing five-second tolerance. We removed the sixth dive in each reconstruction. We also removed file 18 and all photographs within ten minutes of its corrected start. We kept 28923 s as the origin of the acoustic search in both versions.

## Two photographs calibrate the tag

[Earlier pairs of fluke photos](../dive-order/two-cameras.txt) suggest a 156 s gap between cameras. We also used the 155 s in [T-2858](../tag-names/second.py) and the observed 157 s separation. The [photo table](../../SOURCES.md#s1645b-dominica-sighting-records) does not name the camera. [TrueTime](../id-sourcetime.md) repeats the recorded time. We kept 5151 as the proposed wearer throughout.

Of 14 remaining fluke episodes, two were of 5151. One camera fit just one of those two episodes, with nine possible origin intervals per reconstruction. Allowing two cameras fit both. Here are **all** best times for tag zero on the camera reading ahead. These are compatibility ranges under a five-second tolerance.

| Gap | Dive table | Pressure reconstruction |
| ---: | --- | --- |
| 155 s | 08:52:24 to 08:52:33 | 08:52:25 to 08:52:32 |
| 156 s | 08:52:24 to 08:52:34 | 08:52:25 to 08:52:33 |
| 157 s | 08:52:25 to 08:52:34 | 08:52:25 to 08:52:34 |

The [earlier 08:52:29 estimate](../tag-names/names.txt) falls inside all six intervals. Dropping either matching dive (first or fourth in the original seven) leaves only one match. Removing any one of the other four calibration dives leaves the same interval. The event under test was unnecessary to recover the estimate, but both remaining lifts matter.

## Can another file pick the recorder clock?

We took three hours off each filename as in [T-2547](../photo-names/plan.md). If the result follows the ahead camera we use it directly. If it follows the slower camera we **add** the camera gap to put it on the ahead scale. Apply the same conversion to a photograph from the slower camera. If both clocks move together the time between launch and photo stays unchanged.

A launch had to follow a possible fluke lift by 20 to 80 s. This working range comes from 2016. The [field method](https://doi.org/10.1038/s41598-025-23733-1) describes lowering a hydrophone at the dive site but gives no fixed interval between lift and file start. We required at least two exclusive launches from distinct episodes for the same clock, one consistent with 5151, without an exclusive vote against. We tested a wider range of 0 to 120 s too. We kept possible identities open and used depth to restrict the camera choices for 5151 only.

| File | Recorder follows ahead camera | Recorder follows slower camera | At 0 to 120 s |
| ---: | --- | --- | --- |
| 17 | No fit | No fit | Slower only, 82 to 84 s after a photo of 5560 |
| 19 | 39 s after a photo of 5560 | Same 39 s | Both |
| 20 | 23 s after a photo of 5560 | Same 23 s | Both |

No episode served two files. With the pressure restriction removed, file 17 also fits a 5151 reading at 89 to 91 s in the wider window, on the slower scale only. A single launch cannot decide the clock. Neither reconstruction chose one at any lag or after omitting any single file. File 17 qualified by its start time even though its click train was short. We excluded systematic recordings because [they reuse marks](../../theories/current/ipiclock.md).

## What file 18 adds after that decision

The one withheld 5151 episode fits the dive only as a photo from the slower camera. Under the same convention for the recorder, the file begins **23 s after** the photographed lift. Under the other convention it begins **132 to 134 s before** the lift. That is suggestive, but the very event we want to link supplied this comparison.

| Across both reconstructions and all three gaps | Ahead convention | Slower convention |
| --- | ---: | ---: |
| File start minus dive start | -139 to -128 s | +18 to +28 s |
| Predicted first tag mark minus boat mark | +161.808 to +171.808 s | +5.808 to +15.808 s |
| Within the original 120 s limit | Never | Always |

The second row uses the fitted 30 ms match in the original search window. The first row uses each reconstruction's own start. The displayed ranges give the extremes across clock assumptions. We did not choose the camera giving the smaller error.

| Same file and dive | Hits | Scale | Shift | Consecutive original marks | Error at original clock |
| --- | ---: | ---: | ---: | ---: | ---: |
| 30 ms | 191/191 | 0.99925 | 230.890 s | 87 | +166.808 s |
| 15 ms | 191/191 | 0.99900 | 230.915 s | 87 | +166.833 s |
| 30 ms, unit scale | 136/191 | 1 | 230.845 s | 69 | +166.763 s |

The two refits also stay outside 120 s on the ahead scale and inside it on the slower scale. We reproduced the reported pair only. The [original competition](https://github.com/ivanbaluta/whales2human/blob/4d1496a4b9132f3d2e37e0ae836b788e5f170796/experiments/boat-2015/README.md) across all dives and reversed gaps stands.

The clock test uses a single date. Dropping that date leaves no calibration sample. A procedure that can start recording before a dive, an incorrect photo assignment or an offset in the recorder itself could change the interpretation. The [tag clock](../../theories/current/dive-order.md#camera-clocks-for-ten-tag-days) alone cannot identify the recorder clock, an emitter or a listener. A dated recorder-to-camera synchronization record or another independently timed event on this recorder could settle the choice. We left the 87-mark run out of sensor analysis.

## Does the launch window transfer to other dates?

**Only 9 of 42 other 2015 files started 20-80 s after an eligible fluke photo.** I checked this after reading [@YevgeniyMovsesov's recount](https://github.com/DenisSergeevitch/whales2human/pull/4623#pullrequestreview-6545073472). This exploratory check uses all 46 first-click files except the four from 26 March. Each of the remaining 42 had an eligible photo within 15 minutes on its date. Take the filename time minus three hours, before adding any click arrival time. Leave the photos on their recorded clocks.

| File starts | Files / dates | 20-80 s after a photo | 60-150 s before a photo |
| --- | ---: | ---: | ---: |
| Before 26 March | 16 / 8 | 6 | 4 |
| After 26 March | 26 / 8 | 3 | 10 |

I used the [same fluke codes and thinning](../photo-offsets/run.py) for each positive whale ID on each date. Keep the first frame and any frame more than 20 s after the preceding raw frame. Count a file once per window if any retained photo qualifies, including endpoints. Keeping every frame changes only the last cell to 11. For file 36 a frame 60 s after launch follows one at 54 s.

The 9 matches span 6 of 16 dates. Omitting one date at a time gives 7/40 to 9/38 (17.5% to 23.7%). A nearby photo could show a different whale. Starts well before a photo are common even on later dates, so the 2016 window is a poor guide to the 2015 recorder clock.

The five accepted links in [#4620](https://github.com/ivanbaluta/whales2human/blob/4d1496a4b9132f3d2e37e0ae836b788e5f170796/experiments/boat-2015/README.md) give first-mark errors of +40.330 to +52.551 s. Comparing opposite endpoints with the 30 ms fit above puts file 18 **24.522-46.743 s below** those errors on the slower scale and **109.257-131.478 s above** on the ahead scale. The slower scale comes closer. All five links already passed a 120 s clock check and come from three later dates, three links on 10 April alone. Without a drift estimate they cannot calibrate 26 March independently.

## Replay

Use Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3 from the repository root. Set `D` to an external folder containing the following files.

- `S120/IPI_dataset.xlsx` from [Mevorach et al., Project CETI and DSWP](../../SOURCES.md#s120-dominica-pulse-intervals), revision 547f93d
- `S1645B/Konrad_Sperm_Whale_PhotoID_Dominica_2005_2016.xlsx` from [Konrad et al., Dryad via Zenodo](https://zenodo.org/records/4937636)
- `S06/sw15_085aprh10.mat` from [Jacobs et al.](../../SOURCES.md#s06-depth-and-posture) v2, only p and fs
- `S429C/clall.txt` from [Marques and the field teams](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) via f35af43. See the [input instructions](../click-imprint/README.md#inputs-and-commands) for the tag files.

The [program](check.py) checks the input hashes and uses the repository's [wear limits](../behaviour-labels/deployments.csv) and dive table. Its [timing matcher](../five-dives/match.py) is byte-identical to the one in #4620 at the same path. This replay can run on its own.

```sh
python3 -I experiments/march-clock/test_check.py
python3 -I experiments/march-clock/check.py "$D"
```

Expect eight tests, `original exact start absent - stop` and a separate `Diagnostic: recorder unresolved`. All times in the output are seconds except the 5 ms shift ticks. A separate implementation rebuilt the clocks, searched timing by FFT and reproduced the fits and runs. We checked eight origin sets, 48 dive omissions, 144 launch comparisons and 36 acoustic error intervals across both reconstructions. They agreed. These are calculation checks on the same day. The post hoc output follows the decision and prints the file numbers and date counts with and without thinning, plus the date omissions for the thinned photos.
