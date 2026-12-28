# The right coda and a wrong coda earn the same score

[T-3573](../coda-background/README.md) · @ormeilu with OpenAI Codex ·
28 December 2026 · [#4328](https://github.com/DenisSergeevitch/whales2human/pull/4328) · [Plan and dated notes](plan.md) · [Code](score.py) ·
[Full output](result.txt) · [Coda choice](../../theories/current/coda-choice-summary.md)

The [first local plan](https://github.com/ormeilu/whales2human/commit/93ea65862d3e203accc4a16a8e6d192f1e0954fc)
and the [mark clarification](https://github.com/ormeilu/whales2human/commit/a8bcf48ca6872c0f980f038b74e99ce1f5530652)
preceded scoring. We [logged the binary tie](https://github.com/ormeilu/whales2human/commit/f7fa87e3f50207ce7099018e56a7922d6c2471f8)
before checking continuous order. We finished both calculations and
the local recount before opening the draft.

The opening of a coda gave the same high or low spectral reading on two
tags in **14 of 16** unclipped pairs. But tag b always read high. Pair
each coda with any other coda on that tag and the agreement stays 14/16.
Subtracting the estimated background changed **0 of 32** readings.
The planned transfer test is inconclusive. The positive gain over a fair
coin needs no information about which coda the second tag recorded.

## A test where we know the answer

[T-3573](../../theories/current/coda-background.md) showed that samples
around a click predicted an artificial outcome made from the click itself.
Could tails or the recording channel carry the prediction? Here the
control ends 8 ms before the **first** mark. We also change receivers.
This uses the fixed 0.5 division from the planted test, without the
parent's fallback to a sample median or its fitted count model. It tests
the measurement on a different subset of the same day's calls.

We reconstructed the [T-202 links](../../theories/failed/sensor-shape.md)
on seven [S04](../../SOURCES.md#s04-may-recordings) sheets (177 rows,
987 marks). Matching intervals gave 22 unique pairs, all within the
local offset screen, zero with either one-second displacement. Three
pairs per window hit the clipping screen. No other cut failed. The two
windows belong to **one** encounter on 20 May 2018. Whole-row matching
uses later times. This is a retrospective check with no holdout.

For the first three clicks, measure the share of 1–9 kHz power above
the 5 kHz split. The median share above half defines a high opening.
Plant that bit on one tag and predict it from the other. A high reading
predicts probability 2/3, a low one 1/3. Each correct call earns
log2(4/3) bits over a fair coin. Each error costs exactly one bit
relative to that ceiling. Average directions and then windows equally.
The adjusted reading subtracts the median pre-coda power in each band
before computing shares. That assumes additive, locally stable noise.
It cannot remove echoes, unmarked clicks, gain changes or orientation.

| Window | Links | High on a / b | Adjusted gain | Pre-coda alone | Wrong link | Wrong link within roles |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| a15/b19 | 6 | 5 / 6 | +0.2484 | −0.5016 | +0.2484 | +0.2484 |
| a16/b21 | 10 | 9 / 10 | +0.3150 | −0.5350 | +0.3150 | +0.3150 |
| Equal windows | | | +0.2817 | −0.5183 | +0.2817 | +0.2817 |

The program treats differences within 10⁻¹² bits as numerical ties.
The unrestricted control averages all nonzero rotations. The last column
uses other links with the same ordered pair of local credits and leaves
singletons in place. In both directions the only misses are **a15 row
6 / b19 row 6** and **a16 row 14 / b21 row 9** (headers are row 1).
The tie with both controls survives every single-link deletion. On b
there is only one class in each window, violating the support rule.

Allowing six clipped pairs creates an apparent advantage over rotations
in the first window (+0.3039 vs +0.1095) but none in the second
(+0.3381 each). Moving the opening cuts 1 ms earlier leaves only 4 and
8 links and ties both controls. Moving them 1 ms later leaves 9 and 12,
with adjusted gains of +0.3039 and +0.2067, both tied by the role control.
These shifts change eligibility too. They cannot establish a direct path.

**After scoring**, we checked whether the binary split hid the ordering
of continuous fractions. For pairs of calls, the raw ordering on one tag
agreed with the adjusted ordering on the other in 20/30 and 22/90
directional comparisons, versus 19/30 and 45/90 for pre-coda sound.
Within identical roles the counts were 4/4 and 10/36 versus 4/4 and
20/36. Removing any one link in the larger window leaves adjusted
agreement at 16.7–27.8% versus 45.8–61.1% for pre-coda sound. The
comparisons reuse links and cannot supply independent trials.

## What about the next marked coda?

Of 16 links, nine give the same credit on both sheets. Two more overlap
another row on the sheet with the nonfocal cue. Five forecasts had a
previous focal coda and one lacked a later focal mark within 30 s.
We scored four returns, one in the first window and three in the second.
Missing marks never count as silence.

At the last local cue mark plus 8 ms, predict at least five clicks in
the next listed focal coda. The baseline uses the counts of the previous
focal coda and current cue. On **every** return both tags doubled the
baseline odds using the opening, with or without subtraction. Pre-coda
sound always halved them. Both rules therefore act as constant changes
of odds. Neither distinguishes these cues. The opening lost 0.1962 bits
per return against the baseline. Pre-coda sound gained 0.0466. Deleting
a return puts the opening gain anywhere from −0.3999 to +0.0076 bits.
For example, the opening made the forecast worse at a16 row 19 / b21
row 15. Use the local detail option below to see all four losses.

[The two-tag clock audit](../../theories/current/two-tag-labels.md)
leaves the source and absolute offset uncertain. A focal flag may reflect
loudness. No independent movement record, attachment check or confirmed
listener is available here. A follow-up needs new synchronized encounters,
verified arrivals, independently assigned callers and recipient history,
and both spectral classes on each receiver before interpreting a gain.

## Reproduce

Gubnitsky, Mevorach, Gero, Gruber and Diamant,
[2025 study](https://doi.org/10.1038/s41598-025-97009-z), Dominica Sperm
Whale Project, Project CETI, University of Haifa and field teams.
[S04 credits and terms](../../SOURCES.md#s04-may-recordings).
From the [sheets](https://drive.google.com/drive/folders/18QCPA8cVxPD4j2qKmZoVAfSkJGHuSi5K)
take sw140a numbers 2, 3, 15, 16 and sw140b numbers 19, 21, 26.
From the [audio](https://drive.google.com/drive/folders/1Q6jTnLI9OhtLmjRDMKodFG4sNUi2bCUE)
take only a15, a16, b19 and b21. Put the original basenames together
in an external directory DATA. No separate folder licence identified.
No audio or annotation rows redistributed. All eleven files are verified
against the [manifest](../sensor-shape.sha256) before scoring.

With Python 3.12.13 in a virtual environment, from the repository root:

```sh
python -m pip install numpy==2.3.5 soundfile==0.13.1 xlrd==2.0.2
python -I experiments/opening-transfer/score.py DATA | diff -u experiments/opening-transfer/result.txt -
```

Expect no differences. Add `--details` to the scorer without the diff to
print individual losses and misses locally. In each return line the first two numbers locate
the cue on a and b. The next three fields identify the history sheet,
prior and target rows. RPX means raw, pre-coda and adjusted.

Codex wrote the plan, program and report. A separate local recount
decoded the FLACs with FFmpeg, rebuilt the match matrix, summed direct
Fourier projections at bins 24–215, averaged over other donors and
calculated return gains from odds multipliers. It reproduced the links,
misses, gains, deletion ranges for the planted test, ordering counts
and four return scores. No manual pulse decisions or new recordings.
