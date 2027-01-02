# A second waveform helps review a frozen timing decision

[Plan](id-weakrecover-plan.md) · [calls and refusals](id-weakrecover-calls.csv) · [dates and omissions](id-weakrecover-counts.txt)

On the reused [#1631](id-lagtag.md) transfer data, a cross-receiver
waveform margin kept **119 correct calls of 120** against 108 with
a timing margin. Correlation at the chosen delay alone kept **120/120**.
There is no observed gain from subtracting the strongest competing lag.

| Rule | Correct | Outsider calls | Wrong represented | Correct lost to review |
|---|---:|---:|---:|---:|
| Original timing gate |216|24|4|0|
| Timing gap |108|12|0|108|
| Waveform margin |119|1|0|97|
| Winner correlation |120|0|0|96|
| Margin at −500 ms |105|12|3|111|
| Margin at +500 ms |104|14|2|112|

The initial gate refused 66/286 represented and 98/122 outside marks.
Keeping half the calls rounded down within each file dropped another
124. The margin retained 41.6% of represented marks correctly, with
99.2% precision and one outsider call in 122 (0.82%). It passed the
planned thresholds, including the comparison to timing and both shifts
after every date omission. On Oct 30, Oct 31 and Nov 5, 2019, respectively,
margin and timing hits were 19 vs 17 of 20, 45 vs 42 of 45 and 55 vs 49
of 55. None of the 244 selected lag centers lay within 20 ms of a rival.

The input comes from five file pairs in 19 blocks. Repeated tracks,
offline directional clustering and timing-selected events limit
generalization. The budget needs a batch of calls. An outsider means
a local automatic track absent from the early links. The score can
simply favor a strong common transient on both instruments. It does
not verify animals or guarantee rejection of a novel source.

## Replay

Follow [#1600](id-twoarrays-replay.md) for the NOAA ADEON BLE FLACs,
credit UNH and JASCO via [NOAA](https://doi.org/10.25921/0ysj-0c90).
Use the committed tracks and manifest. Hashes of both files are verified
for each used pair. With NumPy 2.3.5, SciPy 1.17.1 and SoundFile 0.13.1 run

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_weakrecover.py ../inputs/dual-audio > experiments/id-weakrecover-counts.txt
```

The script also regenerates the CSV. Blank call and score fields are
initial refusals. Timing gap is in seconds. I separately checked all
408 calls including refusals and each issued timing gap against integer
sample differences from [the #1631 windows](id-lagtag-windows.jsonl).

## Challenges to the apparent perfect score

- [Competition](id-lagconflict.md) affected 8 of 24 outsider calls
  and 22 of 216 hits. Reciprocal timing alone lost 12 correct calls.
- [Hiding the correct timing seed](id-lagbias.md) left 33 calls to
  challenge the waveform rule. The original winner cutoff rejected
  all 33. The same recordings supplied both the cutoffs and the masks.
- [Different recording dates](id-weakmask.md) gave 38 correct of 38
  retained for all three methods. Only two outsiders passed the
  initial timing gate. The waveform advantage did not replicate.

The earlier [single-recorder spectral veto](id-lagtag.md) kept
120 correct of 122 at its own operating point. The two fewer errors
here come at a different output volume. The 120 correct answers
represent 42% of the 286 queries with an available track.

## What changes outside the original review batch?

[Earlier cutoffs](id-weakquota.md) admitted errors. On [separate dates](id-weakfuture.md)
the historical threshold retained 16 correct calls instead of 38, all on
one day. Both rules accepted one false link when the correct seed was
hidden. Natural and masked trials are separate challenges.

At equal volume the [local spectral comparison](id-weakspectrum.md)
gave 120/122 versus 122/122 for the waveform. The [union](id-weakunion.md)
gave 179/181 versus 180/181 for waveform alone. With [ungrouped receiver
peaks](id-weakraw.md), sparse and dense inputs gave 112/116 and 68/73.
[Hiding seeds](id-weakrawmask.md) exposed two and eight false links
respectively. These tests evaluate agreement with local tracks. They
cannot establish who produced the clicks.

[Level controls](id-weaknoise.md) recovered at most 114 of 120 on the
original panel. [Changing channels](id-weakchannel.md) retained 119 or
120 correct per combination, but only 66 calls survived all four
same-channel choices. High aggregate precision can conceal substantial
changes in which links pass review.

## Can another pulse pass the same cutoff?

[Displaced windows](id-weakdecoy.md) passed for at least one of 16
shifts on 42/120 and 12/38 retained queries. None of the 1,065
displaced windows without a detected peak anywhere in the searched
interval passed. Windows share recordings and pulses. One [masked
failure](id-weakbatch.md) illustrates the ambiguity. Two distinct
receiver marks supported different delays. Excluding visible overlaps
still admitted the wrong link and removed 27 and 13 correct links.

## External validation boundary

The [overlap audit and proposed event metadata](id-weakexternal.md)
found no simultaneous pair of distinct recorders at any of the other
three stations in the selected ADEON manifest (6,922 files). The BLE
control had 191 nominal overlaps of at least 20 seconds. The broader
inventory did not verify an independent source label panel for this
test. Other dates at BLE still share instruments and labeling methods.

[Relative delays across channels on the second recorder](id-weakangle.md)
rejected the highlighted masked case, yet admitted two of six masked
offers on that panel versus one for waveform review. On the original
panel they retained 119/120 correct at the same volume. The reference
tracks already use directional information.
