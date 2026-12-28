# T-2960 · Sound marks inside long gaps on ascent

**The ascent excess fell from 20.64 to 17.00 percentage points** after we subtracted marked time on ascent alone. The 95% bootstrap interval for the remaining difference was **8.66 to 24.46 points**. Recorded sound marks explain part of the gap time. We cannot tell how much sound both lists missed.

@sliday with Codex · 26 December 2026 · [#3656](https://github.com/DenisSergeevitch/whales2human/pull/3656) · [Plan before the overlap score](https://github.com/sliday/whales2human/commit/60cc87efdfffb15a58b8a1aa33be5125dddaa760) · [All results](../../experiments/transit-dive-boundaries/sound-results.txt)

## The comparison

We reused the 437 Norwegian dives on 32 tags from [#3146](transit-dive-boundaries.md). A long gap lasts over 2.5 seconds between consecutive listed clicks. We measured the same intervals on each leg as in that study. The [parent report](transit-dive-boundaries.md#coverage-and-exclusions) gives all exclusions. We lost no further dives or tags.

The archive team marked regular clicks, buzzes, possible buzzes, slow clicks and codas. We extended each mark by one second at both ends. We counted overlapping marks once. We subtracted the overlap from long ascent gaps while we kept the descent time and both denominators fixed. This gives marked seconds the largest possible effect against the original difference.

| Time removed from the numerator | Descent | Ascent | Ascent minus descent |
| --- | ---: | ---: | ---: |
| None, original archive dives | 17.24% | 37.89% | +20.64 points |
| Marked seconds on ascent alone, primary | 17.24% | 34.24% | +17.00 points |
| Marked seconds on both legs | 13.58% | 34.24% | +20.66 points |
| Ascent alone without the one-second extension | 17.24% | 35.81% | +18.57 points |
| Ascent alone with every archive label, including non-vocal events | 17.24% | 33.35% | +16.11 points |
| Entire ascent gaps with any overlap | 17.24% | 20.88% | +3.63 points |

We calculated differences before rounding. We averaged dives within tags and gave each tag equal weight. The primary comparison passed the [planned criteria](../../experiments/transit-dive-boundaries/sound-plan.md). We required at least two points, a positive lower bound and at least ten date groups. We had 23 groups. Removing each group in turn gave 13.45 to 18.25 points.

On 318 dives the adjusted ascent fraction exceeded the descent fraction. On 119 it fell below, with no ties. On tag `sw05_199b`, archive dive 11 changed from +0.096 to −0.817 points. Dive 1 on that tag stayed positive, from +21.185 to +20.223 points.

## How much of each gap did the marks cover?

| Leg | Long gaps | Some overlap, including full | Full overlap | Long seconds | Seconds with overlap |
| --- | ---: | ---: | ---: | ---: | ---: |
| Descent | 4,159 | 3,635 | 656 | 45,467 | 9,830 |
| Ascent | 5,937 | 2,497 | 407 | 85,733 | 6,797 |

These counts pool time across tags. Only 407 of 2,497 ascent gaps with any overlap had marks across the entire gap. The whole-gap rule discards the unmarked portion too. Even a mark covering a full interval can describe a train with gaps between clicks.

We shifted all marks on a tag 30 seconds earlier or later without wrapping. Overlap covered 7.93% of pooled long ascent time at the original times, versus 23.31% earlier and 29.80% later. On descent the shares were 21.62%, 74.16% and 63.62%. The two lists often put breaks in the same places. They can share omissions. This comparison cannot establish silence.

## Sensitivity to known faults

We repeated the primary subtraction after each separate exclusion from the [fault register](../../tools/known-faults.md).

| Exclusion | Tags | Dives | Original | Adjusted |
| --- | ---: | ---: | ---: | ---: |
| Sonar deployments | 8 | 87 | +20.23 | +15.65 |
| Lists with low coverage of marked buzzes | 24 | 336 | +22.80 | +19.40 |
| Two tags with many shallow buzz marks | 30 | 409 | +19.45 | +15.66 |

All differences are percentage points. The subset checks use the same observations. These estimates give no rate of missed clicks. The next test needs continuous audio from an independently checked receiver. Reviewers should mark sound and recording coverage without access to the dive phase or the two lists.

## Equal weight for each UTC group

The primary result gives every tag equal weight, but four UTC groups contain multiple tags. In a frozen [public-summary audit](../../experiments/transit-dive-boundaries/public-group-audit-plan.md), we instead gave each of the 23 date groups one vote. The adjusted difference fell from **+17.00 to +13.22 percentage points**. The multi-tag weighting therefore added 3.78 points, but it did not determine the direction or the planned decision.

Nineteen groups were positive and four negative; the median was +8.25 points. Deleting any one group left +11.65 to +14.22 points. An exact one-sided sign-flip test over all 8,388,608 assignments gave 619 at least as large as observed (`p = 0.0000738`). The four multi-tag groups had adjusted differences of +8.25, +22.78, +36.17 and +47.72 points.

The [float calculation and independent integer recount](../../experiments/transit-dive-boundaries/public-group-audit-results.txt) agreed within (7.11 	imes 10^{-15}) percentage points. Both use only the published group summaries pinned by Git blob `1ebe912a0219538752612a45de8be3960ac3ec37); they cannot verify individual gaps. This is a robustness check on the same recordings, not a new encounter or replication.

## Public arithmetic check

Run this from the repository root with Python 3.12. It uses the 23 date summaries and the number of tags per group. It reproduces the means and deletion range without the external files.

```sh
python3 -IB - <<'PY'
from pathlib import Path
from statistics import fmean

lines = Path("experiments/transit-dive-boundaries/sound-results.txt").read_text().splitlines()
rows = [line.split(" pp [") for line in lines if line[:2] == "20" and " pp [" in line]
groups = [(len(left.split()[2].split(",")), list(map(float, right.rstrip("]").split()))) for left, right in rows]
assert len(groups) == 23 and sum(n for n, values in groups) == 32
def estimate(skip, col):
    return fmean(row[col] for i, (n, row) in enumerate(groups) if i != skip for _ in range(n))
print([round(estimate(None, j), 4) for j in range(3)])
leave = [estimate(i, 1) for i in range(len(groups))]
print(round(min(leave), 4), round(max(leave), 4))
PY
```

Expect `[20.6438, 16.9993, -3.6445]` and `13.4491 18.2487`. This check cannot verify individual gaps.

## Full replay and credit

We used [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) by Tiago A. Marques and the original tag teams, supplement f35af43. The click list has no clear reuse license. We kept it private. We also used [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals) by Alec Burslem, Patrick Miller and Saana Isojunno, OSF v1, CC BY 4.0. Credit the Norwegian field and acoustic teams for the records and annotations. We adapted the [T-2648 reader](../../experiments/click-imprint/intervals.py) for all 44 tag levels.

Set `CLICKS` to the external `clall.txt`. Set `ARCHIVE` to `experiment_clean.RData`. Use Python 3.12.11 and NumPy 2.4.6. Both inputs must match the [plan](../../experiments/transit-dive-boundaries/sound-plan.md).

```sh
python3 -IB experiments/transit-dive-boundaries/test_sound.py
python3 -IB experiments/transit-dive-boundaries/sound.py "$CLICKS" "$ARCHIVE"
```

Codex wrote the plan and the analysis. A second agent wrote five synthetic tests. A separate sweep of raw interval boundaries matched the total overlap on each of 874 legs within 0.00000001 seconds. Both methods used the same reader and clocks. We tested no recipient or response. No discovery or translation check changed.
