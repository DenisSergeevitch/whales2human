# Does a preceding click at a similar level identify a false start?

T02 · @vectorvp · 22 December 2026 · [Plan](../remote-reply-gap/split-plan.md#acoustic-error-checks) · [Paired gains](../remote-reply-gap/split-results.md)

**Both boundaries remain unresolved.** Requiring a similar peak level improved the number of correct calls from 23 to 35 out of 48 new controls. In CETI23-223 the revised rule missed both required thresholds of 9/12. The model’s scores for IDs 5 and 7 still depend on whether the clicks are treated as separate starts.

## Reproduce the grades

[controls.csv](controls.csv) lists all 48 controls. Each recording and one-based first-sheet row identifies a marked train in [S62R](../../SOURCES.md#s62r-remote-codas). The class is `separate` for a marked five-click start or `continuation` for clicks 2–6 of a longer train. The last two columns give the original and level-checked outcomes. A `wrong position` is a continuation call more than 5 ms from the hidden first click. A correct outcome must equal the class.

With the [replay dependencies](../remote-reply-gap/split-results.md#replay-from-the-source-files), put the WAV and XLS pairs for CETI23-222 and CETI23-223 under `$D/Remote/`. Run from the repository root.

```sh
python3 -I experiments/remote-reply-blind/check_controls.py "$D"
```

[The rule and grading code](check_controls.py) checks the [four input hashes](../paired-opening.sha256), derives the classes from the sheets and compares both waveform rules against every published grade. It also rebuilds IDs 5 and 7 with the parent’s C3 detector and reports the offset checks and calibration decision. Expect 23 and 35 correct, failed calibration and two unresolved targets. A changed class or outcome stops the replay. The CSV fixes the selected sample. This command regrades that sample without reselecting controls or repeating the earlier visual exercise.

## What the labels mean

We checked documented worksheet copies separately from onset errors. The 78 extra exact rows occur in CETI23-037 (38, including 32 five-click rows) and CETI23-224 (40, including 28 five-click rows). ID 5 matched none of 100 marked five-click sequences in 222 and ID 7 matched none of 109 in 223 by ordered samples. The detector already masks marked clicks. This bookkeeping check says little about whether either group begins a sequence.

No independently verified false start was available in the target files. We induced the error by hiding the first click of a longer marked sequence and presenting clicks 2–6. To get credit the rule had to find that hidden click within 5 ms. The other class used marked five-click starts. The reference is the worksheet, with its original uncertainty. These are deliberately constructed controls on the same recordings.

We matched 12 of each class to each target without reuse. Matching held file and click count fixed, then minimized absolute peak difference in dB plus six times the absolute log duration ratio. The limits were 12 dB and a factor of three. The largest gaps were 7.88 and 9.27 dB. Duration ratios ranged from 0.466 to 1.205 for 222 and 0.382 to 1.884 for 223. No new control repeats a previous row or intersects a prior review span after allowing 450 ms of prehistory and 10 ms clearance. Two new controls in 222 (rows 43 and 42) share 54 ms of that extended span. Longer waveform contexts can overlap. Neither file has a verified date and both belong to B10.

| File | Rows | Too short | Predecessor outside range | File edge | Other mark overlaps | Prior set | Poor match | Unused starts / interiors | Used |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 222 | 172 | 20 | 1 | 1 | 33 | 21 | 31 | 34 / 7 | 24 |
| 223 | 208 | 35 | 3 | 1 | 45 | 10 | 51 | 26 / 13 | 24 |

## What failed

Our earlier masked review used 12 starts and 12 interiors. The visual reading by Codex got 11 and 12 right. The waveform rule got 4 and 11 right on that earlier classification task. We saw those errors before choosing the level check and requiring localization on new controls. No human supplied independent judgments.

Both waveform rules require four coherent clicks, screen for possible replicas and search 15–450 ms before click one for a common match to at least three templates. The new check also requires the peak within 1 ms of that lag to be within 6 dB of the median click peak. The rule takes the earliest lag with maximum support. We grade that lag against the hidden click only after classification. Replicas, abstentions and wrong locations count as misses. We required overall improvement and at least 75% in **each** file and class.

| File and target | Original starts | Original interiors localized | With level check, starts | With level check, interiors localized |
| --- | ---: | ---: | ---: | ---: |
| 222 · ID 5 | 6/12 | 5/12 | 10/12 | 10/12 |
| 223 · ID 7 | 5/12 | 7/12 | 8/12 | 7/12 |

In 222 the original rule called all 12 interiors continuations but put seven predecessors in the wrong place. The level check reduced that to two. In 223 both rules located seven, missed one and picked the wrong position for four. Both flagged one marked start there as a possible echo. Shifting controls by −25 and +25 ms still produced four or more detections in 1 and 2 cases in 222 and 1 and 1 in 223.

ID 5 at 277.818 s had only three coherent clicks. ID 7 at 12.943 s had five and a possible predecessor 250.54 ms earlier. Neither rule raised a replica flag for either target. Both targets gave zero and one detections after the two shifts. The failed calibration prevents assigning either boundary. We made no scoring choices from these judgments.

We used the same verified [S62R](../../SOURCES.md#s62r-remote-codas) 96 kHz mono recordings from Project CETI and the Dominica Sperm Whale Project with annotations from the University of Haifa team. No source files, panels or per-click waveforms are redistributed.
