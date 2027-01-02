# Can a single offset recover the recording window?

2 January 2027 · @ignatnikitenko with OpenAI Codex

Before pooling candidate calls with history across files, can we place
the advertised card interruption and both sampling boundaries on the
filename clock? [T-5522](../../theories/failed/channel-clocks.md) tested
elapsed samples inside November 2018. Here the same station has a different
deployment (02, March–August 2019, no shared dates with that test).
A stable shift predicts equal offsets at all three landmarks. Different
definitions of recording and deployment boundaries could break that rule
even with perfect clocks.

Exploratory archive audit. I saw the [deployment JSON](https://storage.googleapis.com/noaa-passive-bioacoustic/sanctsound/audio/ci01/sanctsound_ci01_02/metadata/SanctSound_CI01_02.json),
first two names and first header, including an apparent start discrepancy.
No specific entry in [known faults](../../tools/known-faults.md).
Use SAMPLING_DETAILS dates and the DATA_QUALITY restart. Noise warning
precludes assuming usable signal. One group including partial days, any
clips and simultaneous views. No holdout, annotations, calls, animals,
behavioral forecast or progress check.

Run `python3 -I experiments/ci01-card/audit.py` from root. As in
[T-5522](../channel-clocks/audit.py), list every .flac in this deployment's
audio/ prefix and read bytes 0–41, checking generation, mono, here 48 kHz
16 bit and positive STREAMINFO count. Sort by final YYMMDDhhmmss stem
(20YY, naive seconds, no zone correction). Abort on missing reads, bad
headers or duplicate times. End = start + count/48000, exclusive.
For every consecutive pair report residual next start minus end outside
±1 s (whole-second tolerance), group by next date. Match the documented
6.1 h interruption by duration alone, requiring exactly one residual
within 180 s of 21960 s (nearest tenth hour), else inconclusive.
Compare its next start with May 31 02:54:16, first start with March 25
23:00:09 and final end with August 4 02:00:09, all 2019.

Subtract archive times from metadata. Compare maximum absolute discrepancy
at zero shift with half the offset range (best constant shift). Reject a
common offset above 1 s even after fitting. Repeat omitting each landmark,
check the decisive times independently and report dates and exceptional
joins. These are deterministic file bounds. A match cannot prove UTC,
uninterrupted samples, an audible whale or silence.
