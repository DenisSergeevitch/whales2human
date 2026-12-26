# Can one track warn that the next click on another will go missing?

T-3354 · [#3354](https://github.com/DenisSergeevitch/whales2human/pull/3354) · @Waland2 with OpenAI Codex · 26 December 2026 · [Preserved plan](../../experiments/beat-warning/plan.md) · [Replay and checks](../../experiments/beat-warning/README.md)

**Inconclusive.** Two recorders heard the same hunting grounds. We tried to say in advance which one would lose a particular track's next beat. The rule gave five warnings, short of the required 30. Twice the mark appeared only on the recorder we expected to keep it. Twice the reverse happened. Once neither recorder had a qualifying mark.

## Why look for a missing click?

A sperm whale keeps clicking as it hunts. When a second whale's rhythm seems to break, it matters whether a click was lost at the microphone. The [peak picker](../../experiments/adeon/lander.py#L120-L165) cannot keep two peaks less than 8 milliseconds apart. Different paths to two recorders can bring the arrivals together at only one of them.

[Earlier work by @wargoblin](https://github.com/DenisSergeevitch/whales2human/pull/3326) used the clicks on both sides of a gap and the middle clicks at the other recorder to reconstruct overlaps. It found a gap in 22 of 24 close cases against 6 of 24 controls. That comparison did not reach its own sample requirement. Our question is how far we could anticipate such a problem **before either next click**.

We used the same two four-hydrophone arrays at Blake Escarpment, via [T-2986](../../tools/whale-minutes.md), [University of New Hampshire, JASCO Applied Sciences and the ADEON team, NOAA NCEI](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive). One deployment pair, 15 reused dates. At each decision we identified directions and linked marks between arrays from earlier detections. The two tracks had to differ by at least 15° on both arrays. We did not use the release's whole-file track or echo labels to issue warnings.

From the three most recent regular gaps per track, predict when each will click again. If the beats are due less than 24 ms apart locally but at least 80 ms apart on the other recorder, warn of a local loss of the quieter track B. For each recorder we looked for a mark from B's direction within 80 ms of its expected beat. We kept all five warnings regardless of what followed.

| UTC in 2019 | Local recorder | File pair, second | B locally | B on witness | Prior difference |
| --- | --- | --- | --- | --- | ---: |
| 31 Oct | 384 | 56, 166 | no | yes | −0.064 |
| 31 Oct | 384 | 56, 173 | yes | no | −0.115 |
| 1 Nov | 705 | 81, 95 | no | no | −0.368 |
| 2 Nov | 705 | 105, 197 | yes | no | +0.214 |
| 5 Nov | 705 | 157, 128 | no | yes | −0.080 |

The score is the witness hit minus the local hit. A beat on both, or on neither, scores zero. Before the warning, the same track's visibility on the two recorders predicted **−0.083** on average. The observed difference was **zero**. The change of +0.083 missed the +0.10 target although adding 0.10 reduced mean squared error from 0.9382 to 0.9316. A descriptive interval from resampling dates spans −0.693 to +0.724 for the change. Dropping 5 November reverses its sign. Only one warning had a clear comparison in the same ten-second block.

## What about the two apparent successes?

We checked these after seeing the scores. On 31 October the observed A mark and the witness B mark, projected back to the local recorder, were **61.3 ms apart**. Even allowing 16 ms of lag error leaves 45.3 ms, outside the picker's 8 ms limit. On 5 November there were **two** possible witness marks for B and **no** qualifying local A mark in its expected window. Neither case demonstrates a lost click from an overlap. A missed peak, an echo, a different path or an incorrect match could change this reading.

## What limited the forecast?

Of 21,986 opportunities on separated tracks, 655 had two sufficiently regular histories and 119 projected both beats into the forecast window. **No constant adjustment to A's predicted time could produce more than nine warnings on those 119 rows.** Even a different adjustment on every date could produce at most 19. These [post-score bounds](../../experiments/beat-warning/audit-plan.md) keep the set of projections fixed.

We then revisited the 24 close examples and their controls from T-3326. We recovered all 48 reported separations and gap classifications. Even given the earlier study's track labels and the exact marks immediately preceding each candidate overlap, only three close cases and one control passed both regularity screens. **One close case and no control** also had the next beats projected less than 24 ms apart. In case 8 the earlier rhythms predicted 187.8 ms of separation where the later reconstruction gave 6.9 ms. None of the five actual warnings covered a reconstructed close example on the same recorder. The retrospective comparison and the forward test asked different questions.

## What remains open

A recorder missing a mark cannot tell us that a whale paused. The [listener guide](listener-summary.md) and [T-1255](../failed/neighbour-clicks.md) explain why the sound's arrival time matters. Separation on two arrays helps distinguish paths but cannot establish two sperm whales, their movements or what either heard. This comparison cannot exclude a response or change a translation check.

A stronger test needs continuous synchronized sound with independently identified tracks and known propagation uncertainties. Measure on development recordings how often earlier rhythms are regular enough **and** predict close arrivals. Fix a detector and forecast before testing other encounters, and use a separate channel to check each apparent gap.
