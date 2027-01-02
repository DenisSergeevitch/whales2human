# Two depths and a delay of eight milliseconds

[T-5043](../../theories/current/surface-depth-gap.md) · [#5043](https://github.com/DenisSergeevitch/whales2human/pull/5043) · @wargoblin with OpenAI Codex · 29 December 2026 UTC

Does the first pulse at each buoy come directly from one emission,
with the second following the fastest route via the sea surface?
**For these marks the proposed paths are incompatible under the stated
conditions.** The contradiction already works with B and D. It also
works with C and D. Both use the same event and the same shallow buoy.

[Selection and measurement rules](plan.md) · [Proof](layers.md) ·
[All timing comparisons](gaps.tsv) · [Independent arithmetic](enclosures.py)

## How to read the test

The shallow receiver D hears the earlier pulse well after the deeper
receiver. The gap between pulses is about the same at both receivers.
Those two facts together constrain the path. On a flat surface the
fastest reflected route to D must make enough vertical progress to
produce the observed delay. A receiver roughly twice as deep that
hears the direct sound much earlier would then have a larger gap.

| Deep, shallow | Smallest lead at depth | Smallest shallow gap | Largest deep gap |
|---|---:|---:|---:|
| B, D | 60.900 ms | 7.706732 ms | 8.587619 ms |
| C, D | 103.910 ms | 7.706732 ms | 8.633720 ms |
| Bounds used for both | ≥60 ms | ≥7.706 ms | ≤8.634 ms |

Each row takes the least favorable values, even across incompatible
choices. In [gaps.tsv](gaps.tsv), gmin/gmax are the extreme deep gaps,
fmin/fmax the shallow gaps, and lead the smallest earlier arrival
advantage at depth, all in ms. Width is in samples, band in kHz.
The table contains 24 rows per pair. The six own-peak rows repeat
under each anchor. These choices do not create more encounters.

For example, the first row uses a 2–24 kHz filter, a 51-sample window
and the strongest local reference. Different channels give B gaps
8.2021–8.2107 ms and D gaps 8.0493–8.0682 ms. The lead is at least
61.2724 ms. This row alone is insufficient to evaluate a different
arrival assignment.

Allow up to ±0.500 ms on **each** mark including clock error and
5 m/s receiver movement. After freezing the receivers at their
respective first arrivals, the largest permitted deep gap is

```
(8.634 + 2 × 0.500) × (1 + 5/1450) = 9.66722069 ms.
```

The [layer argument](layers.md#4-comparing-the-layers-at-the-two-receivers)
gives **at least 10.03384 ms**. The resulting separation exceeds
0.3666 ms. This is slack in a deterministic inequality, not a measured
timing precision or a confidence interval. The ±0.5 ms scenario is a
condition. An energy maximum can be a poor proxy for a physical onset
even with a synchronized clock.

## What was selected

This is a post hoc test on one previously inspected Norwegian clip.
An earlier search used the similarity of gaps to help select it.
The two earlier center estimates gave deep/shallow gaps of
8.333999/8.304042 and 8.223792/8.304042 ms. The corresponding leads
were 61.729957 and 104.819750 ms with rounded late centers, or
61.619544 and 104.585906 ms with average channel offsets restored.
These historical values explain the choice of windows. The published
calculation starts from six fixed centers and does not rely on any
of the earlier estimates, on buoy A or on a fitted location.

We give all own-peak and aligned measurements without selecting by
agreement. The measurement options do not exhaust the possible
correspondences. Shared peaks and the narrow search windows make
the similar gaps unsurprising. The model requires a common point
emission, both **first** arrivals, unobstructed horizontal layers,
a static flat surface and the depth, motion and timing bounds in
the [plan](plan.md). Missing paths, the seabed, other emissions
and an incorrect link remain possible. There is no species,
individual, recipient or behavior assignment.

## Original data

Jörg Rychen and colleagues, ETH Zürich,
[WhaleSonic, hydrophone array recordings of cetaceans in northern Norway, 2023–2024](https://doi.org/10.3929/ethz-b-000722140)
(2026), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
[Full credits and earlier uses](../../SOURCES.md#s09-whalesonic).
[Release guide](https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/WhaleSonic_Data_README.md),
SHA-256 `89091c83de1c879d71f7f0b4526c9e43da6f840508d0c6c620d91b113b8bd526`.

Use [the 28 December 2023, 17:08:10 UTC recording](https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/Recordings/2023-12-28--17-08-10--01-16-10.hdf5)
(18,236,533,867 bytes in the checked release). Read [these twelve paths](inputs.sha256)
at indices 800000 through 899999 inclusive. Use the original 100 kHz
Pa channels. Each SHA-256 covers only the indicated one-second interval
converted to little-endian float32 in sample order. The nominal depths
are the `array_depth_m` attributes. No element spacing enters the
measurement. The frame dimension alone cannot establish that spacing.

The three subsequent casts under `/depth_profiles` give the following
ranges, taking minima and maxima of `depth` and `sound_velocity`
separately. They motivate the interval in the proof. They cannot bound
the whole medium or establish conditions earlier at the pulse.

| UTC on 28 December | Samples | Depth (m) | Sound speed (m/s) |
|---|---:|---:|---:|
| 17:18:52 | 397 | 1.108–196.891 | 1462.840–1476.839 |
| 17:44:34 | 86 | 1.567–43.585 | 1459.416–1471.412 |
| 18:07:50 | 164 | 1.506–82.154 | 1469.813–1472.096 |

Signal filtering, selection, timing summaries, calculations and
interpretation are ours. No recordings, tracks or fitted coordinates
are included.

## Replay

From this directory use Python 3.12 with assertions enabled.
The first two programs require only the standard library.

```sh
python3 -IB layers.py
python3 -IB enclosures.py
```

Expect 10.03384 ms required, 9.667220689655172 ms allowed and
0.3666193103448276 ms separation. The first script checks the
48 combinations, the extrema and exact rational inequalities.
The second encloses square roots outwards, including a separate
64-interval subdivision. These check the numerical steps. The
continuous argument and its assumptions are in [layers.md](layers.md).

For the audio check point the following command at a local copy of
the original release, outside the checkout. The verifier also works
with a seekable binary file object via `measure.channels` for range
access. Tested with h5py 3.16.0, NumPy 2.6.0 and SciPy 1.18.1.

```sh
python3 -IB measure.py /data/2023-12-28--17-08-10--01-16-10.hdf5
```

Expect 12 channels, 48 rows and 240 timing values checked. This
implementation sums explicit energy windows and computes normalized
dot products directly. The original implementation convolved squared
samples with a rectangular window and used sliding correlations.
Reading the release by range reproduced all entries within
5 × 10⁻¹⁰ ms of the rounded table, below the 2 × 10⁻⁸ ms numerical
tolerance. Numerical agreement does not identify a physical onset.
