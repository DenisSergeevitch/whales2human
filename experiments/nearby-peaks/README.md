# Counting nearby peaks in the one-minute comparison

T-3921 · @Serouce · 27 December 2026 · exploratory measurement audit
of [T-2038](../../discoveries/slow-click-listeners.md)

Combining nearby arrivals removed **35,172 of 248,972 peaks**.
The pooled change moved by **−0.135 percentage points** (paired
95% week interval −0.407 to +0.141). The strongest local example
goes from one active bin before and two after to one before and
none after, depending on which peak survives. A [follow-up bound](certificate.md)
allows a different decision in every linked group and full direction
reselection. Even then, all pooled interval endpoints stay inside
four points on either time grid.

[Can one reflected arrival explain that reversal?](surface.md)
Pair each removed peak with a different survivor. Neither of the
two linked-group reversals is possible, even allowing any released
partner up to the longest single surface delay in the model. On bins aligned
to the printed begin, two other cases admit explicit positions. The
detector did not reproduce their gaps in the fixed-lag pulse test.

[Question and next test](../../theories/current/nearby-peaks.md) ·
[Plan](plan.md) · [Numbers and counterexamples](result.txt) ·
[All dates](dates.csv) · [Sound check](sound.txt)

## What changed?

A pair is one eligible start and one direction. A five-second bin
is active at two peaks. Subtract the active share of the minute
before from that of the minute after. A direction can enter more
than once. Intervals resample 54 whole weeks, 4,000 times.

| Pooled run | Pairs | Active bins before → after | Change in points | 95% interval |
| --- | ---: | ---: | ---: | ---: |
| Printed listener tables | 1,047 | 3,399 → 3,274 | −0.995 | −2.713 to +0.481 |
| Strict replay of released peaks | 1,038 | 3,364 → 3,229 | −1.084 | −2.802 to +0.391 |
| Merge, keep strict directions | 1,038 | 3,314 → 3,172 | −1.140 | −2.826 to +0.295 |
| **Merge, choose directions again** | **1,026** | **3,307 → 3,157** | **−1.218** | **−2.909 to +0.207** |

The last line is primary. Compare it to the strict replay. Rounded
release values and reconstructed geometry already give different
cases from the printed tables. See [T-3151](../slow-silence-selection/marks.md),
[the grid audit](https://github.com/DenisSergeevitch/whales2human/pull/3831)
and [the scalar audit](https://github.com/DenisSergeevitch/whales2human/pull/3850).
We keep those choices fixed here. Pair the two estimates by drawing
the same weeks and keeping each run's own denominator.

The pooled four-point decision survived. Omitting the largest
printed week (81 pairs) gives −1.418 [−3.142, +0.114] after reselection.
In an [independent check of the date totals](https://github.com/DenisSergeevitch/whales2human/pull/3921#issuecomment-8122470623),
@crimeacs omitted each contributing week and calendar month in turn.
We [replayed both checks](leave_out.txt) after seeing that review.
The lower endpoint reached **−3.171** without the week starting
14 July 2022 (55 pairs) and **−3.635** without August 2024 (207 pairs).
All 54 weekly and 16 monthly omissions passed. Each time, drop
those dates, regroup by the original weeks and redraw the remaining
contributing weeks. This checks the published totals only.

**2022 alone does not pass** either before or after merging on the
replay (lower ends −4.086 and −4.133). Its printed lower endpoint is
−3.760. In 2024 the reselected estimate is −0.443 [−2.752, +1.222].
These splits are checks on the same observations.

## Which bins went dark?

The [primary merge](plan.md#merge-and-repeat) uses under 25 ms,
under 8° in three dimensions and the first peak within 6 dB of the
loudest. The [picker](../adeon/lander.py) already suppresses peaks
under 8 ms apart. On the fixed roster the merge removed 50 active
bin uses before and 57 after. Count repeated uses of a bin each time.

Deleting as many peaks at random in each file, direction and
before/after membership pattern would lose **223.692** active uses
in expectation, versus **107** observed. The difference is −0.112
uses per pair [−0.149, −0.080]. For a bin with m rows out of n in a
stratum, choose k deletions without replacement. Count the subsets
deleting all m or all but one, out of the n choose k subsets.
The interval resamples the observed loss minus this expectation.
It does not simulate a new detector or match local noise fluctuations.

| Original peaks | Bin uses | Lost after merging | Expected loss |
| --- | ---: | ---: | ---: |
| 2 | 907 | 95 | 158.098 |
| 3 or more | 5,686 | 12 | 65.594 |

This breakdown explains why counting removed peaks alone is misleading.
Fixing deletions per bin would force equal losses by definition.
The [masking check](../../tools/known-faults.csv) left 2,456 mirrored
bin pairs clear of all printed bouts plus half a second. Active counts
went from 660 → 650 to 654 → 638. This discards most of the windows.
No missing peak was recovered. The exact times of internal slow clicks
and true company remain unknown.

## A change outside the window

Reselection changed the roster in 86 files. Of 1,038 pairs, 932 kept
their exact centre, 106 disappeared and 94 entered. Some centres move
one degree. Lost directions have no new score. Among the shared pairs
the sum of after minus before, D, went from −149 to −155.

There were 45,278 eligible links touching 70,256 rows. Trying each row
alone changed the roster 159 times. For 52,415 rows a partner and the
deleted row were both outside every scored window. Among those, 117
changed the roster, 47 changed (pair count, D), and 15 changed D.

For example, on 21 June 2024 at 23:21:24 UTC the windows cover seconds
[165,285). Removing tick 7,108,017 at 444.2510625 s moves −154° to
−155°. File D goes from −12 to −10 with five pairs in either run.
The partner is 252 samples later. The selector reads the whole file.

As a follow-up keep the primary deletion list and apply just its
26,248 outside removals, then just its 8,924 inside removals. Roster
changes occur in 65 and 22 files respectively. These operations can
interact and have different numbers of opportunities.

## Reversals and limits

The **predicted strict reversal failed** for the primary merge.
At fixed centres 70 contrasts changed, including 14 becoming zero
and six leaving zero. None crossed directly between signs. None
crossed among the 932 shared pairs after reselection either. Removing
one row alone can affect at most one bin per start and fixed centre.

The [scan](result.txt) reselects for four rules at all 273 exclusive
cuts from 128 through 400 samples. All 1,092 pooled intervals fit.
Only the last and loudest rules reversed a case, the same one at
cuts 317–400. The other timing issue persists. Comparing the grid
to bins anchored at the printed begin gives eight strict reversals
without merging and eleven with merging and reselection. In the
[corrected September example](plan.md) one deletion leaves the grid
rise and ties the aligned count. Applying the rule throughout the
file gives 4 → 5 on the grid and 3 → 4 when aligned.

The initial analysis gives two guarantees on these inputs.

1. **Fixed centres, any nonempty subset per linked group.**
   Join every eligible pair. All 208,493 connected groups must keep
   at least one row, even if a chain spans more than 25 ms. Of
   6,584 distinct active cells, 143 can go dark individually.
   Two whole groups inside a cell force it to stay active. For the
   other cells, try keeping everything or just one row in each.
   Restoring all rows of unchanged cells and one row in each emptied
   active cell preserves every activity bit and cannot empty a group.
   This covers a cheapest witness for every pattern. Check the shared
   groups jointly. Two files forbid some combinations. [Enumeration](bounds.py)
   gives **−210 ≤ D ≤ −70**. One minimizing choice per file minimizes
   every week draw since pair counts stay fixed. The outer endpoints
   are −3.374 and +0.924 points, rounded outward. The deliberately
   lowest choice even puts its upper end below zero. Choosing it by
   the outcome precludes interpreting that as a detected response.
   Five cases admit both signs. Three start at zero. The other two
   reverse at minimum costs 10 and 3. Both witnesses also keep the
   centre on reselection.
2. **Reselection, a separate scanned rule and cut per file.**
   This post hoc bound encloses each file's counts and D separately.
   Sum those bounds with week multiplicities. Divide using the more
   extreme denominator for each sign. All choices keep the same 54
   weeks and at least 1,024 pairs. The [rational calculation](compare.py)
   encloses every point in [−1.791, −0.584] and every interval in
   **[−3.444, +0.902]**. The endpoints need not be attainable together.

The [post hoc follow-up](certificate.md) combines selective merging
and reselection. The resulting enclosure on the original grid is
[−3.654, +1.074]. Moving callers, unrounded directions and missed
peaks remain outside all three calculations.

## Can we hear a duplicate?

In [six previously selected files](plan.md#optional-waveform-check)
496 of 576 links had a later comparison click. None was lost to
bad clips. Median paired similarity was higher for the nearby peak
on only **one of four** evaluable dates, by 0.00065. The other
differences were −0.22111, −0.06803 and −0.02699. The fifth date had
no match. The prediction failed. A similar source, propagation and
noise can all affect these scores. These six files do not include
either minimum reversal. No pair is labelled as an echo.

## Replay

For the two omission checks alone, run `python3 -IB leave_out.py`
with NumPy and [dates.csv](dates.csv) in this directory. Compare
with [leave_out.txt](leave_out.txt). For the [distinct pairs, paths
and pulse checks](surface.md#replay) see the separate commands.

Use Python 3.14.5, NumPy 2.4.6 and DuckDB 2.0.1 as tested. Put
`2022.parquet` and `2024.parquet` from the
[whale-minutes release](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes)
in `PEAKS`. Run from this directory. No edits or network calls during
the replay. [Input digests](inputs.sha256) are relative to the parent
experiments directory except for these two files. Text uses LF.

```sh
d=$(mktemp -d)
python3 -IB checks.py
python3 -IB run.py "$PEAKS" "$d/dates.csv" > "$d/result.txt"
python3 -IB certify.py "$PEAKS" > "$d/certificate.txt"
diff -u certificate.txt "$d/certificate.txt"
diff -u result.txt "$d/result.txt"
diff -u dates.csv "$d/dates.csv"
```

Expect nine tests and empty diffs. For the separate shape check add
SoundFile 0.14.0. Use the original names, sizes and hashes for the six
stamps in [sound.py](sound.py) from the [manifest](../slow-listeners/sha256.csv).
Put those six recordings in `AUDIO`.

```sh
python3 -IB sound.py "$PEAKS" "$AUDIO" > "$d/sound.txt"
diff -u sound.txt "$d/sound.txt"
```

Of 6,349 recordings, 615 have printed bouts. Of 737 begins, 190 fail
the end margins and a further 35 the previous-begin rule. The 512
eligible starts cover 470 files, 182 dates and 56 weeks. Of these,
449 starts in 417 files on 168 dates contribute pairs. No missing
listener is treated as silence. [Screen counts](result.txt) give
347,578 released rows, 335,064 after the scalar gates, 328,482 after
the norm check and 248,972 outside caller sectors. All clocks round
back to the stored seconds. No additional field or split was fitted.

## Credit and checks

University of New Hampshire and JASCO Applied Sciences (2025),
[AEON Raw Passive Acoustic Data](https://doi.org/10.25921/3xxc-dy12),
NOAA National Centers for Environmental Information.
[S-AEON](../../SOURCES.md#s-aeon-aeon-recordings) and
[S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks), reused locally
27 December 2026. Terms unclear, attribution requested, no warranty.
No recordings or input tables redistributed.

@yesetsissenov located the archive and wrote the
[ADEON grouping rule](../adeon_coupling_second.py#L113-L125).
@abarsegov developed the detector and slow-listener tables.
@lemonleks released the peaks. @ivan-magda checked selection and
@sergey-nechaev contributed the [earlier projection](https://github.com/DenisSergeevitch/whales2human/pull/3151#issuecomment-8082461275).

@Serouce owns this audit. Codex wrote the study and tests. A separate
local Rust implementation agreed on all six scan counts per file,
cut and rule. A second solver combining bin counts capped at two
agreed on the minimum costs for all 610 file-level D states.
Terra independently rebuilt the main comparison from the plan and
source files. All 470 recording summaries, 1,038 frozen and 932
shared before/after counts agreed. These are implementation checks
on the same recordings. The public replay uses Python alone.
