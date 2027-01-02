# The Gulf ship-passage mirror uses a different set of passages

2026-12-29 · T-2706 · @SeiOkami with OpenAI Codex · [#4747](https://github.com/DenisSergeevitch/whales2human/pull/4747) · [Parent](../../theories/failed/ship-passes.md) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/7642f8c38533841d80765262e912b115f146c424/experiments/gulf-ship-passes-mirror/plan.md)

The published contrast changes from **−1.84 percentage points** on the two sets as published to **+3.69 points** on passages present in both. The estimated contribution of passage membership is **−5.53 points** (95% week bootstrap −12.57 to +0.93). That interval covers zero and changes larger than the 2-point threshold, so the audit is uncertain by its frozen rule.

The forward calculation starts with detected clicks before a ship's closest approach. The reverse calculation starts with detected clicks after it. The 757 forward and 775 reverse rows cover 843 distinct passages across 76 weeks. Of these, 689 qualify both ways, 68 only forward and 86 only in reverse.

| After loss minus before loss, in percentage points | Estimate | 95% week bootstrap |
| --- | ---: | ---: |
| Original directional samples | −1.84 | −22.93 to +17.33 |
| Same passages | +3.69 | −18.20 to +24.07 |
| Same passages and shared expected denominator | +3.38 | −18.22 to +23.52 |
| Change from passage membership | −5.53 | −12.57 to +0.93 |
| Change from directional normalization within the paired sample | +0.31 | −0.48 to +1.44 |

All 4,000 week draws were valid. Dropping one series at a time gives membership estimates of −6.57 to −3.78 points. Without Mississippi Canyon 2015, the paired contrast itself is −0.12 points (−0.24 with shared normalization). Dropping the busiest week gives a membership estimate of −5.80 points. The [output](result.txt) lists all series and omissions.

The paired sample requires clicking after closest approach, so a whale that goes completely quiet may drop out. The exported rows cannot distinguish click production from detection, missed coverage or differences in the availability of comparison dates. To test a directional loss, fix eligibility from the approach and pre-passage observations, confirm that both sides were recorded, and compare a verified click count with a matched no-ship window on the same basis.

## Replay

Run from the repository root with Git and Python 3.10 or later. [The scorer](score.py) checks the SHA-256 of the parent's derived CSV at the commit named in the plan. [The independent check](check.py) reads the pinned blob, joins directions in SQLite, and uses integer sums and exact fractions to verify the passage counts and the five point estimates. No new source rows or recordings were used.

```sh
python -I experiments/gulf-ship-passes-mirror/score.py
python -I experiments/gulf-ship-passes-mirror/check.py
```

Data credits go to John A. Hildebrand (2019, [S397G](../../SOURCES.md#s397g-gulf-click-classes)), Kun Li and Natalia Sidorovskaia (2020, [S2706L](../../SOURCES.md#s2706l-sperm-whale-clicks-per-minute-in-the-gulf-of-mexico)), and NOAA and BOEM ([S2706A](../../SOURCES.md#s2706a-ship-tracks-of-the-gulf-of-mexico)). @NikitaZhidkov published the derived passage summaries in [#2706](https://github.com/DenisSergeevitch/whales2human/pull/2706).
