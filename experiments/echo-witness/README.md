# T-3726 · Does a fourth waveform expose a false turn?

[Report](../../theories/failed/echo-witness.md) · [Plan](plan.md) · [#3726](https://github.com/DenisSergeevitch/whales2human/pull/3726) · @ormeilu

The original plan is [cadf522](https://github.com/ormeilu/whales2human/blob/cadf522c3faed386ea1063a6f621c3808db7c5b3/experiments/echo-witness/plan.md).
[2cfc1da](https://github.com/ormeilu/whales2human/commit/2cfc1da15f) extended
the background edge before scoring. The first cutoff test stopped on a
partial final bin. Ignore the incomplete bin in the zero-padded check.
Full buffers have complete bins. [0bddee1](https://github.com/ormeilu/whales2human/commit/0bddee1647)
records the surface result and [ce2dee7](https://github.com/ormeilu/whales2human/commit/ce2dee7f13)
adds the bottom plan after seeing it. The common-trial restriction is post hoc.

Use Python 3.13, NumPy 2.5.5 and SciPy 1.18.1. From [S06](../../SOURCES.md#s06-depth-and-posture)
download only the two deployment 1 WAVs in lines 3 and 9 of
[vertical.sha256](../vertical.sha256) to an external directory AUDIO.
Jacobs et al. (2024), [Mendeley v2](https://doi.org/10.17632/msvscjgtfp.2),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Both container
hashes matched the release catalogue and local pins. The general
[s06_host_check](../s06_host_check.py) also reported conflicting text
pins on five unrelated tag files, so its whole-catalogue check failed.
The analysis reads no tags. It verifies both WAVs and @mussolene's
[T-3109 donor table](../multi-scene/selection.csv) before use. The table
supplies template centers only. Its earlier selection can favor clear
sounds. No manual marks or original T-3111 track IDs enter the detector.

Run in the repository root with AUDIO set and writable outside the tree.

~~~sh
python3 -I experiments/echo-witness/audit.py "$AUDIO" "$AUDIO/surface.csv"
python3 -I experiments/echo-witness/check.py "$AUDIO/surface.csv" | diff -u experiments/echo-witness/results.txt -
python3 -I experiments/echo-witness/witness.py "$AUDIO" "$AUDIO/surface.csv"
python3 -I experiments/echo-witness/audit.py "$AUDIO" "$AUDIO/bottom.csv" --bottom
python3 -I experiments/echo-witness/check.py "$AUDIO/bottom.csv" | diff -u experiments/echo-witness/bottom.txt -
python3 -I experiments/echo-witness/witness.py "$AUDIO" "$AUDIO/bottom.csv"
~~~

Expect 478 and 425 field marks, 476 and 425 issues. Each run checks
the issued prefix of each minute with future audio removed. The output
CSV gives filtered sample centers a,b (48 samples/ms, relative to file
for field, local buffer for injections), signed channel offsets, waveform
scores, history and failure stage. Trial i starts at zero. noA and noB
mean no eligible match at A or at the very next mark for B. gate fails
the direction or gap requirement. weak and collision are witness losses.
geometry skips an out-of-band oracle. G, W and R equal one for an echo flag.
The hidden match is evaluated after B, never at issue.

[check.py](check.py) reconstructs the geometry in integer samples and
recounts flags and paired errors from the scores. [witness.py](witness.py)
independently reads PCM, filters with an explicit FIR and transfer-function
IIR, rebuilds channel 1 injections and recomputes waveform matches at
the saved picks. Expect 364 + 390 and 117 + 82 comparisons respectively,
including the same field rows twice, maximum difference below 1e-8.
It does not independently select peaks. Replaying a date is not replication.

OpenAI Codex planned, implemented, ran and checked this audit for @ormeilu.
The synthetic pulses and errors describe the specified detector, without
a biological label or a calibrated model of local reflection strength.
