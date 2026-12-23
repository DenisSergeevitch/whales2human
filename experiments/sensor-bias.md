# First-click calibration depended on the recording window

[Plan cb2e8329](sensor-bias-plan.md). For each paired series, use
the first usable click to estimate a frequency-dependent correction
from tag A to tag B. For each later usable click compare the same
event on both tags. Use RMS differences of centered log power over
36 bins in dB. Average per series and compute the median of paired
improvements. This differs from subtracting the marginal medians.
Reuse [#202 links](../theories/failed/sensor-shape.md), regardless of
role, following [#215](../theories/failed/spectral-change.md).

| May 20 pair | Series scored / linked | Later clicks | Median raw dB | Median corrected dB | Median paired gain dB | Improved |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| a15/b19 | 7/9 | 33 | 7.886 | 5.643 | −.069 | 3/7 |
| a16/b21 | 12/13 | 32 | 8.097 | 4.484 | 4.039 | 12/12 |

**Failed the two-window criterion.** Of 111 positions, one was
crowded, 24 potentially clipped and two isolated in their series.
The remaining 19 anchors and 65 targets are clustered on a single date.
For sheet rows 6/6 in a15/b19, error rose from 3.405 to 7.702 dB.
Omitting one series gave paired gains from −.105 to 1.087 and 3.675
to 4.402 dB respectively. Reducing the analysis window from 3.5 to
2 ms with the same exclusions gave +2.133 and +3.743 dB. A separate
direct Fourier calculation confirmed both primary medians. A beam
change, propagation, noise and device effects remain confounded.
Check independent dates and a fixed array before transferring this rule.

## Replay

Use Gubnitsky et al. [S04](../SOURCES.md#s04-may-recordings), both the
XLS and FLAC for sw140a_Coda_15, sw140a_Coda_16, sw140b_Coda_19 and
sw140b_Coda_21. The loader verifies [hashes](sensor-shape.sha256).
From this worktree use Python 3.11, NumPy 2.3.5, SciPy 1.17.1,
soundfile 0.13.1 and xlrd 2.0.2.

```sh
../inputs/env/bin/python -IB experiments/sensor_bias.py ../inputs/S04
```

Exploratory work by @alitsvin with Codex. A subagent designed
and ran the test. The parent agent repeated the calculation on the
same previously studied data. No independent replication.
