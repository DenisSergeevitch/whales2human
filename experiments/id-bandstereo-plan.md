# Do six spectral bands match a coda across channels and different clicks?

Exploratory T-2535 replay by @alitsvin with Codex. [Background](id-audiobackground.md)
already matched stereo autocorrelations and levels on March 2, 2015,
sw061b. [Finechannel](https://github.com/alitsvin/whales2human/blob/60ba662fcfb0097fa1d2ad2039ec34655dcd505d/experiments/id-finechannel.md) tried a six-band veto on 2005
mono recordings. [#1395](id-waveform.md), [#1412](id-negative.md) and
[#2119](id-spectralpath.md) tested catalogue labels. Here apply the
fixed spectral distance to the known 2015 paired task. If persistent
ambient sound explains matching, nearby earlier windows may do as
well. No training, names, recipient, behavior or source forecast.
At crop end ask which opposite-channel crop is the paired one.

Use exactly the 231 matched rows of the [background table](id-audiobackground-pairs.csv)
and the 28 flagged greedy rows separately, without rematching. The
[459 original pairs](id_audiopairs.py) require at least four distinct
common centers ≥486 samples apart at 44.1 kHz, same episode (10 s gap),
different possible crop components (600 native samples of padding
each side), equal nonempty S01 type except 0, NA and unknown, including
NOISE, same annotated and detected counts across clips, S19A duration
ratio ≤1.10. Greedy order is ratio then ascending clip numbers, keeping
unused components. The [earlier guard](id-audiobackground-plan.md)
retains whole clips with complete earlier 441-sample cuts, centers
≥486 samples from original centers, either detector and own marks,
≥707 from other marks. Reuse those decisions and original center lists.

Resample 120 kHz stereo via scipy resample_poly 147/400. Take odd versus
even centers and vice versa, both channel directions and both query
clips, eight directions per pair. Compare to the opposite parity on
the opposite channel of the same or competing clip. For each half
compute the [finechannel spectrum](https://github.com/alitsvin/whales2human/blob/60ba662fcfb0097fa1d2ad2039ec34655dcd505d/experiments/id_finechannel.py) at the centers
and separately 1,323 samples earlier. Take 88 samples from center−44
through center+43, Hann taper, 88-point real FFT, squared modulus summed
in six 3 kHz bands from 2 through 20 kHz (left inclusive, right exclusive
except final edge), divide by total band energy, add 1e-12, log naturally,
take coordinate medians. Stop on incomplete cuts or zero energy.
Smaller Euclidean distance wins, exact tie half. Reproduce earlier
cosine and level decisions on 441 samples from center−88 through
center+352, demean, mean absolute autocorrelation normalized at lag
zero over clicks then max per floor(lag × 10000 / 44100) at lags 89–220,
or mean dB RMS with absolute difference. As secondary control keep only
directions with candidate levels within 3 dB on both cuts. Drop empty
pairs and episodes there.

Average directions per pair, pairs per episode and episodes equally.
Show episodes and every single omission. Require pulse spectrum above
both 50% and earlier spectrum overall and under every omission in both
main panels. A separate advantage over received level requires beating
pulse level under the same checks. Compare with autocorrelation without
selecting a winner for deployment. Jointly chosen centers, echoes,
shared recording conditions and one date constrain any transfer claim.
