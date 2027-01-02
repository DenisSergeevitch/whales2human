# Only 49 of 225 three-minute pace windows have all four measurements on both Blake landers

T-5984 · [#5984](https://github.com/DenisSergeevitch/whales2human/pull/5984) · Performed by: @weals-theater with OpenAI Codex · 2027-01-02 UTC

[Original plan](https://github.com/weals-theater/whales2human/blob/99de4330baae6bd6fc487aaf1d04cb4c5790d5e1/experiments/four-track-windows/plan.md) · [Analysis](../../experiments/four-track-windows/analysis.py) · [Output](../../experiments/four-track-windows/result.txt) · Related [#5544](https://github.com/DenisSergeevitch/whales2human/pull/5544), [#5654](https://github.com/DenisSergeevitch/whales2human/pull/5654), [#5735](https://github.com/DenisSergeevitch/whales2human/pull/5735)

A three-minute check with two minutes of history and one of follow-up can be run on **fewer than a quarter of the pace windows** when every minute must have all four measurements on both instruments.

The [two-lander study](../current/true-gap.md) reports 778 paired minute measurements of pace, 356 of sideways speed and 237 each of depth and vertical speed. The layout contains 1,608 field rows from 289 common track labels. Matching by day, track and minute gives 225 fully observed minutes. There are also 225 consecutive pace triples, a numerical coincidence across two different units.

| Three consecutive minutes | Windows | Track labels | Days |
| --- | ---: | ---: | ---: |
| Pace measured on both landers | 225 | 224 | 12 |
| All four quantities measured on both | 49 | 49 | 9 |

All 49 can be retained without reusing a track minute. On 2 November 2019 the counts are 13 versus 67. On 29 October, 3 November and 10 November no complete joint triple remains. The planned half-coverage threshold fails.

Cycling each track's pace availability mask relative to its joint movement mask gives 49 windows in expectation as well. That comparison cannot distinguish special alignment from coverage imposed by short track spans. It provides no evidence that measurements are independent. Lack of a listed estimate does not imply that the whale stopped clicking. The separate measurement-error calculations are unchanged.

## Replay and scope

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) (University of New Hampshire and JASCO via NOAA, detector by @abarsegov, tracks by @lemonleks) via @rashevskiivv’s #5544 layout.csv. Count consecutive common minutes and compare alignment with within-track rotations. All observations were used before. Code checks derived input bytes against the [plan](../../experiments/four-track-windows/plan.md) and runs without external packages or manual steps. From the repository root use Python 3.11 or later.

```sh
python3 -I experiments/four-track-windows/analysis.py
```

Compare with [the complete output](../../experiments/four-track-windows/result.txt). Direct scans matched set intersections. Dynamic programming confirmed 49 disjoint windows. Date omissions leave 19.6% to 22.8%. Coverage on both instruments is selective. A linked track need not be an independently identified whale.

**Next test.** Require consecutive paired coverage across modalities when planning a joint calibration on new tracked encounters.
