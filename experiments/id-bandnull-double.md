# One doubled opening has a dominant peak consistent with the other train

On March 2, 2015, the first mark of S07 clip 1381 shares a time within 1 ms with the fifth in 1360. Both crops select the same peak in identical overlapping stereo PCM. Its channel delay is **0.26 µs from the template for 1360 and 17.71 µs from that for 1381**. The templates differ by 17.45 µs. This is the only doubled W/O opening found among the 218 stereo-linked rows. It cannot resolve which train first emitted a click. A quieter simultaneous arrival could be masked.

[PR 3044](https://github.com/DenisSergeevitch/whales2human/pull/3044) asks about exclusive assignment of doubled openings using annotations. Its [plan](https://github.com/SeiOkami/whales2human/blob/f89810d00c79ba59ce7d19ae0ac152f18937aa0a/experiments/recheck-exclusive-double-mark-order/plan.md) was checked after the local score. [T-2538](../theories/current/double-marks.md) deleted marks and tested the timing result. Here an acoustic comparison uses other, isolated clicks to predict a compatible delay for the dominant waveform. W and O denote worksheet roles. They do not authenticate a source.

## Coverage and checks

* Eight W/O mark pairs meet the 1 ms limit. Exact decimal reconstruction confirmed the same pairs, all within their respective REC. Three pairings share one W mark and involve an incomplete O train plus neighboring marks. All three are withheld.
* Five remaining pairs span four coda pairs. Both crops always select the same peak. All five resemble W under the [fixed screen](id-bandnull-double-plan.md). Two reuse 1266/1278. Only 1360/1381 concerns a first mark. None supplies independent replication across deployments.
* Among 35 isolated clicks withheld one at a time, 22 match worksheet membership, zero disagree and 13 are withheld. Three of the four train pairs lack sufficient controls on one side because removing a click leaves fewer than three. Only 1360/1381 has supported decisions on both sides, five of five W and six of nine O with three refusals. Controls on isolated clicks do not validate mixtures.

The [T-914](../theories/current/stereo-caller-label.md) M1 delay estimator normally omits collisions within 3 ms. Its isolated-click medians serve as templates here. Require at least three clicks each and separation above 4 µs. Evaluate the shared peak only when both crops clear the original signal gates. Require both estimates within 2 µs of one template and more than 4 µs from the other. The worksheet timing guides peak search. Relative direction adds information beyond the listed time but does not independently establish a caller. The two peak searches reuse the same recording. Source loudness can favor W. No repair of the hazard or onset order follows.

The [paired S04 excerpts](id-bandnull-may.md) use separate mono devices and reconstructed event links, with no equivalent same-clock two-channel delay measurement. Independent spatial localization capable of identifying two overlapping arrivals would be needed for exclusive credit.

[Code](id_bandnull_double.py) · [Events](id-bandnull-double-events.csv) · [Controls](id-bandnull-double-controls.csv). In the [T-914 input layout](stereo-caller-label.sha256), run `python3 -IB experiments/id_bandnull_double.py ../inputs` with NumPy, SciPy and soundfile. The event distances are maximum absolute deviations over the two searches. Credit to @egbred for T-914, @NikitaZhidkov for T-2538, @SeiOkami for PR 3044 and the DSWP, Sharma et al., Paradise et al. and Assayag et al. for S07/S19A. Local exploratory audit by @alitsvin with Codex.

[Synthetic two-input controls](id-bandnull-mix.md) show that 302 of 750 mixtures pass as W when both inputs were correctly matched in isolation.
