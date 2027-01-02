# A larger local contrast still leaves close choices near half

[Plan](level-plan.md) · [Counts by evening and receiver](level.csv) · [WhaleSonic S09 and #2686 credits](../peak-restarts/plan.md)

The [picker](../who-clicks/clicks.py) records ten times the base-10 logarithm of filtered mean square over 2 ms at the refined peak, relative to digital full scale. [Voices](../who-clicks/voices.py) takes the median of those dB values for the local train on A1 or B1. This describes neither the individual central click nor its level at the remote hydrophone.

All 239 close and 102 wide singleton windows had distinct printed medians. Choosing the locally stronger train got 104 and 43 right, respectively. Equal evening accuracy after averaging receivers within event was 34.46% and 54.46%. The fourth evening alone contributed one event, wrong close and right wide.

| Absolute contrast | Close correct / singletons | Equal evenings | Wide correct / singletons | Equal evenings |
|---|---:|---:|---:|---:|
| (0,3) dB | 35/87 | 42.47% | 22/49 | 39.91% |
| [3,6) dB | 35/82 | 34.80% | 9/28 | 41.58% |
| ≥6 dB | 34/70 | 50.30% | 12/25 | 42.74% |

On the three evenings with both extremes, the close gain was 7.83 percentage points, 6.47–9.60 after dropping one evening. That passes the relative comparison but offers little absolute discrimination. The middle stratum includes the fourth evening. Wide gained 2.82 points with omissions from −8.27 to +14.32. Reused train medians, different path geometry and conditioning on one represented train limit interpretation. Testing local contrast against receiver-specific pre-veto levels would require additional measurements.

Replay from the repository root with Python 3.11. The script verifies the four parent tables and prints contrasts to standard error. Evening ordinals are chronological, C denotes close in the arm column, W denotes wide.

```sh
python3 -IB experiments/peak-survivor/level.py > experiments/peak-survivor/level.csv
```
