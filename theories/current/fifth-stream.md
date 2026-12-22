# T-636 · Which of two tracks gets the next click?

On the two May dates, a simple rule assigned **120 of 127** new marks
to the worksheet row that contained them. Let level and rhythm decide
when they agree. Otherwise use the shape of the pulse. In the 36
disagreements, shape chose the recorded row 30 times, level 22 and
rhythm 12. Removing the dominant recorder left only **one** extra
correct assignment over level.

[Plan](../../experiments/fifth-stream-plan.md) ·
[Replay](../../experiments/README.md#one-new-mark) ·
[Gubnitsky et al., S04](../../SOURCES.md#s04-may-recordings)

## The information available

In [#587](https://github.com/DenisSergeevitch/whales2human/pull/587)
we grouped ten marked clicks after both five-click prefixes ended.
Here we get just four **already grouped** marks and the time of the
next mark. It could even belong to a third row. We have to assign
that mark 3 ms after its timestamp. We do not search for the mark
as in [#283](https://github.com/DenisSergeevitch/whales2human/pull/283),
or infer the Focal label of a new series as in
[#589](https://github.com/DenisSergeevitch/whales2human/pull/589).

Take consecutive marks on one recording. The first four must be
ABAB or ABBA, with A the first row encountered. Allow 600 ms from
first to fourth and 600 ms from fourth to fifth. Require gaps
over 6 ms. Keep the first qualifying decision and never reuse either
history row in later histories. The fifth mark's row and the final
lengths are hidden. The fifth mark means fifth **in this window**.
No fitting. Both recording dates were previously examined.

- **Level.** Center at the largest absolute deviation from the local
  mean within ±2 ms. Choose the row with the smaller mean absolute
  difference in log peak deviation from the new mark.
- **Rhythm.** For each row compare the gap since its last mark to
  its preceding gap. Choose the smaller absolute log ratio.
- **Shape.** Demean and normalize ±1 ms around each center. Choose
  the higher average similarity of the new pulse to the row's two
  pulses. Similarity is maximum absolute cross-correlation over
  ±15 samples (0.25 ms), with zero padding.
- **Earlier control.** On a disagreement use the same shape rule
  with all five windows shifted 30 ms earlier. A tied decision
  within 1e−9 counts as an error.

## Results

The 27 launch worksheets contain 758 rows and 4,421 marks. Of 4,313
five-mark windows, 3,910 had a different history, 69 failed the time
limits, eight had close marks and 199 reused a history row. No losses
to coverage or energy. In the 127 retained windows from 17 files the
target was A 59 times, B 66 and another row twice. No abstentions.
No two retained windows in different files on one day matched all
four gaps within 2 ms. These are dependent observations on two dates.

| Sample | Windows | Level | Rhythm | Shape alone | Shape breaks disagreements | Earlier control |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| All | 127 | 112 | 102 | 114 | 120 | 110 |
| 20 May 2018 | 107 | 93 | 86 | 94 | 100 | 93 |
| 23 May 2018 | 20 | 19 | 16 | 20 | 20 | 17 |
| Without sw140a | 109 | 95 | 89 | 100 | 103 | 95 |
| Without sw140b | 38 | 36 | 29 | 34 | 37 | 32 |
| Without sw143a | 107 | 93 | 86 | 94 | 100 | 93 |
| Disagreements | 36 | 22 | 12 | 30 | 30 | 20 |
| Clean | 45 | 39 | 42 | 43 | 45 | 43 |

The planned comparison passed, including recorder deletions. The
gain over level is 6.30 percentage points pooled and 2.63 to 7.34
points deleting one recorder. With only two dates, this range
describes sensitivity, not expected precision on other encounters.
The clean screen excluded 63 windows for clipping alone (≥.999 full
scale within ±3 ms), 13 for weak peaks alone (peak below five times
the SD from 20 to 5 ms before the mark), six for both.

### Seven errors

Use first-sheet rows with header 1 and one-based rank of the target
among all marks in the file. X denotes a third row. Both such cases
were charged as misses.

| Clip | Rank | Rows A, B | Level | Rhythm | Shape | Combined | Recorded |
| --- | ---: | --- | --- | --- | --- | --- | --- |
| 140a 15 | 54 | 9, 11 | A | B | A | A | B |
| 140b 11 | 78 | 13, 14 | B | B | A | B | A |
| 140b 11 | 98 | 17, 18 | A | B | A | A | B |
| 140b 11 | 161 | 27, 28 | A | B | A | A | B |
| 140b 25 | 302 | 49, 47 | B | A | A | A | X |
| 140b 30 | 42 | 8, 9 | A | B | B | B | A |
| 140b 36 | 169 | 29, 30 | A | B | A | A | X |

## Could timing and level alone do as well?

[Checks after seeing the scores](../../experiments/fifth-stream-checks.md).
Simply switching away from the fourth mark's row got 76/127.
Adding the two log costs for each row got 116/127. Even choosing
one fixed relative weight in hindsight could do no better in this
family. For weight w between zero and one, the difference between
rows in w × level cost + (1 − w) × rhythm cost is linear. We tested
both endpoints and a midpoint between every consecutive pair of cuts
including the endpoints. A tie earns no credit. Nonlinear alternatives
remain possible.

- The combined rule fixed nine level mistakes and introduced one.
  By file, seven favored it, one favored level and nine tied. On
  23 May just five decisions were disagreements, with five correct
  vs four for level. Keeping the first window per file gave 17/17
  vs 16/17. Dropping third rows gave 120/125 vs 112/125.
- All 635 worksheet positions were distinct. No subsequent mark
  lay within 6 ms of a target. Requiring all nominal control times
  more than 6 ms from all marks left 28 disagreements. Shape got
  25 right, earlier shape 18 and switching rows ten. The earlier
  audio could still contain useful energy.
- A constant delay between the two histories, first to first and
  second to second, permits at most 8 ms change in signed lag with
  ±2 ms error per mark. Removing the five compatible cases left
  115/122 vs 107/122 for level. This check assumes the error bound
  and cannot eliminate partial echoes or changing paths.

An independent implementation read the same FLACs with libsndfile
and compared shifted dot products. It reproduced the 127 windows,
their labels, flags, all 635 rule decisions and the 116-hit bound.
This checks computation on reused data.

## Next test

The grouping may reflect the annotators' own cues or a stable sound
path. Even the earlier grouping was supplied. There is no independent
caller assignment, direct-path guarantee, evidence of hearing or
demonstrated response. On new dates, localize arrivals independently
on a synchronized array. Supply the four earlier assignments and
measure whether shape still corrects more level mistakes than it adds
on each receiver, counting third sources as errors. A separate test
would need to feed back predicted assignments to measure drift.
