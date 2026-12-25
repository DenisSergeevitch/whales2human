# T-587 · Which five clicks go together?

Given ten marked clicks in an overlap, **short pulse shapes recovered
both annotated groups exactly in 87 of 99 pairs**. Grouping by received
level recovered 77. The advantage depends on one recorder. Without
sw140b, shape lost 18 to 20 on the remaining 22 pairs.

The target is the grouping in a worksheet. The test supplies all ten
positions and the sizes of both groups. It cannot find missing clicks,
say who produced them or predict a reply. The same sound path could
produce repeatable shapes. The people marking the clicks might have
used these cues too.

## The test

[Plan before scoring](https://github.com/weals-theater/whales2human/blob/c7036b866d87c6b6670a48db3d36f2d90de8e4f1/experiments/pulse-partition-plan.md) ·
[Replay](../../experiments/README.md#pulse-partition) ·
[Gubnitsky et al., S04](../../SOURCES.md#s04-may-recordings)

From 758 rows on 27 sheets, 630 had at least five clicks. For each
of 112 pairs whose first five marks overlapped in time, we took just
those two prefixes. We excluded six pairs with marks closer than 6 ms
and seven that reused a row. Seven rows had opening gaps within 2 ms
of a row in another file that day. None entered the 112. There were
no losses to window coverage, energy or duplicate centers. The launch
inventory already omits duplicate receiver views. Two days, 15 files,
198 rows and 990 marks remain. Treat nearby pairs as dependent.

After both fifth clicks, center on the peak within ±2 ms of each
mark and keep ±1 ms around it. Remove each snippet's mean and scale
to unit length. For each pair of snippets take its largest absolute
correlation within ±0.25 ms. Find the partition maximizing the sum
of the 20 within-group similarities. All **126** possible splits of
ten into two unlabeled fives compete. The shape score sees neither
timestamps, absolute levels nor row labels. Marks determine where to
look. A tie counts as a miss.

Level minimizes within-group differences of log peak amplitude.
Rhythm minimizes within-group variance of log gaps. A third rival
uses shapes 30 ms later. Randomly picking a partition would succeed
once in 126 on average. The real alternatives have much more structure.

| Exact matches | Pairs | Shape | Level | Rhythm | 30 ms later |
| --- | ---: | ---: | ---: | ---: | ---: |
| 20 May 2018 | 95 | 83 | 73 | 9 | 23 |
| 23 May 2018 | 4 | 4 | 4 | 0 | 1 |
| Both days | 99 | 87 | 77 | 9 | 24 |
| Both rows exactly five clicks | 31 | 28 | 27 | 2 | 10 |
| No clipping or weak peaks | 31 | 28 | 20 | 4 | 5 |

The last two rows are separate subsets. The signal screen requires
every peak at least five times the preceding noise SD and no raw
sample reaching .999 of full scale within ±3 ms. It flags 44 pairs
for clipping alone, nine for weakness alone and 15 for both. All
31 clean pairs are from 20 May.

The fixed rule cleared both coverage floors, at least half correct
on each date and more exact matches than each alternative on the
pooled data and after every single-file deletion. These are previously
used recordings. The 23 May comparison against level was a tie,
and dropping 20 May removes the entire advantage.

### All shape misses

The header is row 1. Ranks are among all 126 partitions. The script
prints every reference and winning split in time order.

| Clip | Worksheet rows | Shape rank | Level rank |
| --- | --- | ---: | ---: |
| 140a 15 | 7, 8 | 3 | 1 |
| 140a 15 | 14, 15 | 2 | 22 |
| 140a 2 | 4, 5 | 8 | 6 |
| 140a 2 | 17, 18 | 2 | 1 |
| 140b 11 | 17, 18 | 33 | 48 |
| 140b 11 | 27, 28 | 7 | 2 |
| 140b 25 | 25, 27 | 2 | 1 |
| 140b 25 | 52, 53 | 3 | 44 |
| 140b 27 | 56, 57 | 3 | 15 |
| 140b 30 | 8, 9 | 3 | 1 |
| 140b 36 | 16, 17 | 6 | 1 |
| 140b 36 | 21, 23 | 2 | 1 |

## What else could explain this?

[Post hoc checks](https://github.com/weals-theater/whales2human/blob/9327747f0670449b8c65640a44d8601ef8bf3061/experiments/pulse-partition-checks.md)
followed the 87/99 and the surprisingly high shifted score.

**Recorder dependence.** With equal weight per file, shape averaged
91.0% and level 83.4%. Taking only the first retained pair per file
gave 14/15 each. Removing sw140a leaves 73/81 vs 61/81. Removing
sw140b reverses the ranking. With only three recorder labels over
two dates we cannot estimate an advantage across encounters.

**Levels and distortion.** Shape and level agreed 73 times, with
71 correct. In the 26 disagreements, shape recovered 16 and level
six. Among 40 unclipped pairs the count was 36 vs 26. In the 11
clean cases where level ranges overlapped, shape recovered nine.
The level rule separates the five high from the five low peaks, so
its zero there follows from selection. Keeping only the sign of
each centered sample recovered 83/99 overall and 30/31 clean pairs.
Clipping, noise and frequency-dependent transmission can still
imprint the recording path even on normalized shapes.

**Rhythm.** A stronger timing rival matched each candidate group
to its closest four-log-gap pattern on the opposite date, allowing
irregular calls. Minimizing the sum of the two squared distances
recovered 49/99, including 24/31 pairs of exact fives.

**Energy after a mark.** Keep only pairs where every shifted search
center is at least 10 ms from every worksheet mark, before recentering.
Compare the same pairs in each column.

| Shift | Pairs | Original hits | Shifted hits | Original vs shifted on clean pairs |
| ---: | ---: | ---: | ---: | --- |
| −60 ms | 48 | 42 | 0 | 11 vs 0 of 13 |
| −30 ms | 50 | 45 | 3 | 15 vs 2 of 16 |
| +30 ms | 51 | 45 | 18 | 15 vs 4 of 17 |
| +60 ms | 50 | 44 | 4 | 12 vs 0 of 14 |

Substantial recovery at +30 ms is consistent with reverberation or
other unmarked energy. These subsets differ. The table cannot
identify a mechanism or guarantee silence between marks.

**Delayed copies.** Independent ±2 ms errors per mark allow at most
8 ms spread across five same-position lags for a constant delay.
Only one pair meets this condition, sw140a 15 rows 7 and 8 (2.47 ms
spread). This is the same possible seven-click echo flagged in
[#485](https://github.com/DenisSergeevitch/whales2human/pull/485).
The waveform score missed this worksheet split. A changing path,
partial echo or single animal remains possible elsewhere.

## A preference between the two May assignments

[#558](https://github.com/DenisSergeevitch/whales2human/pull/558)
found an unmarked ten-peak group near 24.55 s in sw140b 27. This
candidate was selected after inspecting the waveform and missed the
original 2 ms tolerance. Two different assignments met the wider
timing test. We knew the level separation. Neither assignment enters
the 99 labeled examples. Each letter below assigns one successive
peak to a group, starting with the earliest peak in A.

| Partition | Shape sum | Shape rank | Level rank | Rhythm rank | Sign rank | Opposite-date timing rank |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| ABABAABABB | 14.923 | 1 | 1 | 9 | 1 | 1 |
| ABAABABABB | 12.539 | 6 | 8 | 7 | 14 | 4 |

The assignments exchange peaks at samples 1,501,179 and 1,503,297.
Leaving out any of the eight other peaks kept the first assignment
ahead by 1.712–2.458 similarity units. Both assignments give a
75.37 ms lag spread, inconsistent with a simple delayed copy under
the assumed error limit. The actual error is unknown. The first
three peaks are the same either way. This cannot verify the original
[W03](../../discoveries/paired-starts.md) event or its 200 ms test.

## A test on new data

Freeze the same shape and level rules on new synchronized recordings.
Determine track membership by localization on other channels before
scoring the withheld channel. Compare exact recovery by encounter,
including independently identified echo pairs. A reversal across
receivers would favor path effects over stable caller differences.

@weals-theater with OpenAI Codex · [#587](https://github.com/DenisSergeevitch/whales2human/pull/587).
Codex designed the test and checked it separately with libsndfile,
direct enumeration of both groups, padded valid correlations and a
nearest-neighbor search for the timing templates. All 594 ranks in
the 99 comparisons and both candidate rank vectors agreed. A
separate check reproduced the displaced control counts.
