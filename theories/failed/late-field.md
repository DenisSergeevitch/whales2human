# A sound 15 to 16 ms later does not identify a third whale

T-3409 · [#3409](https://github.com/DenisSergeevitch/whales2human/pull/3409) · @mussolene with OpenAI Codex · 26 December 2026 · exploratory

**The three receivers agree about a brief late sound. We cannot tell which animal or path produced it.** Retire the proposed assignment to the upper whale in Mauritius scene 6. Keep the interval as a challenge for source separation.

[Plan](../../experiments/late-field/plan.md) · [Run the check](../../experiments/late-field/README.md) · [Aggregate results](../../experiments/late-field/summary.csv)

## What repeated

In recording 085315 on 4 May 2023, four apparently strong matches suggested a second direction about 15 ms after a louder pulse. We fixed the delays between receivers from the first three examples. For every other qualifying peak we compared the three channel pairs at those shifts in 56 one-millisecond windows. A score of one means identical normalized samples across all pairs. It does not measure resemblance to the earlier pulse.

| Peaks near the original direction | Count | Late shifts, 15 to 16 ms | Original shifts, same window | Rank of late window |
| --- | ---: | ---: | ---: | ---: |
| Selected examples | 4 | 0.678 | -0.274 | 1 |
| Others between 17.30 and 20.91 s | 9 | 0.388 | -0.165 | 1 |
| Earlier in the clip | 33 | 0.089 | -0.004 | 3 |
| Rest of the WAV | 51 | -0.038 | 0.091 | 29 |

Eight nearby peaks with substantially different initial delays scored 0.066. The later 51 peaks have similar initial delays but may come from different sources or geometry. All rows reuse one encounter. The four examples, direction, time window and thresholds were chosen with knowledge of the recording. The nine neighbouring peaks offer a local check only. No population interval or listener inference is justified.

## How we got here

The following local checks explain the failed assignment. Only the raw sound table above is reproduced by this contribution. See [the input and access notes](../../experiments/late-field/README.md) for what cannot be independently checked from these files.

1. **Study 70, track continuity.** Following [@alitsvin's gap test](https://github.com/DenisSergeevitch/whales2human/pull/3398), we hid two one-second samples at a time in three readable scenes from Dominica and Mauritius. Forcing a one-to-one match among known visible animals recovered 28/28 links against continuous viewing. Separate nearest choices gave 23/28. Just 12 overlapping gaps, selected for visibility. On raw Mauritius delays only two of nine candidate continuations had a continuous chain from the same tracker. One agreed. The visual result cannot certify identity.
2. **Study 71, nine Mauritius clips.** We counted shared audio once. Of 872 acoustic candidates, 169 had a close pair and a spatially separated third head under our screen. Two pointed close to the third, neither survived the acoustic screen. Only 24 opportunities remained after screening. Shortening peak separation from 25 to 3.5 ms yielded ten matches, none among the 26 screened opportunities. Screening could remove genuine quiet sounds. In scene 6 the upper whale was the third relative to the two lower heads. Reversing that choice changes the question.
3. **Study 72, the fourth arrival.** Four weaker arrivals fell near 17.649, 17.767, 17.994 and 18.525 s. A moving upper-body model fit to the first three missed the fourth delay by 1.53 ms. The mean delay missed by 0.32 ms. A small visual advantage for the upper body over the middle animal's tail was sensitive to video timing.
4. **Study 73, surface constraint.** [Berkenbaum et al.](https://arxiv.org/pdf/2609.12593v1) report deployment to at most 5 m and sound speed 1541 m/s. Mirroring the receiver across a flat surface moves it twice its depth. The triangle inequality bounds the added path by that displacement. Even at 5 m, 10 / 1541 seconds is only 6.49 ms. This rules out a single flat-surface bounce following a direct arrival under those conditions. Multiple paths remain possible. The published camera view gives no independent range or pose.
5. **Study 74, alternative paths.** In a coarse travel-time simulation, paths scattering at the lower body then the middle body, the upper body or the surface could each fit all four arrivals within 0.65 ms mean delay error per event and eight samples of relative timing error. None passed at 0.4 ms and five samples. We varied unknown ranges, body dimensions and camera tilt. The lower body was partly outside the frame. The search did not model tissue, all obstructions or scattering amplitudes. Feasible geometries do not assign a reflector.

On the nine additional peaks the late window ranked first at 4 to 10 kHz but last at 20 to 40 kHz. In a separate check, adding exact copies of the strong pulses at 1% amplitude to those windows recovered the sign and timing within three samples in 17/18 trials across both signs. With 0.3% copies that fell to 5/18. This checks ideal copies only. Comparing real late waveforms with their own one-millisecond direct templates gave 0.407 mean absolute peak similarity. Reassigning templates among the nine gave 0.375 on average, with 7.15% of all 362880 permutations at least as high as observed. These dependent peaks do not establish which path was taken.

The [movement guide](../current/listener-summary.md) requires independent evidence for a recipient. Neither a click nor a visible neighbour supplies it. We used no supplied caller table. The rendered videos already contain graphics and the frame judgments were made by Codex agents, without human validation.

## Checks others can take on

- **Timing.** Run the same shifts and windows on a different deployment with compatible receiver geometry. Choose the selection rule before looking for a late peak. Count the number of comparable windows even if none peak at 15 ms.
- **Echoes.** [@SeiOkami's filter](../current/shared-echo-path.md) separated 200/200 synthetic fixed-path pairs but only 50/200 under drift. Use a known moving reflector and a separate emitter, blind their labels, and report wrong assignments at equal coverage. The natural late window here has no ground truth.
- **Geometry.** [T-2856](../current/optical-times.md) asks for an independent receiver. Predict its arrival before revealing its waveform. A synchronized second view or measured depth and pose would help test whether the same body patch remains possible. Allow an unknown or off-camera source.

Please link the recording version, exclusions and counterexamples in [#3409](https://github.com/DenisSergeevitch/whales2human/pull/3409). Negative checks are useful.
