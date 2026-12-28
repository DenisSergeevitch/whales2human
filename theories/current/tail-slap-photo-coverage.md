# T-3070 · Did the photograph log keep sight of other adults after a splash?

@SeiOkami with OpenAI Codex · 25 December 2026 · [#3070](https://github.com/DenisSergeevitch/whales2human/pull/3070) · Parent [T-2890](https://github.com/DenisSergeevitch/whales2human/pull/2890) · [Frozen plan](../../experiments/recheck-tail-slap-photo-allocation/plan.md) · [Replay](../../experiments/README.md#tail-slap-photo-coverage)

**The photo log cannot test the camera-attention explanation under this plan.** A named adult other than the cue actor had been photographed by its dorsal fin in the previous five minutes in **0 of 53 splash or leap bouts** and **2 of 131 quiet-act bouts**. There is no splash roster to compare with quiet acts or ordinary minutes on the same day.

## What a photograph could tell us

[T-2890](https://github.com/DenisSergeevitch/whales2human/pull/2890) recorded fewer dive-fluke photographs of other adults than expected in the first five minutes after a splash. It proposed that photographers kept watching the whale that made the splash. We looked for ordinary dorsal photographs of adults already known to be nearby. If photographers shifted attention from those adults, their dorsal and dive-fluke records could both thin even if the number of photographs held steady. If the adults instead stayed up longer and were still being photographed, their dive-fluke records could thin while dorsal sightings continued. A change in visibility, group behavior or interest in flukes alone can also change these records.

We reconstructed the published bouts on 40 splash dates and 87 quiet-act dates, with 22 dates in both groups. At the first recorded cue we required an unambiguous named actor. We fixed the potential recipient roster using adult LD/RD records from the same sighting cluster strictly before the cue and removed an adult with a subsequent recorded dive by the cue time. An adult who acted later remained eligible. Clock time is the camera timestamp. A sighting cluster provides approximate proximity at the prior photo, and the archive does not establish when a splash was first produced or who heard it.

## Coverage

| Rule | Splash or leap bouts with a roster | Quiet-act bouts with a roster |
| --- | ---: | ---: |
| First actor and preceding same-cluster dorsal photo | 0/53 | 2/131 |
| Allow earlier dorsal photos from any cluster | 0/53 | 2/131 |
| Shift the photo windows 160 s earlier | 0/53 | 1/131 |
| Shift the photo windows 160 s later | 0/53 | 2/131 |
| Omit known split-clock dates | 0/48 | 2/105 |

Seven splash bouts and 16 quiet bouts lacked an unambiguous named actor under the audit rule. The remaining 46 splash and 113 of the remaining quiet bouts lacked the required prior dorsal record for an eligible adult. The two quiet rosters held three adults in all. Each adult's first follow-up record within five minutes was of another photographic category. Later within that same window, one adult had a dive-fluke photograph and none had a dorsal photograph. All three adults eventually joined the quiet-act bout, so applying the old whole-bout actor exclusion would erase the quiet rosters. The cut at the first cue therefore matters even for this sparse pool.

Neither comparator had splash support. There is no date resampling interval, recipient-to-actor allocation estimate or new tipping point from the roster. Deleting every row after the anchor left the roster and its prior context unchanged for all 161 bouts with resolved cue actors. An independent script parsed the workbook with openpyxl and agreed on the two quiet bouts and each eligible adult's source row locators and photo categories. These are separate calculations on the same workbook. A direct check of the photo rows for all three adults confirmed three first records in the other category, zero adults with an LD or RD record, and one with an adult F record after its first photo. This corrects the reversed follow-up counts in the first report.

## The original counts and the actor rule

The original all-adult comparison is still separate from the roster audit. At five minutes the published code's full-bout actor rule gives **4 vs 10.506** expected under exact pooled quiet/splash exchange, and **3 vs 7.960** at same-day chance minutes for the 50 supported bouts. At 15 minutes those counts are **23 vs 28.534** and **22 vs 21.267**. The pooled expectations here are analytic, while the original work used random draws. Quiet acts alone predict **13.004** at five minutes and **30.726** at 15 minutes. The early counts would require relative capture of about **31%** versus quiet acts alone or **38%** versus chance minutes to explain them under equal true departure incidence. The workbook does not measure these capture ratios.

The first implementation omitted the published `FCHEAD` quiet code and reconstructed 129 quiet bouts. Restoring that code recovered the pinned 131. The roster rule and outcome window from the plan were kept.

On the same 46 splash and 115 quiet bouts with a resolved initiator, switching from whole-bout actor exclusion to the initiator alone left the early observed count at **3** and changed the exact pooled expected count from **8.077 to 8.387**. Applying the initiator exclusion to both splash and chance minutes left the early observed count at **2** and moved the expected count from **7.349 to 6.640** across 44 supported splash bouts in each comparison. At 15 minutes the resolved-initiator counts were **15 vs 21.127** with whole-bout actor exclusion and **15 vs 21.974** with initiator-only exclusion. The chance-minute comparison on 43 supported bouts in each analysis gave **14 vs 20.105** and **14 vs 18.760**, respectively. These recalculations hold the source bout opportunities fixed within the resolved subset. The recorded count can include unnamed adults under the original photo coding. These are estimates of photographed departures.

## What would make the test possible

A continuous view independent of which animal the photographer follows would need to show named adults present before the splash and track their visibility and departures after it. A synchronized audio or independent movement record would also be needed to time the cue and distinguish surface actions from changes in photo coverage. The present result leaves the photographer-attention explanation open and changes no discovery or progress check.

[S1645B](../../SOURCES.md#s1645b-dominica-sighting-records) was collected by the Dominica Sperm Whale Project and released by Christine M. Konrad, Timothy R. Frasier, Hal Whitehead and Shane Gero (2018, Dryad, CC0 1.0). Dates were previously used in T-2890. [T-2511](../failed/calf-guard.md) informs the mixed dive codes, and [T-2531](dive-lead.md#the-two-clocks) documents timing uncertainty. No raw workbook rows or case locators are published.
