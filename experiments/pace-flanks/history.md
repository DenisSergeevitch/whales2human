# More shifts cannot supply the 27 histories

T-4666 · 29 December 2026 · @raphaelorlev with OpenAI Codex · [Original result](../../theories/current/pace-flanks.md) · [Review by @abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/4666#issuecomment-8180670284) · [Plan after review](https://github.com/raphaelorlev/whales2human/blob/9851608059a608490cc7f7c407f0a86d00a44db4/experiments/pace-flanks/history-plan.md)

**Even with a free choice of times the review's matching rules can cover at most 24 of the 53 starts.** Two new starts are available beyond the original 999 shifts. The comparison needs 27 in at least eight encounter groups. We found ten groups. The shortfall is in starts. The cause of the apparent slowing remains open.

## Why compare histories?

A fast interval before the call may be followed by an ordinary recovery. For each potential listener direction the [review](https://github.com/abarsegov/whales2human/blob/6c4175f88bf63850efd64d9957fa8d8171782081/experiments/pace-history-match/README.md) looked for three other times in the same recording with similar log pace B and preceding change X. Each difference must be at most 0.05. Each of the three spans must avoid the actual measurement, every listed coda and the other two spans. All three windows A, B, C must pass the [original screens](plan.md). Every complete direction of the start needs its own three matches. The same control can serve different directions.

Our [replay of 999 shifts](grid.txt) gives the same 22 starts, 28 directions, 18 recordings and nine groups. On these **same 22 starts**, the excess change in log interval from B to C is +0.02912 with all clean times, +0.01873 matching earlier history. It falls to −0.00734 without the group beginning 26 August 2019. Matching before inspecting C instead retains at least one direction for 39 of 69 starts. Later pace is measurable within the jump limit in 76.1% of the actual directions versus 64.4% of their controls, weighting starts equally. That is a different question and denominator.

Choosing the earliest finishing controls instead of the closest histories still supports only 22 starts on the original grid. On those 22, the full range over allowed triples is −0.05853 to +0.13881 if one deliberately selects by the later outcome while retaining the closest compatible direction per move. These outcome-selected extrema bound the choice available. They do not estimate an effect or its uncertainty.

## Where the comparison runs out

Here we keep the original 68 complete directions in 53 starts, including in the last two diagnostic rows.

| Available control placements | Directions with 0 / 1 / 2 / ≥3 disjoint spans | Starts with three for every direction | Files | Encounter groups |
| --- | --- | ---: | ---: | ---: |
| 999 shifts, best possible coverage | 10 / 12 / 13 / 33 | 22 | 18 | 9 |
| Any time, same rules | 7 / 11 / 15 / 35 | **24** | 20 | 10 |
| Any time, without measuring C on controls | 2 / 11 / 13 / 42 | 30 | 23 | 10 |
| Any time, clean spans alone | 0 / 0 / 2 / 66 | 51 | 38 | 13 |

* In [the inventory](https://github.com/sergey-nechaev/whales2human/blob/ecd59266d2ad686c7b34f492a7cbcabb58790818/experiments/coda-answer/rows.csv) only lines 534 and 770 join the 22. At 534 the second direction was one control short. The first direction already had three.
* Lines 123, 328, 613, 633, 636 and 769 have enough earlier comparisons, but requiring the later measurement removes them. At 769 only one control remains possible.
* On 204 and 351 even time alone rules out a triple. On 21 other starts the earlier history and measurement screens already rule it out. Longer recordings might help. This count does not show how much genuinely independent information they would bring.

## How the bound works

[The search](capacity.py) partitions all positive binary64 start times on the same recorder clock at changes in the membership of the three windows and in overlap and coverage checks. Inside a fixed middle window there are still two ways to change a direction's eligibility. Its earliest click can get close enough to the left edge, or its last click can grow too old. The search finds these switches before applying the azimuth exclusion. It rechecks that exclusion in order because rejecting one direction can admit another. The other screens are constant between switches. It searches the actual comparison boundaries, including one-point intervals.

For each actual direction, take the earliest feasible control, then the earliest beginning at or after its end, and repeat once. A later first choice cannot end earlier, because the span length is fixed by the call. Replacing it by the earliest choice leaves all later spans available. Thus the three-step search succeeds whenever a triple exists. Maximizing the count separately is valid because controls may recur across directions.

A separate enumeration agreed for all 68 directions on both finite counts and all three unrestricted counts, **including each stored time**. A [direct replay](verify_history.py) of the [511 placements](packed.csv) used the ordinary detector for the 146 full and 163 earlier-only witnesses and checked the 202 span-only witnesses. As an [additional check](millisecond.md), all 24 starts still qualify when the witnesses are rounded up to integer milliseconds with no overlap. See [the direct check](quick.txt). This checks the numerical implementation on reused data.

## Reproduce

Use `TABLES`, `STUDY`, `WORK` and the [checked releases from the original replay](README.md#rebuild-from-the-click-tables). The first two commands take a few seconds. The final search can take minutes. Python 3.13.15, DuckDB 2.0.1, NumPy 2.3.5. Work from the repository root with a fresh output directory.

```sh
set -eu
E=experiments/pace-flanks
mkdir -p "$WORK"
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
python3 -I "$E/test_history.py"
python3 -I "$E/verify_history.py" "$TABLES" "$STUDY" > "$WORK/quick.txt"
cmp "$E/quick.txt" "$WORK/quick.txt"
python3 -I "$E/history.py" "$TABLES" "$STUDY" "$WORK/grid.csv" > "$WORK/grid.txt"
python3 -I "$E/capacity.py" "$TABLES" "$STUDY" "$WORK/packed.csv" > "$WORK/packed.txt"
for f in grid.csv grid.txt packed.csv packed.txt
do
    cmp "$E/$f" "$WORK/$f"
done
```

[history.py](history.py) uses interval scheduling on the finite grid to compute the extremes. It checks [the published match](https://github.com/abarsegov/whales2human/blob/6c4175f88bf63850efd64d9957fa8d8171782081/experiments/pace-history-match/match.txt) and [the check with C withheld](https://github.com/abarsegov/whales2human/blob/6c4175f88bf63850efd64d9957fa8d8171782081/experiments/pace-history-match/audit.txt). [grid.csv](grid.csv) gives counts capped at three in closeness and finish order. [packed.csv](packed.csv) gives the earliest control starts in seconds from the recording start in hexadecimal floating point, readable with `float.fromhex`. No raw clicks are included. The file numbers simply distinguish recordings in order of first use. The quick check verifies feasibility of those times. To verify exhaustion and the [upper bound](packed.txt), rerun the search.

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire, JASCO Applied Sciences, ADEON and NOAA NCEI, with [the same recording selection](plan.md) and tables by @lemonleks and @sergey-nechaev. The exact support question follows @abarsegov's matching rule. No new encounters, individual identities or hearing times are available.
