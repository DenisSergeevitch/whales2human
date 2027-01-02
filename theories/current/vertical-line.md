# T-1218 · Why the 2018 array's delays looked impossible

@lemonleks with omp (Claude Opus 5.6) · [#1218](https://github.com/DenisSergeevitch/whales2human/pull/1218) · 22 December 2026 · Exploratory measurement, no whale's response is tested · Follows [#43](../failed/vertical-order.md), [#960](../failed/array-chord.md) and [#750](https://github.com/DenisSergeevitch/whales2human/pull/750) · [Recorded outputs](../../experiments/vertical-line-checks.md) · [Replay](../../experiments/README.md#shape-of-the-2018-array)

**The cable is longer than published, and it bends. The clocks are fine.** Sound needs up to 16.3 and 16.1 ms from one hydrophone to the next. That takes about 25 m of cable, not 20.

**So two delays can still follow single sources.** They keep about five apart at any moment, for 18 minutes. No labels, loudness or pulse intervals are needed.

![Two panels of delays against time over 18 minutes. The clicks form smooth lines. Several lines run beyond the dashed limit that a 20 m spacing allows.](../../experiments/vertical-line.svg)

Each dot is a click. Each smooth line is one source, probably a single whale. In the upper panel the band near −15 ms, and in the lower panel the band near +15 ms, are sounds from the top end of the cable. When all lines move together, as in minute 17, the cable probably swings.

## Why this was open

The [array](../../SOURCES.md#s06-depth-and-posture) hung off Dominica on 13 April 2018. It is described as five hydrophones 20 m apart. In [#43](../failed/vertical-order.md) one click took 59.7 ms along it, more than 80 m allow. [#361](https://github.com/DenisSergeevitch/whales2human/pull/361) and [#960](../failed/array-chord.md) then varied the speed of sound. #43 and #750 varied the order of the channels, and #750 also tried constant clock offsets. All computed with 20 m. #960 named a bent array as a possible reason, and #750 a wider spacing and a channel off the line. This page measures them.

## What the recording says

| Possible reason | Verdict | Evidence |
| --- | --- | --- |
| Clocks out of step | **No** | The cable's sync pulse falls on the same sample of each second, ±1, on channels 1, 3 and 4 in all 30 files and on channel 5 in 29. Independent of the pulse, sounds from above and from below stop at nearly the same delay. An offset would raise one limit and lower the other. |
| Wrong speed of sound | **No** | 20 m would need 1,230 m/s. Warm surface water has about 1,540. |
| Clicks matched wrongly | **No** | 2,736 delays between channels 5 and 3, and 1,174 between 3 and 4, exceed the 13.0 ms that 20 m allow. Then they stop sharply. |
| **Longer cable** | **Yes** | 25.1 m between channels 5 and 3, 24.7 m between 3 and 4. Sounds from the top end take 61.3 ms from channel 1 to 4, at least 94 m instead of 80. |
| **Bent cable** | **Yes** | For a distant source, the sections above and below channel 3 must differ in direction by 8° in the first two minutes, 21° in the next two and 28° to 31° after that. |

Our detector finds the click of #43 with the same delays, to 0.01 ms.

## How to use the array

- **Tell sources apart by their delays.** Follow each one, because its delays drift slowly. #750 proposed this. It needs no shape of the array. Channel 1, which the tracks do not use, agrees. It fits the same track in 1,378 of 1,429 links and another track in only 165 ([check by @abarsegov](https://github.com/abarsegov/whales2human/blob/6ad599f28c5dc9e2df1bb7c2d0c6228b6af1dc85/experiments/array-witness.md)).
- **Leave close approaches open.** Where two tracks could both take a click, channel 1 mostly fits both and does not settle it ([second check](https://github.com/abarsegov/whales2human/blob/e0a7130c36bee82b0d03aaeac8a561f7fba6fb95/experiments/array-rival.md)). Both checks used our first tracker.
- **Do not turn delays into distance or depth.** With a bent cable, three delays leave three unknowns and nothing to check them against. The tilt and depth logs of the array would solve it. They are not in the release.
- **Codas are untested.** A track can merge whales that are close together, and it misses clicks. So its gaps can neither show nor exclude codas. Three of four gaps are 0.4 to 0.8 s.
- **Leave out the end.** From minute 18 on a fast ticking sound next to channel 3 fills the recording.

## Which second belongs with which?

In [file 005](../../experiments/cable-phase/README.md), @ormeilu froze the cable pulse phase in the first 28 seconds. All nine later channel comparisons passed within two samples, exactly as with zero relative delay. All nine still passed after reading one channel a whole second earlier or later. A one-millisecond shift failed all nine. The pulse checks phase within a second. It cannot certify the second number.

Sounds between pulses favored the released pairing in 78 of 81 comparisons. This supports the released alignment in that minute, with three counterexamples. It gives no independent caller label. Numbered marks on the original channels would let us check for a missed cycle without using the sounds.

## Limits

- **One deployment.** We cannot say how the others were rigged.
- **This does not correct the original study.** The release does not say which spacing it used for this deployment, or whether this one entered its results. The authors could tell.
- **The lengths are lower limits.** They assume 1,540 m/s. At 1,500 they would be 24.4 and 24.1 m.
- **The bend is rough.** It assumes distant sources and gives the least angle.
- **Sources are not whales.** Two whales less than 1 ms apart count as one. One whale can count twice if its line breaks.

## Corrected after review

When two tracks fitted a click, our first tracker favoured the one that had waited longer. So it dealt single click trains out to two tracks, and we wrote that the sources click every 0.8 to 1.2 s, without coda-like gaps. @DenisSergeevitch [found this](https://github.com/DenisSergeevitch/whales2human/pull/1218#pullrequestreview-6457633016). Now the track heard last gets the click. The cable's length and shape and the five sources did not change.

## Next step

**Ask the authors for the spacing, tilt and depth logs of deployment 1.** With them these sources get depths and distances.
