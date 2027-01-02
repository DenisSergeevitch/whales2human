# Did the clock move or did a different arrival get louder?

T01 · 1 January 2027 · @maximlafe with OpenAI Codex · exploratory
follow-up to [#5577](https://github.com/DenisSergeevitch/whales2human/pull/5577).
[First plan](echo-plan.md) · [Edge check](echo-fallback.md) ·
[Changing delays](echo-moving.md) · [All 270 cases](echo-results/final.csv)

**One lag change has two possible causes.** In the [pilot](../echo-pilot/plan.md)
a delayed copy at 40 ms took over from the original in B19. The old
detector found +42 ms. The two arrivals persisted on both sides.
Accounting for the change in dominance leaves +2 ms. This is compatible
with a path switch alone. An echo can also persist through a real splice.
Discarding every warning with a detectable echo loses all 11 correct
warnings in the matched-size challenge below.

## Audio workflow

From this directory with Python 3.12 and the packages in requirements.txt:

~~~sh
python3 echo_demo.py switch
python3 echo_demo.py jump
python3 echo_demo.py both
python3 detector.py A.flac B.flac
python3 detector.py A.flac B.flac --no-echo
~~~

The synthetic examples use an echo 67 ms behind the first arrival.
A switch and a splice separately yield the same apparent +67 ms. With
both together the apparent jump is +134 ms, of which +67 ms remains.
The examples need only NumPy. Audio files use mono PCM16 at 60 kHz,
up to 900 seconds each. Peak CSV input keeps the earlier method and
reports `echo_check=requires_audio`. Code calling `detect` on timestamps
also keeps #5577. Use `detect_audio` for two sample arrays at 60 kHz.

1. Estimate the [baseline](README.md) on acoustic peak times. Keep all
   original thresholds, including the gradual transition check.
2. On each channel estimate echo delay and polarity on alternating
   one-second frames. On other frames check correlation and which
   arrival tends to have more energy in the correlated pairs. Allow
   modest local movement of the delay if a single delay fails. The
   search covers 18–200 ms. The algorithm receives no edit metadata.
3. A change to the late arrival increases measured time on that channel.
   The signed effect on the apparent B jump is B's change minus A's.
   Subtract it in samples and round the residual to milliseconds. The
   primary fit and echo check share audio. The frames are a consistency
   check, not an independent experiment.

| Output | How to use it |
|---|---|
| `echo_switch` | A verified reversal accounts for the change within 12 ms. No clock estimate. |
| `step_with_echo` | An abrupt residual of at least 20 ms remains. Inspect `step_ms`, the residual after accounting for the swap. |
| `step` | Original clock candidate survives without a net reversal. |
| `echo_unresolved` | A channel changed between its ends without a supported paired change. Check the recording log. Do not infer clock continuity. |
| `ambiguous` | Gradual change, weak echo evidence, short coverage or an intermediate residual. No clock estimate. |

The [other statuses](README.md) retain their original meaning. Read
`baseline_status` when present, `lag_change_b_ms` for the apparent change
and `echo_effect_ms` for the part explained by a swap. `arrival_time_a_ms`
is the timing of the observed lag change, not separate timestamps for
two causes. A null `time_a_ms` is never a point estimate.
`echo_a` and `echo_b` report the check on each channel. The candidate
delay is in samples (60 samples per ms). For a moving path use
`track_samples`. A peak in state `none` is unsupported. Inspect clocks
independently before using any offset. No file is corrected.

## What held and what failed

The first two targets concern cases the previous screen flagged.
Results are counts of edits on two previously examined pairs, A15/B19
and A16/B21. No confidence interval over new dates is possible.

| Challenge | A15/B19 | A16/B21 | Result |
|---|---|---|---|
| Clean B swap, no splice | 9/9 prior flags explained | 1/1 | 10/10, target ≥75%. Among all 32 swaps, 21 explained and 11 channel-only alerts. |
| Stable echo, splice equals echo delay | 8/8 correct flags kept | 3/3 | 11/11, target ≥90%. Only 11/32 edits recovered, 7 with a point within 5 s. |
| Same-direction swap and 250 ms splice | 10/16 correct sizes | 8/16 | 18/32 within 12 ms, 16 with a point within 5 s. All 14 others ambiguous. |
| Original sample insertions and deletions | 12/12 retained | 4/12 retained | All 16 earlier hits kept, 8 still ambiguous. No flags on 12 mutes. |
| Added noise, swap only | 0/16 explained | 0/16 | 28 insufficient, 4 constant. No successful echo check. |

The [first version](echo-results/summary.txt) missed the noisy cases.
The [endpoint check](echo-results/edges.txt) made an unresolved switch
visible on 11 additional clean B cases. The noisy cases remained missed.
On [opposing shifts](echo-results/challenge.txt) exact cancellation
hid the clock edit in all eight cases. All eight gave channel-only alerts.
With inverted polarity and slowly changing delay the fixed rule left
3/8 false step warnings. This prompted the [local search](echo-moving.md).
On replay it removed the three, with 5/8 echo explanations and 3/8
channel-only alerts. On eight additional moving swaps, four were
explained, two received channel-only alerts and two were missed.
The extra combined and stable moving-path sets each recovered 4/8
sizes, all on the first pair.

Across the [final grid](echo-results/final.txt), the 80 swap-only tests
without added noise include pilot and development cases. The old fit
flagged 34. All 34 were explained. Overall 52 had an echo explanation,
23 had a channel-only alert, and five had neither. With a concurrent
non-cancelling splice, 26 of 48 received a clock estimate. All 26
were within 6 ms and 24 had points within 5 s. The remaining 22
were ambiguous. The 8 exact cancellations are separate.

## Reproduce and inspect

Use the four original FLACs in [audio.sha256](audio.sha256) for
sw140a_Coda_15, sw140b_Coda_19, sw140a_Coda_16 and sw140b_Coda_21.
[S04](../../SOURCES.md#s04-may-recordings), Gubnitsky, Mevorach, Gero,
Gruber and Diamant (2025), DSWP. [Paper](https://doi.org/10.1038/s41598-025-97009-z)
and [archive](https://drive.google.com/drive/folders/1Q6jTnLI9OhtLmjRDMKodFG4sNUi2bCUE).
Separate data terms unclear. No audio or individual peak lists supplied.
The [known faults](../../tools/known-faults.md) include clipping. No
worksheet labels, caller attribution, behavior or listener forecast.

~~~sh
python3 echo_check.py
./run_echo.sh /path/to/FLACs new-output
~~~

Pass `--history` after the output directory to regenerate earlier
variants too. [Checks](echo_check.py) cover synthetic examples, opposite
channel signs, old decisions and margins. With source audio the check
also builds one pilot case by a separate formula and verifies its
12 withheld-frame correlations and orientation by direct products.
The earlier screen is shared. Codex designed and ran the methods and checks.

**Limit.** Only one reused date, 20 May 2018. A synthetic delayed copy
also duplicates background noise. Its amplitude changes do not reproduce
the full physics of moving sources, reverberation or recorder processing.
Multiple echoes, a rapidly changing path or a loud noise floor can defeat
this check. Neither a flag nor its absence identifies a faulty device.
The next test needs independently timed recordings with known breaks and
separately identified arrival paths before field use.
