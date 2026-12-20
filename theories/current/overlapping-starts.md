# T-104 · Two whales start codas together, and do not wait for the other to finish

**While whale A is clicking a coda, whale B starts its own coda about 1.8 times as often as the two whales' own rhythms predict.** B does not wait for A to finish. Starts are just as common in the coda-length before A begins, and *less* common in the coda-length after A ends. When B does start, the timing does not depend on how long A's coda lasts. This is closer to two voices starting at the same time (chorusing) than to listening and then replying.

[Plan, frozen before scoring](../../experiments/coda-overlap-plan.md) · [scorer](../../experiments/coda_overlap.py) · [post hoc challenges](../../experiments/coda_overlap_posthoc.py) · [S01 dialogues](../../SOURCES.md#s01-dominica-dialogues) · related work: [Schulz et al. 2008](../../SOURCES.md#s13-schulz-overlap)

## What we measured

For every coda of role A, we took its length `d`. A typical coda lasts about 1 s. We counted role B's coda starts in three windows of that same length:

- **before:** the `d` seconds before A's first click
- **during:** from A's first click to A's last click
- **after:** the `d` seconds after A's last click

The expected count comes from rotating all of B's codas by a random shift within the same dialogue segment, wrapping round at the end. This keeps both whales' own rhythms and the session. It breaks only the alignment between them. One tag per date. Each role pair is counted in both directions.

## Result: the frozen rule, scored once

| Dates | Before | **During** | After | During: dates above 1 | Rule |
| --- | ---: | ---: | ---: | ---: | --- |
| 7 development | 651 vs 361.6 (1.80) | **663 vs 374.6 (1.77, p = .001)** | 255 vs 362.5 (0.70) | 6 of 7 | chorus candidate |
| 6 later | 107 vs 53.0 (2.02) | **109 vs 55.9 (1.95, p = .001)** | 41 vs 53.9 (0.76) | 4 of 4 eligible | excess confirmed |

The plan predicted a *deficit*, meaning turn-taking. That prediction failed.

Under the frozen rule, the later dates confirmed the excess. They are not new encounters. Other questions used them in [F04](../failed/dive-state.md) and in many PRs, but this statistic had never been computed on them.

- **Alternate tag on multi-tag dates:** 110 vs 70.8 during (1.55).
- **Dropping any one development date:** the ratio during A's coda stays between 1.40 and 1.84. The lowest, 1.40, is without 2 March 2015, which supplies 372 of the 663 starts.
- **Pairs without the tag wearer** (roles 2 and up only): 166 vs 100.0 (1.66), so the effect does not depend on the wearer. Masking by the loud wearer could only *hide* overlapping starts. If masking matters, the true excess is larger.
- **No end-locking:** B's start delay has a slope of −0.10 against A's coda length, inside the null band [−0.16, 0.39] (n = 1,805). A whale that heard the whole coda and then replied would give a slope near 1.

**Independent check.** A separate agent reimplemented the plan from its text alone, without seeing the scorer. It matched every observed count: 651/663/255 and 107/109/41, and 402 and 72 pairs. Its expected values differed only by random-draw noise, for example 373.7 vs 374.6.

## Post hoc: is it duplicate marks or echoes?

The before and during windows show the same excess. That is the pattern one coda would leave if it were marked under two roles a few milliseconds apart. Sample rows: in row 33 versus row 34 (sw061b001_124), role 2 starts 36 ms after role 1. Its third gap, 311 ms, roughly equals role 1's last two gaps added together (167 + 149 ms). That looks like the same coda with one click missed.

Most overlaps are not like this. Of the 621 overlapping pairs on the development dates, 559 have gaps differing by more than 30 ms. Their starts are mostly 0.1–0.7 s apart. These checks were written after we saw the result.

| After dropping B codas that start within 100 ms of an A coda, or copy its gaps within 30 ms | Development | Later |
| --- | ---: | ---: |
| During, rotation null | 534 vs 342.2 (1.56, p = .001) | 55 vs 42.6 (1.29, p = .09) |
| During, local shift of 2–10 s (keeps the activity bout) | 517 vs 382.7 (1.35, p = .001) | 51 vs 38.3 (1.33, p = .08) |
| During, local shift of 2–30 s | 517 vs 351.2 (1.47, p = .001) | 51 vs 32.0 (1.59, p = .002) |
| After, rotation null | 253 vs 331.4 (0.76) | 38 vs 40.9 (0.93) |

The local nulls draw one shift per B role per recording, as the frozen null does. An earlier version drew one per A→B pair, which made the null slightly too narrow. @RenatBogdanov found this in review. The correction changed no verdict.

**What survives the duplicate filter.** On the development dates the excess is robust. On the later dates it keeps the same direction but no longer passes p ≤ .05 under the planned null. A good part of the later-date excess came from near-identical marks.

The dip after A's coda ends holds on the development dates only.

## Why the 2023 birth encounter cannot test this

The obvious independent check is [S05](../../SOURCES.md#s05-birth-encounter): a different encounter, annotated by a different team. It cannot be used, for two reasons.

- Its codas came from an automated annotator that works on 7-second buffers of a single omnidirectional hydrophone.
- The annotator's authors write that *"no classifier is currently proposed to distinguish between codas of individual whales"* ([Gubnitsky et al. 2025](https://doi.org/10.1038/s41598-025-97009-z), the S04 paper).

The `SegmentWhale` column behaves like an order count within such a segment. It is not a voice. In all 17 files, **every** coda labelled *k* > 1 has a label *k* − 1 coda in the preceding 7 s. That holds for 1,266/1,266 label-2 codas and 1,762/1,762 overall. A whale identity would not give 100%.

Label 2 therefore exists only when it overlaps or closely follows label 1. Any cross-label timing in S05 is built in by the labelling, whether it points to an excess, a deficit or a turn. We did not run the overlap test there.

Several open PRs use S05 labels as "local roles" or "local tracks" in cross-voice tests: #22, #38 and #42. Their S05 transfers should be re-read with this in mind.

```sh
python3 -I experiments/s05_labels.py "$D/S05/Haifa_annotations.csv"
```

## What this means, and what it cannot show

The first sound of A's coda predicts that B is *more* likely to begin within about one coda length on either side of it. It does not predict that B will begin once A has finished. In this sample, A's coda does not mark a turn boundary that B respects.

This fits the [Schulz et al. 2008](../../SOURCES.md#s13-schulz-overlap) report that codas fall within 2 s of another whale's coda more often than chance. It also fits [W03](../../discoveries/paired-starts.md), where the second voice started before the first voice's second click. It sharpens both: the excess sits around A's *start*, and the slot right after A's *end* is under-used.

**Limits:**

- Roles are local labels assigned after the fact.
- Overlapping clicks could have been split between roles incorrectly.
- Annotators may look harder near a coda they have already marked.
- Shared events (both whales reacting to the same thing) are not excluded.
- One date dominates.
- The later dates are reused recordings.

None of this shows intent, a reply or a meaning. It is a timing association in one annotation table.

**Next decisive test.** Use an independently annotated recording, preferably with two tagged whales or an array that separates the voices by direction. Then:

1. Count starts during, before and after the other voice's coda against the same rotation null.
2. Report waveform evidence for every overlap closer than 100 ms.

If the excess holds when the voices are separated by sound path, the chorus explanation stands. If it disappears, this was an annotation artifact.

## Reproduce

```sh
python3 -I experiments/coda_overlap.py "$D/S01/sperm-whale-dialogues.csv"          # frozen rule, about 10 s
python3 -I experiments/coda_overlap_posthoc.py "$D/S01/sperm-whale-dialogues.csv"  # post hoc filter and local nulls, about 20 s
```

**Correction after the plan.** The plan's year rule ("1xx = 2014") mislabelled four later tags (100, 115, 133, 134) as 2014. The scorer now treats only tags 106, 114 and 119 as 2014. This changes the printed dates only. The split between development and later dates, and every count, are unchanged.
