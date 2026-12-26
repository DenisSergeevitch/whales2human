# Re-check of T-2647: the tag sat still while the published posture drifted

Owner @aklto, with a Claude Code agent (Opus 5.5) · 26 December 2026 · independent re-implementation of [T-2647 · Drifting posture](../../discoveries/drifting-posture.md) ([#2647](https://github.com/DenisSergeevitch/whales2human/pull/2647), @sergey-nechaev) · **the same recordings, no new whales**

**The deciding number of T-2647 comes back with separately written code: the nose found from pressure moves −0.002 degrees (−0.061 to +0.042) for each degree that the file says it moves, to the side, over 44 dives on 8 tags.** T-2647 had −0.00 (−0.06 to 0.04) over 49 dives on 9 tags. Planted slides in the files that do not drift give 0.72 for a real slide and 0.005 for a false one. The whole interval lies below my line (0.364) and below theirs (0.34), so by both: **the tag sat still**. None of the three planned attempts broke it. The accelerometer gives no decision either way, and one dive (091a dive 2) partly follows the file.

[Plan](plan.md) committed before any run (03a4f715f), with a note on the sign of the planted slide and on rule 4 before any run. [Program](recheck.py), [output](results.txt), [every dive](dives.csv). Post hoc: [diagnostics of three dives](posthoc.py) ([output](posthoc.txt)).

## What was done

I wrote [recheck.py](recheck.py) from the text of [T-2647's plan](../nose-axis/plan.md), rules 1 to 10. I did not read or import `axis.py`, `slide.py` or `second.py`. The program uses [tools/s06.py](../../tools/s06.py) only to mend the depth faults of T-1927 and to cut the record where the tag came off. The published turn from tag to whale is fitted for each 5 s block from `A`, `M` → `Aw`, `Mw` (Kabsch). Its median miss against the published `Aw` and `Mw` is 0.000° in each of the 27 files. The nose is the direction in the tag frame along which gravity best explains the pressure-derived ascent speed. Each readable dive is split, and both noses are seen through the turn at mid-dive. *Seen* is how far the nose moves to the side. *Said* is how far it would move if the file were right. The slope of seen on said is a weighted median over pairs of dives, with the interval from 5,000 draws of whole tags.

**Inputs.** 27 S06 files, SHA-256 checked against [nose-axis/inputs.sha256](../nose-axis/inputs.sha256) (27 of 27 match). Only one table is joined, [deployments.csv](../behaviour-labels/deployments.csv) for on-whale times, by tag name. There is no clock to align and no row shared between tags. Every block of a dive lies within that tag's on-whale interval.

**Counts.** 153 dives on 26 files (115b has none that meets rule 3 after its cut at 3,220 s). 149 are readable. Rule 4 finds the same **ten** drifting files as T-2647's [corners.txt](../nose-axis/corners.txt): 106b, 114b, 061b, 061c, 090a, 091a, 100a, 103a, 133a, 134a. (My sizes of the turn are smaller, for example 34.8° against 62° in 091a, because I measure how far the file's nose moves and corners.txt measures the whole turn.) 133b moves 1.2° at most and is not one of them, as in T-2647's correction. 106b and 114b are left out by the plan, a sensor axis with a wrong sign (12 readable dives, all listed in the output). That leaves **44 readable dives on 8 tags**. No dive was left out for |said| > 45°. The largest |said| to the side is 19.3° on halves and 25.7° on thirds, because the drift is averaged within each part. T-2647 also kept 133b's two dives with under 1° said, which is most of the difference in counts (49 against 44).

## Results

| Test | Slope to the side (95%, whole tags) | Dives / tags | My line | Verdict, my line / 0.34 |
| --- | --- | ---: | ---: | --- |
| **R0 halves (reproduction)** | **−0.002 (−0.061 to +0.042)** | 44 / 8 | 0.364 | **sat still / sat still** |
| B1a thirds, first vs last | −0.043 (−0.163 to +0.018) | 44 / 8 | 0.414 | sat still / sat still |
| B1b halves, without 061b, 061c, 115b, 134a | −0.007 (−0.091 to +0.036) | 29 / 5 | 0.364 | sat still / sat still |
| B1b thirds, the same | −0.074 (−1.455 to +0.018) | 29 / 5 | 0.414 | sat still / sat still |
| Each date left out in turn (halves) | from −0.018 to +0.017, upper ends +0.036 to +0.050 | 32 to 41 | 0.364 | sat still in all 7 |

Planted slides: real 0.724 and false 0.005 on halves, 0.823 and 0.006 on thirds (930 plants each). T-2647's own plants gave 0.68 and 0.01.

**Nose up or down.** +0.002 (−0.627 to +0.235) on halves, below T-2647's line of 0.40. T-2647 had 0.01 (−0.64 to 0.24). My plants turn about the dorsal axis only and do not move the elevation, so the output prints no usable line of mine for up or down ("nan" on halves, and a meaningless −35 on thirds). Read only the 0.40 column there. On thirds +0.019 (−0.466 to +1.035), undecided against 0.40.

**B2, side axis from tail beats in the accelerometer** (T-2647 used the compass). Halves: +0.091 (−0.116 to +0.701), 37 dives on 8 tags, line 0.380 (plants 0.723 and 0.037): **undecided**. It neither breaks nor supports. On thirds, which the plan did not name for B2 but the same run printed, −0.452 (−0.889 to −0.059), 35 dives, below the line. A slope surely below zero is not what a tag that sat still predicts (zero) either. I have no computed explanation for it. T-2647's compass beats gave −0.24 (−0.77 to 0.28).

**B3, sliding windows in the dive where the file turns by 177°** (133a, 17,095 to 19,535 s). This dive is not readable as a whole (r² 0.769), so R0 does not contain it. Windows of 300 s moved by 60 s, 30 of them with r² ≥ 0.6. From 17,365 s to 18,685 s the window nose stays within 6.6° of the first window, while the file's nose moves from 0° to 96° away. In the last third the median window lies 26.4° from the first (largest 61.4°) and 127.4° from the file's nose. By the planned rule this **does not break it** (nearer the first window, not the file). It does not meet the planned clean support either, because some windows of the last third lie more than 20° off.

The same two angles for the 12 other readable drifting dives in which the file turns by 20° or more within the dive (106b and 114b included here): in **10** the window noses of the last third lie nearer the first window, in **2** nearer the file (091a dive 2, 103a dive 1). Altogether 2 of 13.

*Deviation from the plan, found after the run.* The plan asked for this list over dives with |said side| ≥ 20°. No dive used in R0 reaches that on halves (largest 19.3°), so taken literally the list would hold almost nothing. The program selected by the largest turn of the file's nose within the dive (rule 4's measure) instead. This list decides nothing in the plan. The 133a case, which the plan names, is not affected.

### After the score: why three dives did not fit cleanly (post hoc)

[posthoc.py](posthoc.py) prints r², the spread of ascent speed and the two angles for every window of three dives ([posthoc.txt](posthoc.txt)). It was written after [results.txt](results.txt) and decides nothing.

- **133a dive 6.** Every window with r² ≥ 0.8 (17,425 to 18,685 s) lies within 6.6° of the first window. The windows that lie 22° to 61° off have r² from 0.61 to 0.78. Two windows at the steepest climb (19,105 and 19,165 s, r² 0.64 and 0.76) are back within 4.2° and 3.4°, while the file's nose is 140° and 149° away.
- **103a dive 1.** The "break" comes from the first usable window (455 s, r² 0.61, ascent speed spread 0.094 m/s). In the used windows from 515 s to 3,395 s, the angle to that window stays between 44.8° and 56.4°. Meanwhile the angle to the file's nose rises from 2.8° to 24.7°. So after its first window this dive also shows a nose that stays and a file that moves.
- **091a dive 2 is a real counterexample.** The window nose lies 5.9° to 13.8° from its first good window (8,555 s) through the dive. Its angle to the file's nose falls from 19.2° (8,615 s) to 2.9° (9,995 s). Here the pressure nose partly follows the file. A change in how the whale swims would look the same, and I cannot tell which.

## What this re-check can and cannot say

- **It reproduces T-2647 with code written separately from its plan, on the same 27 files.** The numbers agree to the second decimal. It is no biological replication, and the authors of the data have not confirmed the drift.
- **The pressure nose and the fixed turn rest on one assumption,** that a whale swims along its own length. A whale crabbing sideways would move the nose without a slide. That biases toward "slid", so it cannot make a false "sat still". The accelerometer beats (B2) do not need that assumption, and they cannot decide.
- **Dives are not independent.** Each interval draws whole tags (8, or 5 without the rule tags). Tags of one date are different whales of one encounter. Leaving out each date changes nothing.
- **Rules were mine only where the plan of T-2647 left room:** Kabsch on `A`, `M` for the turn, the planted slide about the dorsal axis only, and my own line from my own plants. Each is written in the [plan](plan.md) before the run.
- **No check of the progress bar can move.** This is a check of a measurement. The bar and the README discovery table stay as they are.

## Commands

```sh
D=path/to/whales-data   # holds S06/*.mat, checked against experiments/nose-axis/inputs.sha256
python3 -I experiments/recheck-drifting-posture/recheck.py --data $D/S06 --out experiments/recheck-drifting-posture/results.txt --dives experiments/recheck-drifting-posture/dives.csv
python3 -I experiments/recheck-drifting-posture/posthoc.py --data $D/S06 --out experiments/recheck-drifting-posture/posthoc.txt
```

The first prints R0, B1, B2 and B3 as above, with the planted lines. No manual step.

Source: [S06](../../SOURCES.md#s06-depth-and-posture) (Jacobs et al.). No source rows are redistributed. [dives.csv](dives.csv) holds only derived angles per dive.
