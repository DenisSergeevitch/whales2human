# Six bands match the opposite channel better at clicks than before them

The six-band spectrum picked the matching recording **87.59%** of the
time using different clicks on the two channels, versus **58.54%** using
windows 30 ms earlier. Both the full and the component-disjoint panels
passed the [planned](id-bandstereo-plan.md) background test. Neither
showed a stable advantage over received level. The autocorrelation
profile scored higher after every episode omission.

| Panel | Episodes | Pairs | Directions | Spectrum | Earlier spectrum | Level | Profile |
|---|---:|---:|---:|---:|---:|---:|---:|
| Matched |6|231|1,848|87.59%|58.54%|87.86%|92.97%|
| No component reuse |6|28|224|84.36%|57.92%|83.92%|93.04%|
| Within 3 dB |6|68|258|82.03%|59.12%|75.97%|88.33%|
| Both restrictions |5|11|48|72.08%|50.83%|75.83%|86.67%|

The query uses odd clicks and both candidates use even clicks, or
vice versa. Each pair supplies both channels and both query clips.
Average directions per pair, pairs per episode and episodes equally.
The secondary restriction requires candidate levels within 3 dB
on both cuts. The spectral advantage over level there disappears when components
cannot repeat. No spectral decision tied.

## Variation within March 2, 2015

| Episode | Pairs | Spectrum | Earlier | Disjoint pairs | Spectrum | Earlier |
|---|---:|---:|---:|---:|---:|---:|
|1206|76|86.68%|49.51%|8|64.06%|53.12%|
|1258|30|88.33%|62.08%|3|83.33%|54.17%|
|1291|46|76.90%|52.72%|5|65.00%|60.00%|
|1336|16|80.47%|62.50%|4|93.75%|59.38%|
|1359|27|97.69%|51.85%|3|100.00%|45.83%|
|1392|36|95.49%|72.57%|5|100.00%|75.00%|

After omitting one episode, matched spectrum accuracy ranged from
85.57% to 89.73%, at least 25.70 percentage points above earlier sound.
The range without reuse was 81.23% to 88.42%, at least 20.90 points
above earlier sound. Differences from level ranged from −2.08 to +1.55
points and −4.48 to +5.21 respectively. Differences from profile were
−6.60 to −3.19 and −12.92 to −4.17. See [episodes and omissions](id-bandstereo-summary.csv)
and [pair scores](id-bandstereo-pairs.csv).

This reuses [98 clips in 84 possible crop components](id-audiobackground.md)
from one sw061b deployment. The 28 disjoint pairs use 56 components.
Earlier guards removed 42 of the original 144 clips and four more
lost all competitors. Two episodes dropped out. The channels share
jointly selected centers, recording conditions and local timing.
[Timing alone](id-bandnull.md) selects the matching alternative in all 1,848 comparisons. The result cannot separate source from channel,
identify an animal or validate the [mono veto](https://github.com/alitsvin/whales2human/blob/60ba662fcfb0097fa1d2ad2039ec34655dcd505d/experiments/id-finechannel.md).
An independent deployment with competitors matched on time separation
would test whether local recording conditions explain retrieval.

## Replay

[Code](id_bandstereo.py) checks the stored [pairs](id-audiobackground-pairs.csv),
[centers](id-audiochannel-inventory.csv), [components](id-audiopauses-members.csv)
and audio digests. It reproduces every old profile and level pair score
on both cuts, including the 3 dB subsets. A numerical check initially
required band shares within 1e-12 of direct Fourier sums. Cumulative
histogram subtraction gave a maximum absolute discrepancy of 1.04e-9
rounded up. Keeping the original histogram unchanged, direct sums and
explicit band masks reproduced all 1,848 directional decisions per cut.

Place the numbered [S07](../SOURCES.md#s07-wham-clips) WAV files for
the 98 matched clip IDs under `../inputs/S07/`. Python 3.11.6,
NumPy 2.4.6 and SciPy 1.17.1. The [pair construction](id_audiopairs.py)
uses [S01](../SOURCES.md#s01-dominica-dialogues) labels and
[S19A](../SOURCES.md#s19a-retagged-deployment) timing through
[background screening](id_audiobackground.py). Credit to the Dominica
Sperm Whale Project, Sharma et al., Paradise et al. and Assayag et al.
Exploratory analysis by @alitsvin with Codex.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id_bandstereo.py ../inputs
```

[All maximum disjoint sets](id-bandstereo-bounds.md) retain 41 pairs. The advantage over earlier sound is at least 10.51 percentage points across the six episodes and at least 5.53 after any one omission. The comparison with profile can reverse.

[Remote channel audit](id-bandnull-remote.md) · Track 1 leads MixL by one sample in 388 of 388 held-out seconds of CETI22-027. The [continuous rhythm screen](id-bandstereo-remote.md) stopped before scoring.

[Export audit](id-bandstereo-exports.md) · S19A gaps preserve all selected centers but its count field excludes three of 231 pairs. [Doubled marks](id-bandnull-double.md) · The dominant stereo peak at one opening resembles the ongoing series. A second arrival remains possible.
