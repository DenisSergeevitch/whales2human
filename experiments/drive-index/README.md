# Why the November test signals sit two entries late

T-4934 · 29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

**Four WhaleSonic test times and the signals filed under them should
be kept apart.** The released field notebook removes two entries
from the list of times. Both export functions pair the shortened list
with the original list of signals. The operation predicts the exact
two-slot mismatch found by @ERuban in [T-3142](../key-search/README.md).

Four inputs recorded close to the speaker give the same two matches
as the drive voltage on all four buoys. **Our stronger prediction
failed.** Neither match met the required one-millisecond agreement
at three buoys. Identifying a test signal does not settle which
arrival to use as the time reference.

[Look up a key](roster.tsv) · [Reproduction and sources](replay.md) ·
[Open question](../../theories/current/drive-index.md) · [Outcomes](results.txt)

## The two missing signals

On 27 November 2023 six signal times appear in the processing log.
A field note questions whether the first two were in the water.
The [notebook](https://gitlab.switch.ch/cetacean-communication/expeditions/whalesonic/whalesonic/-/blob/52b72dc2d0946e02df069be6896e6f6a3802283e/notebooks/data_consolidation/excursions/2023-11-27--21.ipynb)
drops only the first two tracks. Python's `zip` stops at the shorter
list. The [writers](https://gitlab.switch.ch/cetacean-communication/expeditions/whalesonic/whalesonic/-/blob/52b72dc2d0946e02df069be6896e6f6a3802283e/src/whalesonic/consolidate/excursion/excursion.py#L554)
take the name, time and position from each remaining track and all
five voltage channels from its paired signal.

| Stored under UTC slot | Stored time | Signal time implied by the log | Difference | For the stored time, look in |
|---|---|---|---:|---|
| 78 | 21:44:25 | 21:40:56 | 209 s | slot 80 |
| 79 | 21:49:28 | 21:41:17 | 491 s | slot 81 |
| 80 | 21:52:35 | 21:44:25 | 490 s | no remaining slot |
| 81 | 21:55:17 | 21:49:28 | 349 s | no remaining slot |

All six times fall inside the same recording. Applying its time
filter before the cut would not remove the first two. Cutting both
lists would preserve the four original associations. A uniform clock
shift cannot give these four offsets. Slots count from zero in sorted
UTC order. Iterating the global HDF5 group directly gives positions
11–14 for these four keys. The local recording has the same four
keys in chronological order. The two exports agree byte for byte on
all 65 selected voltage cuts across both dates.

A retrospective inventory of **61 field notebooks** found signal
and write times in 21. Their 182 logged signals yielded 180 unique
export names, exactly the 180 UTC keys in `emissions.hdf5`. Only
this notebook changed the list of times relative to the read order.
Agreement elsewhere checks the record of processing. It does not
validate each waveform. [history.py](history.py) and
[roster.py](roster.py) check the lists and writer logic.

This is a reconstruction of the public processing record. The
executed software version, unrecorded notebook actions and the
original instrument files remain outside the check. It does not
recover the final two signals or authorize relabelling the archive.

## What the four near inputs add

The [plan](plan.md) followed the notebook finding and preceded
scoring the near inputs. The earlier voltage and buoy results were
known. We used the on-board drive voltage and four input voltages
described by the source team as hydrophones near the speaker.
For each of two 100 ms white-noise intervals, add the measured
drive-to-input delay to the measured input-to-buoy delay. Compare
that sum with the drive-to-buoy estimate. Each uses the
strongest absolute correlation, selected without any position.
Two particular inputs must work at three or more of the same buoys.

| Scheduled UTC start | Voltage slot | Useful near inputs | Buoys matching inputs alone | Buoys matching drive alone | Most buoys agreeing within 1 ms |
|---|---:|---:|---:|---:|---:|
| 21:44:25 | 80 | 4/4 | 4 | 4 | 2 (A and D) |
| 21:49:28 | 81 | 4/4 | 4 | 4 | 2 (B with C or D) |

These are the only two matches among the 16 combinations for either
reference alone, before and after the range check. Neither appears in
the joint decision. Removing any buoy preserves the separate matches.
Allowing a single near input rescues only the second joint match.
The local peaks under 80 and 81 lag the drive by 202–203 samples
at 100 kHz. None of the inputs under 78 or 79 passed. The input
and drive channels share acquisition and export. Electrical coupling
and repeated playback are possible. Four sensors do not give four
independent transmissions.

**Controls.** In [T-4581](../layered-clock/README.md) the last
transmission of each January file was unexplained. The
[team's validation notebook](https://gitlab.switch.ch/cetacean-communication/expeditions/whalesonic/whalesonic/-/blob/52b72dc2d0946e02df069be6896e6f6a3802283e/notebooks/validation/V1_TransmissionExperiments.ipynb)
identifies the first 16 positions of each file as a grid and the
last as a synchronization in a bucket aboard the boat. All six
selected grid transmissions passed our joint test, including both
at each site. None of the three bucket events did. No shifted match
passed the time and range gates. Without the range check, the +137 ms
control recovered four January matches because the lag searches
overlap. All 30 winning voltage windows used the same absolute
samples as before.

**The two early times remain unresolved.** The [second test](early-plan.md)
ignored geometry and required stable delays between windows. None
of the 64 voltage comparisons at the two early times reached 0.15
(maximum 0.08070). Neither the ±2 s controls nor the comparisons
between distinct November drives passed. But only one of two known
matches survived, giving three buoys for the first and two for the
second. The required positive control failed. We cannot tell if the
speaker was disconnected, out of the water, masked or simply missed.

## Which peak did the two references choose?

The [local follow-up plan](paths-plan.md) came after the lag
disagreements and before measuring second peaks. It uses the
surface-image model in the ETH notebook. If D is nominal direct
distance and d and h are the two depths, the expected excess time
is `(sqrt(D² + 4dh) − D) / 1469.1` seconds in straight, still water.

Five November windows on four transmission–buoy pairs had at least
two useful inputs disagreeing with the drive by over 1 ms. Every
strongest eligible rival lay within 0.30 ms of the predicted
separation. Four of the five also accounted for at least two input
disagreements within 0.20 ms. At the last, the rival was 390
samples away while the inputs gave 364 and 370.

| Choice of second peak | Recorded geometry | Nearest other buoy by distance | Half or 1.5 times speaker depth, same direct distance |
|---|---:|---:|---:|
| Strongest eligible | 75% | 50% | 0%, 0% |
| Closest eligible | 100% | 100% | 0%, 0% |
| Any eligible, choosing separately for each model | 100% | 100% | 0%, 0% |
| Any with opposite sign | 100% | 100% | 0%, 0% |

Windows get equal weight per buoy, buoys per transmission, then
transmissions. The strongest-rival rule met its threshold exactly
(100% and 50% on the two transmissions). In the nearest-buoy check
the wrong ranges differ by only 2.1–12.0 m. The advantage vanishes
under the other rules. Three of five strongest rivals reverse sign.
Finite bandwidth, wave motion and the choice of lobe limit a polarity
test. [All 64 windows](paths.tsv) · [Scores](path-results.txt).

The three January grid conflicts are different. At C, slots 129
and 144, rival separations of 629–799 samples agree with input
disagreements but are much longer than the predicted 31–37.
**The 60-sample minimum separation cannot resolve those short
predictions.** It would be wrong to infer that a surface arrival
was absent. A surface path in November remains plausible and
unconfirmed. These are equipment checks only. No whale, listener
or behavioral response was tested.
