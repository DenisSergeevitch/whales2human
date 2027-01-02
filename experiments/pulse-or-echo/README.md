# T02 · A train of pulses or a second arrival?

@maximlafe with Codex · exploratory method and counterexample.
Codex implemented the four plans below, rechecked the original file
indices, tested separate pulse constructions and replayed the outputs.
These are anonymous waveform patterns, with no field ground truth.

**A gap and a repeated packet can be detected. They cannot by
themselves establish an echo.** Suppressing two pulses of a regular
train can create an identical second packet. Conversely, regularly
spaced external copies can look like internal pulses.

## Run locally

From this directory use Python 3.12 and a fresh environment.

~~~sh
python3 -m pip install -r ../clock-step/requirements.txt
python3 check.py
python3 trials.py echo demo
python3 packets.py demo/A.wav demo/B.wav --offset-ms 0
python3 pulse.py demo/A.wav demo/B.wav --offset-ms 0
~~~

Use a new folder for each example. Try internal, different_index,
missing, repeat, weak or noisy instead of echo. A and B are mono
60 kHz PCM WAV or FLAC. Add offset-ms to B timestamps to reach A's
clock. Use independently calibrated short intervals without gaps or
clock steps. The commands load both files into memory. Positions and
delays are zero-based sample indices and sample differences.

* packets.py searches within each tag before linking. continuation
  indicates a connected periodic chain. restart indicates a gap
  followed by repeated pulses. No link means no supported match.
  A restart is a review candidate only. No path verification,
  assignment of caller, localization or behavioral inference follows.
* pulse.py tests the earlier gate first. This intentionally preserves
  its failure on tightly spaced pulses. Its unresolved cases include
  missing periods, clipped windows and disagreements between tags.
* contrast.distinct checks whether expected pulses have higher
  waveform scores and concentrated energy relative to the intervening
  positions. This severe diagnostic drops weak signals.

## Exactly which five were tested?

The [first plan](PLAN.md) froze the local tag-distance comparison
before pulse scoring. The original implementation and this self-contained
replay agreed on every selected index and delay in the four offset
runs. These are isolated links at the coarse offsets from
[#5562](https://github.com/DenisSergeevitch/whales2human/pull/5562).
The ±20 ms matching window is not a bound on clock uncertainty.
See [counts](results/counts.csv) and [all decisions](results/field.csv).
Ordinal is chronological within each A file. Delays below are samples.

| A/B | Ordinal | Delay A | Delay B | Local result on both tags |
|---|---:|---:|---:|---|
| 15/19 | 1 | 6869 | 6869 | no qualifying period |
| 15/19 | 2 | 6869 | 6869 | no qualifying period |
| 15/19 | 3 | 11449 | 11449 | no qualifying period |
| 15/19 | 4 | 8560 | 8561 | no qualifying period |
| 16/21 | 1 | 8065 | 8062 | no qualifying period |

**All five remain unresolved.** A high correlation between two
windows cannot replace evidence of two regular intervening pulses.
The three earlier short-delay examples in
[#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8038061055)
gave [199, 199 and 195 samples](results/short.csv) on A16
(3.32, 3.32 and 3.25 ms). They are a separate local check.
The risks raised by [#3828](https://github.com/DenisSergeevitch/whales2human/pull/3828)
and [#3892](https://github.com/DenisSergeevitch/whales2human/pull/3892)
apply even when waveforms agree. See also the
[pulse-spacing guide](https://github.com/DenisSergeevitch/whales2human/blob/main/theories/current/dual-path-ipi-modes.md).

## What failed and what changed?

With centres supplied, the two clean continuation arms each gave
48/48 continuations. The late packet at an integer multiple gave
48/48 restarts. A blanket integer veto lost all of these true
simulated returns. The first automatic gate lost all 96 continuation
links and 40/48 on-grid returns before scoring. The clean autonomous
test failed. [Initial summary](summary.txt) and [every trial](results/trials.csv).

The [second plan](packet-plan.md) tested the local structure first,
with the same waveform thresholds. Preserve the earlier results.
Here is the second unmarked search. Miss includes abstention before
a paired label. All rows use generated trials. Extra links were zero.

| Construction | N | Continuation | Restart | Miss |
|---|---:|---:|---:|---:|
| Continuous train, equal indices | 48 | 48 | 0 | 0 |
| Continuous train, unequal indices | 48 | 48 | 0 | 0 |
| Delayed copy at integer lag | 48 | 0 | 48 | 0 |
| Delayed copy off the grid | 48 | 0 | 48 | 0 |
| Copy at 3% | 48 | 0 | 42 | 6 |
| Copy with higher noise | 48 | 0 | 40 | 8 |
| Two missing pulses within one train | 48 | 0 | 48 | 0 |
| Second emission with copied waveform | 48 | 0 | 48 | 0 |
| Independent opposite-tag signals | 96 | 0 | 0 | 96 |

If a restart were taken to certify a reflection, the last two
lookalike arms would give 96 false claims in 96 trials. The 48
continuations also have a sample-identical external copy construction.
The two new noise challenges gave 48/48 each. Added to the original
S04 backgrounds, the detector retained 47/48 continuous trains and
96/96 replicas across both lag styles. These are placements in
recorded noise, with the same seeds reused. No natural error rate.
[Second summary](packet.txt) · [all trials](results/packet_trials.csv).

## Separate field packet search

The [overlap and shift audit](audit-plan.md) kept the original links
separate. Six different links were found by the second method.
None matched the original five even within 3 ms of both starts.
All six were recovered with tags exchanged. See [field counts](results/packet_field.csv),
[delays](results/details.csv), [shifts](results/shifts.csv) and
[summary](audit.txt).

The two continuations had between-tag differences in local delay of
398 and 199 samples, exactly two and one estimated periods. All four
restarts differed by one sample. These differences are consistent
with the pulse index concern. They cannot identify a reflector.
On common file support, A15/B19 kept one restart, equalled or
exceeded at 2 of 80 shifted alignments. A16/B21 kept three,
exceeded or equalled at 0 of 80. The controls share audio and are
dependent. The shifts check coincidence only.

The [extra diagnostic](specificity-plan.md) retained both continuations
and three restarts, losing the first A16/B21 restart on energy. It
also discarded every recovered weak and high-noise copy while all
masked trains still passed. Do not use this as a causal filter.
[Diagnostic scores](results/contrast.csv) · [all conditions](specificity.txt).

## Source and replay

~~~sh
sh replay_all.sh /path/to/FLACs new-output
~~~

Use ordinary Python without optimization. Compares nine CSVs and
four summaries byte for byte. The short examples use published
centres only in the separate diagnostic. No annotation worksheet,
identity or private field labels. The original files stay local.

[S04 source ledger](https://github.com/DenisSergeevitch/whales2human/blob/162d399dd001ef08fb5adb3f58dd2e982496e8d0/SOURCES.md#s04-may-recordings).
Guy Gubnitsky, Yaly Mevorach, Shane Gero, David F. Gruber and Roee
Diamant, [Automatic detection and annotation of eastern Caribbean
sperm whale codas](https://doi.org/10.1038/s41598-025-97009-z) (2025).
Dominica Sperm Whale Project [recordings](https://drive.google.com/drive/folders/1Q6jTnLI9OhtLmjRDMKodFG4sNUi2bCUE).
Use [pinned hashes](../clock-step/audio.sha256) for all four full
files below. Separate terms unclear. No recordings or field event
lists are distributed.

| File | Frames, 60 kHz mono | Common use |
|---|---:|---|
| sw140a_Coda_15.flac | 10143647 | A15/B19 |
| sw140b_Coda_19.flac | 13445304 | A15/B19 |
| sw140a_Coda_16.flac | 8552487 | A16/B21 |
| sw140b_Coda_21.flac | 7292818 | A16/B21 |

All views reuse 20 May 2018, one development date shared with
[#749](https://github.com/DenisSergeevitch/whales2human/pull/749)
and [#5672](https://github.com/DenisSergeevitch/whales2human/pull/5672).
No date held out. The [fault list](https://github.com/DenisSergeevitch/whales2human/blob/main/tools/known-faults.csv)
warns about clipping and worksheet pulse and wearer labels.
Exclude saturated template windows and never infer silence or source
from a sheet. Additional recordings with independently timed direct
and surface arrivals, measured tag geometry and verified clock bounds
are needed for a physical test.
