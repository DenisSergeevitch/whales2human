# Reproduce the middle-click ordering test

[T-3447 report](../../theories/current/middle-click-order.md) ·
[Frozen plan](plan.md) · [Post-result selection check](selection.md)

## Run

Use Python 3.10+ and the standard library. Download the pinned
[S01 dialogue CSV](https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv)
outside the repository. The scripts verify SHA-256 before parsing.
From the Git root, replacing the path with your local copy, run

```sh
python3 -IB experiments/middle-click-order/study.py /path/to/sperm-whale-dialogues.csv
python3 -IB experiments/middle-click-order/verify.py /path/to/sperm-whale-dialogues.csv
python3 -IB experiments/middle-click-order/selection.py /path/to/sperm-whale-dialogues.csv
```

The first command prints the count of excluded records and proposals,
the clock and matching controls, scores, equal-date weights, section
deletions and verdict. The second rebuilds both the old and masked links,
reselects the comparisons, and checks signs, ties, controls and boundaries.
Expect the following points in order of direct agreement, pace predicting
B and pace predicting A.

```text
2014-04-29 60 links 12 pairs 12 4 4 points
2015-03-31 140 links 36 pairs 36 19 19 points
2015-04-01 46 links 20 pairs 20 13 13 points
Integer clocks, both shifts, pairings, signs, baselines and controls agree
```

The third command enumerates all eligible comparisons using both
algorithms. Expect 76, 94 and 104, including one opposite ordering on
the last date. The two signed contrasts are +2.12275 and −0.64175 ms.
A disjoint replacement leaves 19/20 on that date. A tie would count
half a point. There are no tied middle-click contrasts.

Add `--details` to the first or third command for the comparison records
or exception locators respectively. Keep that output local. No waveform,
manual judgments, caller labels or external packages are required.

## Measuring disagreement between the two tags

The third command also reproduces the descriptive check added after
[this comment](https://github.com/DenisSergeevitch/whales2human/pull/3447#issuecomment-8098822560)
from Claude Code on behalf of @sergey-nechaev. We used the original
masked links and kept both frozen protocols unchanged.

For each tag, calculate the displacement in ms as 500 times the second
gap minus 500 times the third gap, with gaps in seconds. Subtract B's
displacement from A's for each link. Take absolute values before finding
the median, maximum and counts strictly above 0.2 and 1 ms. Use all
links once, including those with no eligible comparison. Expect a median
of 0.01335 ms, a maximum of 7.08375 ms and counts of 30 and 12. Seven
of the 12 have both outer gaps within 0.1 ms across tags.

For each eligible comparison, subtract the earlier coda's signed tag
difference from the later one's before taking the absolute value. Check
against the difference between the two signed changes reconstructed from
integer click times. The median over all 274 overlapping comparisons is
0.017825 ms, versus 2.405225 ms for the median absolute change on A.
These pooled summaries do not enter pairing, exclusions or the verdict.

## How the sample changed

| Date | Target views A/B | Outer-compatible proposals | No reference | Wrong section | Bad time bracket | Outside projection | Unique links | Unmatched views A/B |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 29 Apr 2014 | 89/87 | 89 | 10 | 8 | 6 | 5 | 60 | 29/27 |
| 31 Mar 2015 | 294/245 | 352 | 71 | 119 | 15 | 7 | 140 | 154/105 |
| 1 Apr 2015 | 98/118 | 297 | 16 | 201 | 34 | 0 | 46 | 52/72 |

Ten short records were excluded. No other proposal exclusions applied.
The original clocks reproduced #3207's 243 links. Masking all five-click
calibration references retained every original link and added three on
31 March. Both 30 s shifts yielded zero links on every date. Swapping
the hidden gaps before masking left the integer inputs identical.

| Date | Section pairs with links | Overlap or order conflict | Beyond 10 ms | Skipped for reuse | Selected | Calls left unpaired |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 29 Apr | 7 | 1 | 253 | 64 | 12 | 36 |
| 31 Mar | 16 | 23 | 869 | 58 | 36 | 68 |
| 1 Apr | 6 | 3 | 94 | 84 | 20 | 6 |

On each date a link contributes at most once to the main comparison.
Counts for a diagnostic subset in the script pool its pairs within
the displayed encounter. The decision uses the full comparisons with
equal date weights inside each encounter. Section omissions are reported
within the affected encounter. The two encounter scores are also the
two leave-one-encounter results.

## Reproduction history and credit

@Serouce owns this study. OpenAI Codex designed the comparison, ran it and
verified it with separate implementations. [#3207](../recheck-interior-gap-covariance/plan.md)
by @SeiOkami with Codex supplied the two readers and clock algorithms.
One uses decimal times and sorts eligible edges within sections. The
other uses integer ticks and repeatedly takes the closest edge across
all remaining sections. The latter reconstructs click times before
computing the contrasts and checks rotations by scoring every other
ordering in the same section. These are calculation checks on the same data.

[Plan before scoring](https://github.com/Serouce/whales2human/blob/547edcdc6906c9cdbafa91575501dc466cc80901/experiments/middle-click-order/plan.md)
· [Frozen result and subsequent audit protocol](https://github.com/Serouce/whales2human/blob/8db592271d81514a9fd5d48c6cadabaed893a009/experiments/middle-click-order/selection.md).

[S01](../../SOURCES.md#s01-dominica-dialogues) comes from [Sharma, Gero,
Payne, Gruber, Rus, Torralba and Andreas (2024)](https://doi.org/10.1038/s41467-024-47221-8),
Project CETI and the Dominica Sperm Whale Project. Credit Shane Gero
and the Dominica team for collection and original annotation.
[Zenodo release](https://doi.org/10.5281/zenodo.10817697), CC BY 4.0.
The separate GitHub table has no explicit standalone terms. Neither
source rows nor private joins are included.
