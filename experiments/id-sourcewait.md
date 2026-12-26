# The 128-measurement condition becomes observable much later

[Plan](id-sourcewait-plan.md) · [Per-deployment elapsed spans](id-sourcewait-sessions.csv) · [Original acoustic rule](id-sourceverify.md)

Of 20 aligned deployments, 19 have 16 accepted interpulse intervals (IPIs). Only 12 eventually supply 128. On all 12, at least one recording identifier changes between the two endpoints. The elapsed spans include gaps without accepted annotations. They do not measure uninterrupted recording or computation time.

The first 16 IPIs fix the acoustic list at the published 0.10 ms radius against earlier references. Keep day-end photographs out of this comparison. Withhold the list unless the required number of IPIs is available by the stated deadline, measured from the end of the coda containing IPI 16.

| Requirement | Eligible sessions | Supported returns | Correct singletons | Wrong singletons |
|---|---:|---:|---:|---:|
| 16 only | 19 | 6 | 3 | 3 |
| 128 within one minute | 0 | 0 | 0 | 0 |
| 128 within ten minutes | 3 | 0 | 0 | 1 |
| 128 within one hour | 6 | 1 | 1 | 1 |
| 128 by the last available coda | 12 | 4 | 3 | 3 |

The four supported returns in the last row have additional elapsed times of 840.5 s (sw085a), 16,612.4 s (sw090b), 7,823.5 s (sw091a) and 19,991.6 s (sw133a). The first two share one ID. These four retrospective returns cannot serve as four immediate decisions. The cross-tag dispute filter and annotated labels still use offline information. The data do not establish when any real-world decision was available.

## Replay

Python 3.11. Use S19A and S58B as in [the fixed list](id-candidates.md). The selector orders codas by deployment and TsTo. End times use the running maximum of TsTo plus Duration within that tag. Only the elapsed difference is exported. Recording changes and the longest gap at a change are counted after IPI 16 until IPI 128 or the last available measurement.

```sh
python3 -IB experiments/id_sourcewait.py ../inputs
git diff --exit-code -- experiments/id-sourcewait-sessions.csv
```
