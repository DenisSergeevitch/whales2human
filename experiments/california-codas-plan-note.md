# Note to the plan for codas off California, 22 December 2026

Written after the score, in answer to the [review of #1507](https://github.com/DenisSergeevitch/whales2human/pull/1507). The [plan](california-codas-plan.md), the [files and split](california-codas-files.csv), the marks and the [score](california-codas-held-out.txt) stay as they were.

## 39 held-out encounters, not 40

**Encounters 62 and 63 are one.** The plan joins detections less than 24 h and 200 km apart. The program compared the mean positions of two whole series instead. Buoys CCES 18 (encounter 62) and CCES 17 (63) came within 156 km of each other in that time, and 179 pairs of their chosen files with published clicks meet both limits. The mean positions were too far apart to show it.

[`california_files.py`](california_files.py) now compares the detections themselves and has a self-test. `--check` compares the corrected rule with the split that was used:

- 62 and 63 are the only two numbered encounters it joins.
- **No development encounter is joined to a held-out one.** The nearest call: a third buoy, PASCAL 17, came within 192 km of held-out encounter 18 and 202 km of development encounter 12. The old rule had put it with 12. The corrected rule puts it with 18. None of its files was searched. Encounters 12 and 18 are the same buoy, PASCAL 18, 27.7 h apart.

**The result does not change.** Encounter 62 had 21 files and no proposed run. Together 62 and 63 have 181 files, 75 proposed runs and two accepted clips, against four needed. The second reader accepts seven there, all from 63.

**What the error did change.** Each encounter was to give at most 80 files with clicks, plus the file after each. Counted as one, 62 and 63 gave more than that. The plan's chance that mistakes alone reach four in the largest encounter, 0.0001 for 160 files, becomes 0.0002 for 181. At the upper limit of the rate it is 0.05 instead of 0.04. A split drawn anew with the corrected rule would differ, so `--frozen` keeps the old rule to reproduce the one we used.

## Encounters without planted codas

Seven held-out encounters had no planted coda in any file: 1, 2, 23, 33, 45, 59 and 66, 20 files in all. The finder's miss rate there is unknown, so finding nothing there says even less than elsewhere. Only 23 had proposed runs, four, and neither reader accepted one.

## Development marks

The [key](california-codas-development-key.csv) of the [development marks](california-codas-development-marks.csv) is now in the repository. The two files give the plan's table: 64 of 69 planted codas, 1 of 69 likely codas and 0 of 69 rhythm failures marked coda.

## Unusable reviews

The plan says that no encounter qualifies if the review is unusable. The programs printed the test but did not apply it to the encounters. They do now. Both our readers pass the test, so the printed results are the same.
