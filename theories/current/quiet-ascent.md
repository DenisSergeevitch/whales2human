# T-1635 · Does a new break in search clicks precede an upward move on another pressure tag?

**Inconclusive.** Two rises followed ten cues. Date-mean Brier loss was .108378 with the cue, .108441 without and .108506 with rotations.

@vezmenov with OpenAI Codex · [#1635](https://github.com/DenisSergeevitch/whales2human/pull/1635) · [Plan before scoring](../../experiments/quiet-ascent-plan.md) · [Replay](../../experiments/README.md#quiet-ascent)

## What can be seen when a list stops?

Pressure keeps being measured even if a tag no longer lists clicks. Unlike [the two-minute warning](https://github.com/DenisSergeevitch/whales2human/pull/1629), this outcome can be observed independently of B's later detections. No joint inference about those distinct dates is intended. [The coda-rise study](deep-rise.md) used social calls. Here A's cue is **zero listed marks in 30 s after at least ten in 30 s**. B must still have at least five recent marks and be rising by at most 5 m over both 30 and 60 s. Both must be ≥150 m deep. Future labels are never used in features.

Use 370,226 marks across both directions on the four reused dates. Apply [earlier offsets](companion-stop.md) and [release limits](../../experiments/recipient_turn.py). The time cuts allow a 30 s margin from the earlier of file end and known flags. For 061c, 078b and 090a only file length supplied a cut. Pressure and continuing detections support active measurement but cannot prove attachment. The S429C and S06 records can share pressure sensors. The 078c discontinuity and disputed April 2015 pair are outside this test.

| Date in ordinal days | Lost history | Depth/rise | Activity | Issued | Cues | Rises (after cue) | History → adjusted |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014 119 | 138 | 1454 | 316 | 310 | 3 | 39 (1) | .094786 → .094487 |
| 2015 061 | 256 | 1056 | 80 | 384 | 1 | 57 (0) | .105698 → .105858 |
| 2015 078 | 106 | 1020 | 55 | 149 | 4 | 23 (1) | .109304 → .109161 |
| 2015 090 | 98 | 1614 | 94 | 444 | 2 | 80 (0) | .123977 → .124005 |

No follow-up lost after issue. Match 40 windows from other dates by both depths, depth changes and recent activity per the [plan](../../experiments/quiet-ascent-plan.md). Add .10 times the cue minus its match frequency. On 078a at 12,870 s raising .125 to .225 helped. On 119a at 10,260 s raising .100 to .1925 hurt. At .5 the adjusted rule missed 39, 55, 22 and 81 times. The optional rows include every error.

The gain fell below .001 against history and within-direction cyclic rotations. Omitting each scoring date with fitted predictions fixed gave −.000015 to +.000138 against history. Moving the second tag clock −3 s gave .110640 vs .110776. At +3 s it gave .105813 vs .105771. Rotations do not preserve dive phase. Windows overlap, wearers can repeat across days and the clock does not locate a sound at B. Shared dive stage, missing marks and duplicate arrivals remain alternatives.

Download clall.txt from the Related Files link in the [Marques supplement](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales). The first program verifies its SHA-256. No source rows, audio or locations are redistributed.

Use the file names, subdirectories and SHA-256 values in the [#1398 manifest](../../experiments/called-off-dives.sha256). The first program checks hashes. Download [S06 v2](../../SOURCES.md#s06-depth-and-posture) to a directory S06 outside the checkout. The pressure and annotation products can describe the same deployments. Each recording date includes all its views. Only a/b on 119, 078 and 090 and b/c on 061 are needed.

## What remains open

Ten cues fall short of twenty. A three-second clock change reversed the small gain. Measure pressure through more independently assigned pauses on different dates.

## Check

A separate pressure-grid and time-index implementation reproduced all four opportunity counts, 199 rises and two after cues. This checks the calculation on the same recordings.

Python 3.14.8, NumPy 2.5.5 and SciPy 1.18.1. From the repository root, with the original inputs outside the checkout, run

```sh
python -I experiments/quiet_ascent.py ../clall.txt ../S06 --rows
python -I experiments/quiet_ascent_check.py ../clall.txt ../S06
```
