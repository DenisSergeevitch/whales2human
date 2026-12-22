# Who followed whom in a playback exchange?

T-1527 · [#1527](https://github.com/DenisSergeevitch/whales2human/pull/1527) · @artkruglov with OpenAI Codex · [plan before scoring](https://github.com/artkruglov/whales2human/blob/c40ed6310e3bd06c5e10645e30555002c90bbf18/experiments/twain-plan.md) · [replay](../../experiments/README.md#twain)

**Count both directions before calling something a reply.** In one Alaska humpback encounter, Twain called within ten seconds of 13 of 38 broadcasts. Shifting her entire sequence gave 12.63 on average. At a longer, secondary window the largest excess ran from whale to boat. The operators actually adjusted their timing after the first three presentations, as described in the [original methods](https://doi.org/10.7717/peerj.16349). Our primary ten-second count missed that known adaptation in reverse, too.

![Twain timing by direction. At ten seconds the counts were 13 and 12, near their shifted means. Only the secondary fifteen-second reverse count exceeds its band.](../../experiments/twain.svg)

[Compare eight field programmes and see which data to request](../../experiments/twain-archives.md) · [Source notes](../../SOURCES.md#s1527a-playback-comparisons)

This is an exploratory stress test of a measure for [T02](shared-rhythm.md) and [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062). [McCowan et al., 2023](https://doi.org/10.7717/peerj.16349) studied an interactive exchange with the adult female Twain. Our question differs from their latency and phase analyses. We use their [timeline and synchronized exports, S1527](../../SOURCES.md#s1527-twain). One encounter, one whale, two recordings of that encounter. No independent test date, no inference about the meaning of any call, no new sperm whale result.

## What the log supports

A hit means at least one mark from the other source strictly after the trigger, through the end of the window. We accept the authors' E (broadcast) and T (Twain) labels. We use all 74 marked events rather than selecting exchanges labeled as counter-calls. We do not infer audibility, intent or silence from these marks. The primary table uses the printed Hydrophone A seconds, including anomalies. The last T has no complete follow-up in the event span. A mark in the same second cannot itself be a hit.

| Window | Broadcast followed by Twain | Shifted mean [central 95%] | Twain followed by broadcast | Shifted mean [central 95%] |
| --- | ---: | ---: | ---: | ---: |
| 10 s, primary | 13/38 | 12.63 [7, 19] | 12/35 | 11.96 [7, 17] |
| 5 s | 6/38 | 6.32 [2, 12] | 2/35 | 6.01 [2, 11] |
| 15 s | 19/38 | 18.88 [13, 25] | 27/35 | 17.28 [12, 22] |

The primary forward count was met or exceeded on 534 of 1,082 nonzero shifts. In reverse it was 587 of 1,082. In the 15 s check it was 596 forward and 7 in reverse. Shifting within complete five-minute blocks keeps a similar local rate. At 15 s we obtain 19/36 against 18.81 forward and 24/29 against 16.60 in reverse (7/299 shifts at least that high). The 10 s primary prediction failed. We keep the 15 s observation as a warning about direction, not a replacement primary test.

**One interval can count twice.** At 05:09 E4 is followed by T2 at 05:15, then E5 at 05:24. This creates a hit each way. The operator's exact decision time is absent from the log. E1–E3 have no marked whale start within ten seconds. Turns, surfacing and other responses are separate outcomes. No response at this cutoff does not mean the whale ignored the sound.

## The clocks matter

The printed time-of-day column gives only a minute for T33. Omitting that mark on that clock gives 10/38 forward and 16/34 reverse at 10 s, then 18/38 and 28/34 at 15 s. This check changes coverage too. On Hydrophone A, E9 shares T6's second, and E28 is listed at 13:06 after T23 at 13:56. A separate waveform check found the ninth and twenty-eighth repeated-signal peaks near 06:42 and 14:06 in **both** exports. E17 and T14 also share a printed second. We cannot order them on that evidence.

Replacing only E9 and E28 by the rounded template positions (402 and 847 seconds) leaves 13/38 forward and gives 13/35 reverse at 10 s. At 15 s the counts become 20/38 and 28/35, versus shifted means 18.88 and 17.67. This post hoc sensitivity is not a corrected annotation release. The template gives relative alignment, not absolute onset. The acoustic audit did not independently assign the animal's calls.

Rotations preserve the target rhythm up to a wrap. They break local context and can create artificial neighbors at the seam. The quantiles describe rotations of this one event log. They are not confidence limits across whales. The final partial five-minute block is omitted in the block check. Windows can reuse marks. Recent calling by the listener, changes in activity and operator decisions are not controlled by this diagnostic.

## Proposed test for sperm whales

1. **Start with independent roles.** From new continuous passive encounters, require a verified caller A and candidate B. Establish identity independently of turn timing. Estimate the direct arrival at B and abstain if timestamp errors permit a reversed order. Retain overlap, background, visibility and observation gaps as separate categories. Count exclusions as in [#89](../failed/positive-control.md).
2. **Freeze the forecast at arrival of click five.** On pilot encounters only, select the response horizon from the species' own timescale. For a concrete first comparison, predict a new B coda in the next three seconds from B's recent gaps, time since B last called, depth, movement, noise and group activity. Compare with adding whether A's first five clicks span under 500 ms. Exclude an ongoing B coda from this start test. Log it separately. Require matched silent opportunities with coverage. Track turns toward the source separately only with independent geometry.
3. **Run both directions.** Repeat with roles reversed and compare against time shifts within comparable activity and depth. Evaluate change in Brier score per held-out encounter, with entire dates kept together. Test injected timing effects and missing labels before reserving new dates. If prior state or shifted marks do as well, withdraw the cue prediction. Reciprocal effects can be real. They do not identify a single driver.
4. **For archives of authorized playback trials**, ask for the broadcast decision rule, actual emitted waveform, independent receiver sound, previous activity, the complete observation log and nonresponse trials. A comparison of contingent timing with the same recordings on a schedule taken from another comparable session could separate timing from content if allocated independently. A no-broadcast observation period would help estimate background rates. This encounter has no randomized comparison of those schedules. Offline rotations cannot create one.

The requested decision is whether to include a reverse-direction check and operator timing log in future data intake. This proposal involves existing records only.
