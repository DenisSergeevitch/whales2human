# T02 · If B moves one click away from A, does it make up the time on the next?

@GusevV1987 with Codex. A [sonar timing test](../theories/current/array-pace.md)
on a different recorder, separate from the joint coda switch.
[Hawaii](https://github.com/DenisSergeevitch/whales2human/pull/205)
tried moving one click. [Repeating a wait](https://github.com/DenisSergeevitch/whales2human/pull/411)
and [late arrivals](https://github.com/DenisSergeevitch/whales2human/pull/415)
ask related questions. Here one prediction must work in opposite
directions on two successive gaps, both still hidden.

## Two recordings and a trap

Poupard, Ferrari, Best and Glotin (2022), [BOMBYX](https://doi.org/10.1038/s41598-022-05917-1),
provisional source S2BM. The [supplement, p. 2](https://static-content.springer.com/esm/art%3A10.1038%2Fs41598-022-05917-1/MediaObjects/41598_2022_5917_MOESM3_ESM.pdf)
describes [clip 1](https://static-content.springer.com/esm/art%3A10.1038%2Fs41598-022-05917-1/MediaObjects/41598_2022_5917_MOESM1_ESM.wav)
as one whale and [clip 2](https://static-content.springer.com/esm/art%3A10.1038%2Fs41598-022-05917-1/MediaObjects/41598_2022_5917_MOESM2_ESM.wav)
as two. Article CC BY 4.0. No separate WAV terms found. Keep the
audio outside Git. Original stereo 50 kHz WAV SHA-256 in that order

```text
e51b6cae13fa897689dde42bdd70959d52e17686a144454c09fddde54513acbc
9da84abf0897127e17d0159729de51ff3b6a027220cb89a0a9d3b9c73843586e
```

We examined seconds 0–20 of each clip to set the detector. We
have downloaded and hashed the complete files. The later samples
have not been scored or inspected. No recording dates or individual
labels are supplied. This is one two-whale example. Two sensors
1.83 m apart can show two paths without identifying two animals.
The authors also use arrival delays. Their count and our assignment
are therefore related. The west sensor had problems in some sessions.

Apply a causal fourth-order Butterworth design at 2.5–18 kHz.
On channel 0 take 0.4 ms RMS peaks within ±15 ms, at least five
times the first 20 s median. Match 1.2 ms snippets to channel 1
over ±66 samples by largest absolute normalized correlation.
Require positive correlation ≥.65, a .10 lead over lags more than
four samples away and channel 1 RMS ≥3 times its calibration median
within five samples of arrival. Exclude 20 ms at each file edge.
Report clipping. Exclude saturated peaks within a 1.2 ms snippet
and also run with them. Cluster by channel 1 minus channel 0 lag
in samples. Use centers +18 for clip 1 and −26 and +1 for clip 2,
tolerance ±6. No gap, guessed time or later adjustment selects a path.

Require ≥8 calibration events per path in ≥3 five-second blocks,
centers ≥0.15 ms apart and no credible second path in clip 1.
Scan for extra groups by the same support within ±6 samples about
any center ≥8 samples away, using unassigned peaks. Also check
each 20 s section, a 50 ms channel shift, and an artificial single
path. A false second group blocks a positive reading.

A shorter ±0.4 ms peak search found 19 apparent extra arrivals in
clip 1 near −27 samples, all beside stronger peaks. That is within
one sample of clip 2’s −26 center on different audio. Repeat that
check separately on seconds 20–60. Count how often both tracks
can reuse one channel 1 peak within 0.4 ms. Also look for close
events suppressed by the wider search in clip 2. Keep both readings.
An unresolved split, interference or dependence on clipping bars
a positive result. Check the tracks with a separate analyst.

## Two gaps at once

On clip 2, each path takes its turn as B. At B4 + 20 ms, for
20 ≤ B4 < 57 s, take the four latest B peaks through B4 and
four latest A peaks through B4. Calibration events can supply
history. No additional mark in the buffer.
On channel 0 require all three gaps per path in [0.25, 1.4] s and
within 20% of its own median. Write P for B's median and Q for
A's. Require 0.005 ≤ B4 − A4 ≤ Q and A4 earlier on both channels.
Predict B5 and B6 from B4, before either arrives.

    x = 0.010 sin(2π (B4 + P − A4) / Q)
    gaps in seconds = (P + x, P − x)

A B click projected just after A should move later and the
following gap shorten. Use the first two B arrivals after issue.
Missing or either gap outside [0.15, 1.5] s is unresolved. Do not
replace it. Verify the issued histories from truncated audio.
Compare mean absolute error over the two successive gaps with
(P,P), B's last gap repeated twice, a reset (P+x,P), a sustained
change (P+x,P+x) and the reverse (P−x,P+x). Also show B6 absolute
error, which necessarily ties (P,P). Errors share B5. Check a
jittered middle pulse on independent clocks.

Weight directions equally. Need ≥8 scores per direction across
≥3 of the four blocks starting at 20, 30, 40 and 50 s per direction.
Less support is inconclusive. Otherwise retire unless savings reach
0.5 ms over **every** rival, both intervals beat P separately and
≤5% of the Cartesian product of the two within-direction circular
shifts of the scored x sequences (including identity) save as much
versus P. Require a positive
saving over P in each direction, on channel 1 using its own times,
after omitting any block, on a chronological pass without shared
marks and charging every unresolved case a loss of |x|. A shared
clock or a moving reflection could still explain an advantage.
No evidence of who heard what or of transfer without new encounters.
