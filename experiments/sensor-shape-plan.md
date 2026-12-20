# Is a spectrum more stable across receivers than across sources?

[T02](../theories/current/shared-rhythm.md) · @ildarshidullin-png · 2026-12-20

Follow [#182](https://github.com/DenisSergeevitch/whales2human/pull/182).
At the end of two matched series I predict a smaller change in
level-normalized spectrum for the **same click across receivers**
than for clicks from opposite local roles at one receiver. If both
views of even the same event differ as much, using spectral distance
as an identity cue is suspect. The rival is a receiver, orientation
or propagation effect, including multipath and noise. No listener
behavior, hearing, device calibration or named identity is inferred.

Exploratory. I inspected the worksheets, file metadata, published
results and timing coverage. No spectral distances or scores yet.
Use two different designs, never pool codas and sonar.

## Dominica, 20 May 2018

Use [S04](../SOURCES.md#s04-may-recordings), sw140a 2, 3, 15, 16
against the three sw140b overlaps 19, 21, 26 excluded at launch.
[Input versions](sensor-shape.sha256). Preliminary timing screen
found 22 candidate links in 15/19 and 16/21, including double credits.
One date, two windows. Label conflict limits any source claim.

- Require equal counts ≥4, increasing times agreeing with the size
  field and every successive gap within 2 ms. Use only one-to-one
  links. Require ≥3 other links in that file pair and onset offset
  within 15 ms of their median. Also count hits with ±1 s offsets.
  Align clicks by index. No use of spectra to match.
- Require exactly one tag marked focal, the other marked nonfocal.
  This suggests two possible wearers without independently establishing
  them. In each window pair opposite assignments by increasing absolute
  start separation on tag a, ties by a row numbers, greedily without
  reuse. Freeze pairs before checking signal quality. Separately pair
  by proximity without labels on all links to test event specificity
  without interpreting the emitter.
- Use the first three indices. Each needs all four windows, two
  events by two receivers, with no other annotated arrival within
  5 ms, and a local peak at least three times background on each.
  Keep a pair with ≥2 usable indices. Flag clipping. Check again
  excluding clipped windows, requiring five times background and
  using a 1 ms gap tolerance. Apply stricter checks to fixed pairs.

## Norway stress test

Use the [S09](../SOURCES.md#s09-whalesonic) bottom triangle on
19 and 21 December 2023 at 22:00 UTC. These two dates had many
coexisting paths in [#70](../theories/current/bottom-pressure.md).
They are deliberately selected. Reuse its [manifest](bottom-pressure.sha256)
and unchanged [peaks, tracks and issue](bottom_pressure.py), including
its start seconds (300, 0), delay bounds, four-click histories and
fixed-shift veto. Freeze code before scoring these dates.

Use the latest A and B peaks of each issued opportunity, irrespective
of its future return. In chronological B order discard any pair
sharing a peak on any channel with a kept pair or separated by
≤5 ms at any receiver. Require the same threefold signal check
on all six views. One index per pair. Repeat excluding clipping and
requiring fivefold background. Report each receiver pairing as well
as the average. Check whether moving all marks +30 ms still gives
signal support in either dataset. No waveform correlation criterion.
Paths can be echoes or different aspects of a single source.

## Frozen measurement and verdict

On raw, mean-subtracted audio find the largest absolute excursion
within ±2 ms of the mark (center using the mean over that search).
Background is the RMS after demeaning 20 to 5 ms before the mark.
Use a peak-centered 3.5 ms Hann window, demean before taper, pad
to 4 ms and take log power in 250 Hz steps from 1 to below 10 kHz,
floor power at 1e−20. Subtract the mean log power. Flag any absolute
sample ≥.999 in the raw window. Repeat with a 2 ms window.

For each pair of receivers, compare RMS distance in log power.
**R** averages the distances between receivers for each click,
**C** the distances between clicks at each receiver. **X** swaps
the two matches across receivers. Average over receiver pairs and
then over usable indices. Count R < C wins and R < X wins. The
latter tests matching the correct event when the reference receiver
must change. Report medians of R/C and R/X, misses and ranges
deleting one pair, window or date. No click-level significance test.

Test each setting separately. With ≥3 disjoint opposite-role pairs
spanning both windows, or ≥10 disjoint path pairs on each Norwegian
date, median R/C ≥1 fails the proposed ordering (for Norway take
the mean of date medians). A candidate needs median R/C ≤.8 and
majority R < X in each window or date, retaining R/C <1 under
single deletions and both sensitivities. Otherwise inconclusive.
A failure in one setting limits general use. Success cannot prove
caller recognition. Stop after these tests. Independently remeasure
the central comparisons.

Run `python3 -I experiments/sensor_shape.py "$D" --details` with
NumPy, SciPy, xlrd and SoundFile. Add `--north` for S09 only.
Keep all source files outside the repository.
