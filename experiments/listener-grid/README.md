# What changes when the listener grid moves?

[T-3831](https://github.com/DenisSergeevitch/whales2human/pull/3831)
· @Serouce · 27 December 2026 · Exploratory [measurement check](../../theories/current/listener-grid.md)
for the [slow-click guide](../../theories/current/slow-click-summary.md)

**The pooled four-point decision survives every grid origin we tested.
The direction of an individual change can reverse.** The two questions
were [specified before scoring](https://github.com/Serouce/whales2human/blob/6e986b4ab3f678c0cb975284358d0a72469775a2/experiments/listener-grid/plan.md).
The [sound check](follow-up.md) and [calibration comparison](calibration-plan.md)
followed the results. The first set of local examples failed the
same-angle check on sound. They are retained below.

## A minute on each side

We used [T-2038](../slow-listeners/plan.md) by @abarsegov. An active
five-second bin contains at least two peaks from the selected sector.
Take the difference in active bins after and before a slow series,
divide by 12 and average over start–direction pairs. Report percentage
points. The decision requires at least 300 pairs, 12 weeks and an
interval strictly inside ±4 points.

The two deployments cover 6,349 recordings. There are 737 bouts in
615 recordings on 206 dates. Of these, 512 starts in 470 recordings
on 182 dates meet the spacing and coverage rules. We keep all 470,
including 53 files without a qualifying published listener. The
eligible starts run from 2 May to 16 December 2022 on AMAR511
and 16 May to 11 December 2024 on AMAR370. All dates were used
before. No training or independent holdout.

| Source at the original grid | Starts with a sector | Files | Dates | Weeks | Pairs | Active before / after |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Published rows | 449 | 417 | 168 | 54 | 1,047 | 3,399 / 3,274 |
| T-3151 reconstruction | 448 | 416 | 168 | 54 | 1,048 | 3,352 / 3,213 |
| Array conversion below | 449 | 417 | 168 | 54 | 1,038 | 3,364 / 3,229 |

The first row uses 977 distinct listener rows. A listener can count
at more than one start. Recomputing the [printed result](../slow-listeners/test.txt)
gives −0.995 points (−2.713 to +0.481). The original comparison
at random times gave 0.0 (−1.8 to +1.3). Our reference for the
measurement check is the same file, clock and caller at phase zero.
Using the individual peaks with the [review axes](../slow-silence-selection/marks.md)
gives −1.105 (−2.826 to +0.377). Removing the one-millionth degree
rounding at zero changed no file's pair or active counts.

## All positions within one degree

At a fixed angle the detector takes the busiest candidate sector
and suppresses its neighbours even if its click gaps fail. We
repeat that search from scratch for the whole recording. Every
peak enters and leaves at a known edge. [grid.py](grid.py) enumerates
the strict boundary and the open cell after it. One integer key
unit equals 0.0000005° in the main search. Priority starts at
−180° plus the offset. The tested family ends just short of 1°.

[Weekly results](result.txt) draw whole weeks 4,000 times. The last
column first allows the two origins to vary **even between draws**,
then takes the outer percentiles. This bounds every fixed choice.
It is deliberately wider than the range of actual fixed intervals.

| Search | Pairs | Point range | Outer weekly limits |
| --- | ---: | ---: | ---: |
| Primary, separate origins | 1,039–1,051 | −1.252 to −1.073 | −3.062 to +0.478 |
| Reverse order on ties | 1,041–1,051 | −1.272 to −1.042 | −3.079 to +0.489 |
| Round to 0.0001° | 1,039–1,051 | −1.252 to −1.073 | −3.062 to +0.478 |
| Omit busiest week, 81 original pairs | 957–968 | −1.568 to −1.383 | −3.372 to +0.241 |
| 2022 alone, 30 weeks | 580–585 | −2.205 to −1.998 | −4.612 to +0.296 |
| 2024 alone, 24 weeks | 459–466 | −0.054 to +0.091 | −2.479 to +1.820 |
| Array conversion, separate origins | 1,034–1,048 | −1.180 to −0.917 | −2.933 to +0.616 |

The primary search with **one common origin** gives −1.244 to
−1.089. Allowing independent choices gives 127,622 and 103,439
boundaries and equally many open cells in the two deployments.
These reduce to 144 and 138 distinct arrays of weekly counts and
changes. All choices contribute the same 54 weeks.

[check.py](check.py) regroups peaks by direct distance at zero and
the reported extrema. No differences. It also takes all 19,872
products of the primary weekly arrays and draws weeks by indexing,
without optimizing a ratio. Every interval contains zero. The
lowest lower limit is −3.012 and the highest upper limit +0.428.
In 2022 alone **no choice** meets the four-point rule. All do
in 2024. Removing the busiest week retains the small-change verdict
but 730 of 13,824 distinct weekly products then exclude zero.
These [counts](check.txt) are neither angle widths nor probabilities.

## What starting from sound changed

A nearby sector means a unique centre within 6° of the printed
direction. With the review axes we recover 1,018 of 1,047 cases at
zero, 1,019 somewhere and 1,006 throughout. Five have both positive
and negative changes in open cells, four while always matched.
Independently, the **sum** over all fresh directions changes sign at
five of 512 starts. Eighteen of 470 files change their number of
selected sectors. Empty directions and zero changes cannot supply a sign.

We [selected all four continuously matched reversals](https://github.com/Serouce/whales2human/blob/cefd12afd2a42e895a05b1649234b5837dd7851f/experiments/listener-grid/follow-up.md).
On sound, one still reverses somewhere, but its positive angles
do not overlap the reconstructed positive angles. **None of four**
reverses at common settings for both signs. [First replay](witness.txt).

The [next check](https://github.com/Serouce/whales2human/blob/ce03fbe99af40b79927f48f665086853955b7916/experiments/listener-grid/calibration-plan.md)
uses the two published hydrophone matrices. The newer table stores
three components **before** normalization. Undo its matrix and
apply the older one before screening length and computing direction.
No listener labels enter the conversion. The release still rounds
components, loudness and correlation.

| Angles / length screen at zero | Nearby | Same signed change nearby | Exact centre | Exact centre and all 24 activity bits |
| --- | ---: | ---: | ---: | ---: |
| Review / release | 1,018 | 910 | 114 | 95 |
| Review / converted | 1,019 | 918 | 113 | 93 |
| Converted / release | 1,034 | 960 | 966 | 899 |
| Converted / converted | 1,037 | 974 | 988 | 930 |

Most of the large gain in the last column concerns the centre label.
Dropping exact-centre agreement, all 24 bits agree in **971 vs 900**
of 1,047 cases, 76 gains and five losses. Net agreement rose in 32
of 54 weeks and tied in 22. On the 1,016 matched by both methods
it rose to 951 from 899. Missing cases count as unrecovered.

The conversion selects **one earlier case and three others** with
opposite signs and continuous support. The following are angular
widths in degrees where the converted table and the sound agree
on the sign. File starts are UTC. The last two files share a date.

| File | Both negative | Both positive | Check |
| --- | ---: | ---: | --- |
| 25 Aug 2022 22:01:10 | 0.697510 | 0.149976 | Earlier case, passes |
| 17 Oct 2022 06:21:10 | 0.795885 | 0 | Fails |
| 12 Aug 2024 01:21:24 | 0.918231 | 0.017227 | Passes, changes centre index |
| 12 Aug 2024 11:01:24 | 0.117061 | 0.769995 | Passes, same index possible |

[All seven selected cases in six files](calibration.txt) are shown,
including the other three from the failed search. The original detector
reproduces all 18 published listener centres and full count strings
at zero. At the midpoints of the two selected sound cells for each
of the three examples, running the original functions at full angular
precision gives identical peaks in the two minutes. The [last example](../../theories/current/listener-grid.md#two-peaks-change-the-sign)
changes sign with just two extra peaks.

In all six files, all 5,745 usable peak rows agree on seconds and on
the rounded loudness, correlation and three components. In the
[October diagnostic](https://github.com/Serouce/whales2human/blob/dcd37a8de65c376bd5af5167175222a2d5dad167/experiments/listener-grid/calibration-plan.md)
three correlations above 0.4 become exactly 0.40. The strict cut
drops those peaks. Using rounded correlation leaves 81 peaks and
a positive region. Using the original correlation retains 84 and
removes that region in all four combinations of loudness and vector
precision. This explains one failed example.

The six files were selected by outcome. They check the mechanism.
They cannot estimate its frequency on unrounded audio. The pooled
bounds apply to the two reconstructions. No arbitrary per-file grid,
new caller timing, silent animal, depth change or recipient
identity was tested. [Masking](../../tools/known-faults.csv), motion
and echoes remain possible. No biological replication or progress change.

## Replay

From this folder use Python 3.11+ and a checkout with LF line endings.
Tested on Python 3.14.5, NumPy 2.4.6, DuckDB 2.0.1. Sound and array
checks also use SciPy 1.18.1, Numba 0.68.1 and SoundFile 0.14.0.
Keep assertions on. Below, `d` is a new directory outside Git.
Use the same shell for both blocks.

```sh
d=$(mktemp -d)
base=https://github.com/lemonleks/whales2human/releases/download/whale-minutes
for y in 2022 2024; do
  curl -fL "$base/$y.parquet" -o "$d/$y.parquet"
done
python3 -I test_grid.py
python3 -I run.py "$d" > "$d/result.txt"
python3 -I check.py "$d" > "$d/check.txt"
diff -u result.txt "$d/result.txt"
diff -u check.txt "$d/check.txt"
```

For the array conversion alone, `python3 -I calibration.py "$d"`
also prints which recordings to use. The full replay reads about
522 MB of sound. The first three WAVs suffice for `witness.py`.

```sh
base=https://storage.googleapis.com/noaa-passive-bioacoustic/aeon/audio
for t in 20220825T220110Z 20220927T160110Z 20221011T200110Z 20221017T062110Z; do
  f="AMAR511.$t.wav"
  curl -fL "$base/aeon1/aeon_aeon1_amar511.1-2-3-4.16000/audio/$f" -o "$d/$f"
done
for t in 20240812T012124Z 20240812T110124Z; do
  f="AMAR370.$t.flac"
  curl -fL "$base/aeon1-nec/aeon_aeon1-nec_amar370.1-2-3-4.16000/audio/$f" -o "$d/$f"
done
python3 -I witness.py "$d" "$d" > "$d/witness.txt"
python3 -I calibration.py "$d" "$d" > "$d/calibration.txt"
diff -u witness.txt "$d/witness.txt"
diff -u calibration.txt "$d/calibration.txt"
```

The programs verify [eight data files](inputs.sha256), [detector](detector.sha256),
[array inputs](calibration.sha256) and the selected files in the
[original sound manifest](../slow-listeners/sha256.csv). Code and
CSVs refer to revision `5e34f90c5a51a0ab98837e8e138d4f38f9493fa7`.
No manual peak selection. A checksum failure requires the pinned version.

## Credit

University of New Hampshire and JASCO Applied Sciences (2025),
*AEON Raw Passive Acoustic Data*, [NOAA NCEI](https://doi.org/10.25921/3xxc-dy12),
accessed 27 December 2026. [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings)
and [S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks).
[Archive terms](https://catalog.data.gov/dataset/acoustic-and-environmental-observation-network-in-the-northwest-atlantic-aeon-2021-2026)
are unclear. Attribution requested, no warranty. No sound or source
tables redistributed. @yesetsissenov located the archive, @abarsegov
developed the detector and original tables, @lemonleks released
[the individual peaks](../../tools/whale-minutes.md), @ivan-magda
tested [selection after silence](../slow-silence-selection/marks.md)
and @sergey-nechaev supplied the [fitted axes](https://github.com/DenisSergeevitch/whales2human/pull/3151#issuecomment-8082461275).

Codex planned, implemented and replayed the analysis. A separate
Terra calculation from the plan and original inputs reproduced the
primary extrema, local signs and zero-grid comparisons. The calibration
check had access to two aggregate counts in a later plan note. The
weekly envelope and sound checks were performed here.
