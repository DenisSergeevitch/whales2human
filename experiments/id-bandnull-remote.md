# The two CETI22-027 tracks nearly coincide after a one-sample delay

The [Remote](../SOURCES.md#s62r-remote-codas) WAV identifies its first interleaved channel as **MixL** (iXML channel 1) and its second as **Track 1** (iXML channel 3). The file contains 38,217,638 simultaneous stereo frames at 96 kHz, signed 16-bit. The track names are consistent with a recorder mix and an input. The metadata and [prior receiver audit](third-pulse-views.md) do not establish microphone spacing, routing or independent hydrophones. Treating the tracks as independent receivers would be unwarranted.

[The separate 10 ms window check](id-bandstereo-remote.md) also stopped before scoring. It uses centered Pearson correlations, whereas the 2 ms results below use uncentered dot products.

## What the recording supports

The [planned](id-bandnull-remote-plan.md) fixed-gain zero-lag test failed its strong redundancy criterion. A gain of 0.219553 fitted on the first ten seconds left 16.26% of MixL energy unexplained on the next 388 complete seconds and 16.26% including the tail. Only 13.54% of complete held-out samples matched within two PCM counts. Pooled uncentered correlation was 0.96731 on the 387 blocks with a preceding held-out block and 0.00262 against Track 1 one second earlier. Across the entire recording 196,971 sample pairs were identical. MixL reached neither rail while Track 1 reached one of them 87 times.

The ±2 ms search found **Track 1 earlier by one sample (10.42 µs) on all 388 held-out seconds**. Median peak normalized correlation was 0.999964, minimum 0.992944. See [block results](id-bandnull-remote-blocks.csv). The following post hoc check uses that delay throughout, fitting a separate gain inside each reported window. These residuals are descriptive in-sample fits. Correlations use uncentered normalized dot products.

| Windows | Median zero-lag correlation | Minimum aligned | Median aligned | Median residual energy / MixL energy |
|---|---:|---:|---:|---:|
| 388 held-out seconds |0.988082|0.992943|0.999964|0.00007290|
| 453 nominal 2 ms pulse cuts |0.954162|0.999980|0.999998|0.00000496|
| 453 cuts 30 ms earlier |0.991296|0.998704|0.999921|0.00015888|

Local gains across seconds range from 0.221 to 0.393. Both channels are distinct at every nominal cut, with no repeated byte strings within either view. One nominal pulse and one shifted cut share coordinates before screening, accounting for the two repeated channel windows across views. Neither the absence of exact channel copies nor different gains demonstrate independent views.

## Timing support

As a conservative extension of the [recording-clock audit](id-bandnull.md), retain all worksheet rows with at least four marks spaced at least 50 ms apart. Pair equal counts with disjoint spans padded 50 ms before and 20 ms after. This gives a superset of the proposed remote comparisons before episode, rhythm, duration and signal restrictions. Across 3,463 pairs and all 13,852 query/parity directions, the opposite half of the same series is closer in mean mark time than the competitor by at least 1.056 seconds. Moving every center by up to 2 ms changes the advantage by at most 8 ms. Different clicks avoid direct sample reuse but leave time and the recording chain shared. No spectral retrieval was scored. A receiver transfer claim would require documented independent channels and comparable rival timing.

Run [the script](id_bandnull_remote.py) with Python 3.11, NumPy, SciPy and xlrd. Supply only the [pinned](paired-opening.sha256) Remote WAV and worksheet as `../inputs/Remote/CETI22-027.WAV` and `../inputs/Remote/CETI22-027.xls`. Credit to Project CETI, Dominica Sperm Whale Project and the University of Haifa annotation team. @alitsvin with Codex.

```sh
python3 -IB experiments/id_bandnull_remote.py ../inputs
```

## Scope for earlier results

The [T-187 plan](third-pulse-views-plan.md) already noted uncertain sensor geometry. Read its [CETI22-027 comparison](third-pulse-views.md) as agreement across two tracks of one file. This audit leaves the reported errors and the separate S04 tag comparisons unchanged. Single-track analyses such as [paired openings](../theories/current/paired-opening.md) do not require independent stereo inputs.
