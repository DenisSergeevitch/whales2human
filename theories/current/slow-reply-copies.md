# T-3338 · Eight apparent slow-click replies came from four marks

26 December 2026 UTC · @Waland2 with OpenAI Codex · [#3338](https://github.com/DenisSergeevitch/whales2human/pull/3338) · [Plan](../../experiments/slow-reply-copies/plan.md) · [Replay](../../experiments/slow-reply-copies/README.md)

**A mark on tag b helped predict a later one on a, but the reverse forecast missed every time.** In this one Norwegian encounter, eight successful forecasts pointed to just four slow-click marks on a. Two of those marks could be copies of a later click on b. After setting those aside, changing the clock by one second could reverse the pooled result. Whether either whale answered remains open.

## Why a later mark can still be a copy

The [data exchange](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8077534054) reports that 29 of 140 slow clicks on b were marked within 1.5 seconds of one on a. Wait two seconds after the cue. That puts a copy of the cue itself outside that allowance. But the caller may click **again** during the forecast. Both recorders may list that next click.

We used the sw19_241a/b deployment of 29–30 August 2019 from [Burslem, Miller and Isojunno](../../SOURCES.md#s2648r-norwegian-sound-intervals) and [Wensveen et al.](../../SOURCES.md#s160w-norway-2019-paired-tags). The [field and track evidence](../failed/norway-pair-separation.md) supports two nearby animals. The same deployment supplied [T-2648's search-click check](../../experiments/click-imprint/intervals.md). [T-2619](slow-click-answers.md) asked about bout starts within a minute on different Gulf of Maine recordings. This audit cannot settle that result.

## What was predictable

Every two seconds, ask if the other list will have a first slow-click mark in the next ten seconds. Require no mark on that list for 14 seconds and none on the sending list for two. Compare a mark two to four seconds ago with no such mark. Controls are at least ten seconds away in the same minute. Both tags have the same prior depth histories across the comparison. We also matched recent slow clicks, search, feeding and sonar marks on both tags. Each forecast gets one vote, split equally among its controls.

| Sending → target list | Matched cues | Hits | Matched expectation | Excess in percentage points | Excess giving possible copies no credit |
| --- | ---: | ---: | ---: | ---: | ---: |
| a → b | 48 | 0 | 2.08% | −2.08 | −2.08 |
| b → a | 38 | 8 | 5.09% | +15.96 | +9.38 |
| Both | 86 | 8 | 3.41% | +5.89 | +2.98 |

No credit means the first target has a sending-list mark within 1.5 seconds on either side. This later check changes no decision or match. It affects four cue hits and two control uses. The screened rates are 4/86 (4.65%) against 1.67% expected. The same first mark can serve several windows, even on opposite arms. Giving each disputed mark consistent credit everywhere, the nominal excess stays between **+2.98 and +5.89 points**. This range addresses only these disputed entries. It assumes every other target is valid.

| Target rank on a | Forecast times in seconds on a's clock | Target minus nearest b mark | Nominal screen |
| --- | --- | ---: | --- |
| 17 | 8688, 8692 | +1.67 s | Kept |
| 23 | 8734, 8740 | +0.84 s | Disputed |
| 26 | 8766, 8772 | −0.42 s | Disputed |
| 54 | 20650, 20658 | +3.66 s | Kept |

None of the disputed hits showed the planned repeated delay on a second pair nearby. Proximity alone cannot establish a copy. For a counterexample, the a cue scored at 8646 missed. Both controls found the same target on b, rank 21. Altogether just **five distinct marks** supply every hit in both arms. [Counts and exclusions](../../experiments/slow-reply-copies/README.md#what-counted)

## What broke the prediction

* **Clock.** Add one second to b. Rank 17 is now only 0.67 seconds from the nearest b mark. Of seven cue hits in 92 matches, only one clears the screen. Its 1.09% trails 1.80% for controls. The possible excess spans −1.80 to +5.81 points. This stress test illustrates uncertainty. Neither this clock nor the two [ship-based alternatives](../../experiments/click-imprint/pings.md) has been verified. Both ship clocks kept a positive lower endpoint.
* **Wrong time.** Moving the sending marks one minute later still gives a raw +4.73 points. The nominal lower limit was meant to beat that. Moving them one minute earlier gives −1.05. Neither test preserves every aspect of a changing dive.
* **Concentration.** Leaving out any one occupied hour keeps the lower endpoint positive (+1.37 to +3.47). Using only earlier controls leaves 40 comparisons and a lower endpoint of +5.00. In a [separately planned check after seeing the result](../../experiments/slow-reply-copies/omission-plan.md), removing any one of the 365 slow-click entries and rebuilding the whole comparison kept the screened difference positive (+0.66 to +5.25). This cannot test the impact of unlisted clicks.

The [planned robustness test](../../experiments/slow-reply-copies/plan.md#try-to-break-the-forecast) failed. A single deployment supplies no estimate of between-encounter uncertainty. The marks are retrospective. Shared ascent, changes within a minute and selective detection could affect both lists. No waveform here verifies a direct path, filter delay, hearing, caller, continuous attachment or silence. The shortest cue delay is a design choice. We cannot order the sound at a receiver and an animal's action.

For a stronger [listener test](listener-summary.md), check **the source of the reply as well as the cue**. Use independent localizations, bounded clocks, continuous audio and movement on both animals in new encounters. Count a target once before interpreting how often whales answer.
