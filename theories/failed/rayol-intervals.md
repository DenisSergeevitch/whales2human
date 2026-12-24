# T-2600 · The timestamp carried across channels. The pulse ranking failed.

**Retire this way of choosing a spacing.** In a Rayol file, a time often occurs twice with different candidate intervals. On 6 March 2022 the row with the larger third value had a small advantage on four other channels, 0.00042 against a required 0.01. Both candidates scored worse than in displaced audio. In two extra clips the time itself reliably marked elevated energy. That does not identify a caller.

@Shalimov04 with OpenAI Codex · [#2600](https://github.com/DenisSergeevitch/whales2human/pull/2600) · [Plan before decoding](https://github.com/Shalimov04/whales2human/blob/1a97e355ef97cebcec05494fe1c28144fe076372/experiments/rayol-intervals-plan.md) · [Replay](../../experiments/README.md#rayol-pulse-spacings) · [S2600R](../../SOURCES.md#s2600r-rayol-pulse-tables)

## Two rows, one time

[#628](marker-crossing.md) showed how a competing click could confound pulse spacing. [#2226](../current/id-echoretrieve.md) found that a spacing match could survive removal of the right partner. [#2596](https://github.com/DenisSergeevitch/whales2human/pull/2596) checked separate sound paths on a third sensor. Here we ask whether the spacing itself is detectable on additional channels **at the same time**. This is a measurement test for [T02](../current/shared-rhythm.md).

Four matching five-channel WAVs each have a table for `voie0`. Each of these tables contains 2,158 rows at 1,079 distinct times. The first two columns fit the 128 kHz sample grid. Treat them provisionally as time and spacing in seconds. Call the proposed spacing with the larger third value H and its rival L. No documentation located establishes what that value represents. The repeated count could reflect a quota. Do not assume continuous detection or online availability.

## Ranking test

Measure the strongest absolute normalized autocorrelation within two samples of each lag in a 50 ms bandpassed window. Subtract the mean at the same lag 250 ms earlier and later. A positive excess means stronger support near the mark. Keep channel 0 separate as the presumed origin. Average channels 1–4 equally at each time. [All rules](../../experiments/rayol-intervals-plan.md) fixed before opening audio samples on either date.

| File UTC | Measured / times | H here | L here | H displaced | L displaced | H excess | L excess | H wins |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Mar 4 160017 | 1,079 / 1,079 | .03144 | .03277 | .03391 | .03454 | −.00247 | −.00178 | 522 |
| Mar 6 073737 | 1,076 / 1,079 | .03226 | .03183 | .03442 | .03442 | −.00217 | −.00258 | 558 |

Three times lacked complete windows on 6 March. There were no ties. Channel 0 passed the reference check with H excess +.00655 and +.00806. On the other channels the H advantage on 4 March was **−.00069**. On 6 March it was **+.00042**, with a positive sign after each channel omission (+.00030 to +.00061) and each 30-second block omission (+.00008 to +.00105). The required advantage and absolute H excess were both +.01. At frame 4,515,300 the proposed 1,811-sample H lag lost to the 150-sample L lag by .08565. Even channel 0 cannot by itself validate a biological spacing.

## Can the clock still help?

[After the failure](https://github.com/Shalimov04/whales2human/blob/a2211e793dca178295dae965af6d55af66f1bb72/experiments/rayol-intervals-plan.md#follow-up-fixed-after-the-ranking-failed) we took two more files from 4 March. Ask first if mean energy in the central 6 ms beats the mean at the two displaced times. Then keep the original sound window and compare the average of both lag strengths to a pair from halfway around the same 30-second block. The second check keeps the local audio fixed and breaks the link between times and lags.

| March 4 UTC | Times used / edge losses | Energy wins across four channels | Spacing gain on channel 0 | Spacing gain on other four |
| --- | ---: | ---: | ---: | ---: |
| 160329 | 1,078 / 1 | 4,202 / 4,312 (97.45%) | .01006 | .00066 |
| 165758 | 1,076 / 3 | 4,166 / 4,304 (96.79%) | .01076 | .00095 |

Energy passed the 60% check in both files, with each channel above 96%. Spacings gained slightly on every held channel, far short of the planned .005 average. Energy is suitable for locating a transient in these clips. Reverberation, equipment, other species or a mixture could create it. Neither its origin nor the interpretation of the proposed spacings is established.

A separate calculation read the corresponding tables in all.tar and the standalone 6 March audio. It reconstructed the filters section by section and used FFT autocorrelation. All 2,155 individual primary contrasts agreed within rounding, as did both later checks. These are repeated measurements on two dates from potentially one deployment. A decisive next check would compare the two proposed spacings with blinded pulse labels from independently located animals.
