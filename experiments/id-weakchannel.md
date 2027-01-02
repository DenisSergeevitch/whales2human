# Changing hydrophones preserves most hits but changes which marks are reviewed

[Plan 88c46fd03](id-weakchannel-plan.md) · [Decisions](id-weakchannel-decisions.csv) · [Dates and minima](id-weakchannel-results.txt)

**Perfect review fails on two channel pairs.** Among matching channel
indices the minimum is 119/120 on the original transfer set and 38/38
on interior. The same minima hold across all ten fixed comparisons.
A4/B4 accepted an outsider at AMAR384 sample 236872 and A3/B2 at
883377, both on October 30 at 10:06 UTC. No wrong represented call
survived. Changing only B preserved all hit counts.

| A/B | Transfer hits of 120 | Replaced vs 2/2 | Interior hits of 38 | Replaced vs 2/2 |
|---|---:|---:|---:|---:|
| 1/1 | 120 | 32 | 38 | 10 |
| 2/2 | 120 | 0 | 38 | 0 |
| 3/3 | 120 | 27 | 38 | 11 |
| 4/4 | 119 | 26 | 38 | 12 |
| 1/2 | 120 | 21 | 38 | 13 |
| 3/2 | 119 | 30 | 38 | 11 |
| 4/2 | 120 | 27 | 38 | 8 |
| 2/1 | 120 | 24 | 38 | 12 |
| 2/3 | 120 | 25 | 38 | 7 |
| 2/4 | 120 | 26 | 38 | 6 |

The transfer panel has 286 represented and 122 outsider queries with
244 timing calls. Daily minimum hits are 19/20, 45/45 and 55/55.
On interior 99 represented and 25 outsider queries give 78 timing
calls. Minimum hits are 29/29, 2/2 and 7/7 on Nov 1, 4 and 11.
Nov 6 has no competing windows. Only 66 and 16 calls respectively
survive all four matching-index selections. Their unions have 167/168
and 57/57 hits. These are different review volumes and correlated
measurements.

## What was selected on channel 2?

[The underlying listener](adeon_listener.py) triggers on channel 1
and checks coherence using all four channels. [The extraction](id_twoarrays_extract.py)
also uses channel 1 for the SW spectral screen. The pooled #1631 gate
uses times from those tracks. No channel 2 raw peak or spectral veto
is required here. The original waveform score used channel 2 at both
stations. In #2324 an alignment chosen on channel 2 was carried to
other channels at missing events with a different timing grid. Here
each channel pair separately maximizes absolute Pearson correlation
within the original ±160-frame gate around the *same* predicted B time.
There is no channel-specific recentering or transfer of a fitted offset.
All channels contributed to the automatic labels. These results cannot
establish independent source accuracy or whale identity.

## Replay

At 16 kHz, filter 1600 frames around each supplied center with a
fourth-order 2–7.2 kHz zero-phase Butterworth. Compare 160 frames
starting 32 before A to each B shift. Reproduce channel 2 scores to
1e-8 and original selections exactly. Keep floor(half) timing calls per
file with ties by time then index. Use Python 3.11.6, NumPy 2.3.5,
SciPy 1.17.1 and soundfile 0.13.1. Credit UNH and JASCO via
[NOAA ADEON](https://doi.org/10.25921/0ysj-0c90), [#1631](id-lagtag.md)
and [its extension](id-lagtag-extension.md). Supply the original files
in dual-audio and dual-interior under the second argument. SHA-256
checks use the respective manifests. The first argument contains the
[weakrecover and weakmask tables](https://github.com/alitsvin/whales2human/tree/ba311ad24b4b39bcfc14afe88f5be673c10ecb44/experiments).

```bash
set -eo pipefail
python3 -IB experiments/id_weakchannel.py experiments ../inputs | cmp - experiments/id-weakchannel-results.txt
git diff --exit-code -- experiments/id-weakchannel-decisions.csv
```

Floating-point last digits in the CSV may vary by numerical platform.
