# Reproduce the Lake Zurich measurements

T-4956 · [Result](README.md) · [Fixed choices](plan.md) ·
[Post hoc bound](bounds.md)

## Small local replay

From this directory, Python 3.10+ with the standard library suffices.

```sh
python check.py
python score.py
python bounds.py
```

Compare with [results.txt](results.txt) and
[diagnostics.txt](diagnostics.txt). The first command checks exact
geometry on an inclined coordinate system, the recovered side and
the signs of all six differences. The second recomputes the assigned
and comparison counts from the compact tables. The third lists the
primary screens, the additional necessary bound and the actual
nearest alternatives. No network or external audio needed.

|Table|Contents|
|---|---|
|[files.tsv](files.tsv)|Eight UTC starts and SHA-256 of uncompressed HDF5 files. MH, MR, HR are Pearson correlations between the indicated filtered reference intervals.|
|[geometry.tsv](geometry.tsv)|Nominal size, array depth and relative horizontal coordinates in metres. Final column is buoy northing relative to the interrogator.|
|[peaks.tsv](peaks.tsv)|Up to three space-separated pairs of fractional sample lag and integer-peak envelope height per channel, in descending height order.|
|[pairs.tsv](pairs.tsv)|For each pair i,j, fractional shift of j then signed peak correlation at the integer maximum. A dash marks no accepted maximum or no supplied onset.|
|[fronts.tsv](fronts.tsv)|Early and late front ratios, equivalent side lengths, candidate depth and angle before rejecting invalid pairs. Only accepted rows can contribute.|
|[directions.tsv](directions.tsv)|Comparisons with the reserved fronts. Angles where available are diagnostics. Eligibility also requires depth recovery.|

Window codes in the peak table give reference first, pressure second.
M, H and R start at 112500, 173500 and 51500 samples respectively,
each with 10000 samples. Search pressure shifts from 0 to 20000
inclusive. MH and HM exchange reference and pressure intervals.
A dash in a peak cell means no retained maximum. Stored lags include
converter latency. For each lag k, compute metres as
`(k / 50000 - 0.001388) * 1425.45`. The amplitude order in the
table differs from the chronological order used to pick both fronts.

## From the original recordings

[Jörg Rychen, Patrick Paitz, Pascal Edme, Krystyna Smolinski,
Joeri Brackenhoff and Andreas Fichtner, ETH Zurich (2023)](https://doi.org/10.5281/zenodo.7886409).
[Zenodo files, version 1](https://zenodo.org/records/7886409)
· [Methods](https://arxiv.org/abs/2306.04276)
· [S4956](../../SOURCES.md#s4956-lake-zurich-speaker-tests)
· [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
The tables are derived measurements under the same license. We
filtered and cross-correlated pressure tracks, selected maxima and
computed geometry. Raw records and notebooks stay outside the tree.

Use a **private directory outside the repository** with about 5 GB
free, curl with HTTP range support, NumPy, h5py and SciPy. Tested on
Python 3.12.14, NumPy 2.3.5, h5py 3.16.0 and SciPy 1.16.2. Use new
output directories. Existing measurement tables are never overwritten.

```sh
python fetch.py ../../../lake-private
python measure.py ../../../lake-private ../../../lake-tables
python score.py --tables ../../../lake-tables --details ../../../lake-details
python bounds.py --tables ../../../lake-tables
```

[fetch.py](fetch.py) reads the last 16384 bytes of each ZIP64 file
and verifies the directory hashes. It requests only the eight local
headers and DEFLATE members. Total compressed member payload is
1,724,639,928 bytes. The ETH compilation notebook writes DAS first
and Source last, so stopping after the first buoy loses the reference.
Keep the directory indexes with the HDF5 files. Repeat the command
to check completed files. One pair can be fetched with
`python fetch.py ../../../lake-private --stop 9`.
The full score needs all eight files.

[measure.py](measure.py) verifies size, CRC, SHA-256 against
[files.tsv](files.tsv), UTC alignment, sample count, order, units
and array headers. Each track is 1,250,000 samples. Figure 19 of
the paper shows this count in the header. Its caption omits a zero.
The Source channel in Pa is the electrical reference converted at
180 dB re 1 µPa/V. Actual radiated pressure was not measured there.
The speaker itself, filters, slant geometry and moving boat can all
alter the result. We use the authors' 1.388 ms converter latency and
10–20 kHz band from `Python/Explore/Transmission.ipynb`.
The notebook truncates 69.4 samples to 69. We use the stated
continuous delay in the primary analysis. [bounds.py](bounds.py)
also checks the integer reading after scoring. Neither establishes
the complete electroacoustic latency. [Converter specifications
and source calibration](latency.md) give a check on the nominal
delay and explain why the span test is unaffected. The
[peak rules](plan.md#choose-the-two-arrivals-without-a-depth-model)
and geometry are ours. Absolute sample times can vary slightly across
FFT implementations. Compare lag and angle values before treating
last-digit differences as different results.

## Reproduce the map screen

Download [Situation.h5](https://zenodo.org/api/records/7886409/files/Situation.h5/content)
(4.57 MB). With the two ZIP indexes saved by the fetcher, run

```sh
python selection.py ../../../lake-private ../../../lake-private/Situation.h5
```

[selection.py](selection.py) checks the file digest and uses only
the 27 January boat track, the rounded map-star positions from the
plan and the whole-second UTC filename starts. Worst horizontal
ranges for the first four stops were 17.42, 24.34, 41.19 and
62.29 m. The next, 04 A, had 62.75 m. These are screening estimates.
The 2 m range at 12 A shown as about 39 m in the plan is 39.54 m by
this calculation. None of those approximations enters the peak picker.

To inspect the original map independently, read the last plotting
cell of `Python/Explore/ShowSituation.ipynb` in the authors'
`Python.zip` as text. The code loads C's Y into column [2,1]
but uses column [1,1] for the Y component of C's marker, the same
column used for B. It annotates shots with i+1. The underlying HDF5
headers retain separate positions. Our [relative table](geometry.tsv)
and [replay](score.py) use each receiver's own coordinates. The
evidence here establishes a plotting issue, with no inference about
processing elsewhere.

## Independent checks

Codex used a separate implementation on the same eight HDF5 files
with explicit Fourier construction of the envelope and direct
pressure-pair dot products. Across 72 matched windows it recovered
the same 786 retained lags within 0.000001 sample, and the same
depths on all 62 windows with complete pairs within 0.000001 m.
This checks the calculation, with no independent human labels or
additional recording date.

After the checks above, run
`python independent.py ../../../lake-private > audit.tsv` in a
UTF-8 terminal. [This second implementation](independent.py)
reports windows 1, 2 and 3 for MM, HH and RR. Its final field gives
the lags in descending amplitude order, channels separated by a slash.
Compare with the lag before each comma in [peaks.tsv](peaks.tsv),
then compare z with depth_m in [fronts.tsv](fronts.tsv). The latter
is rounded to four decimals. The comparison within 0.000001 m used
unrounded estimates. This replay leaves both ratios empty (NA) when
only one complete front is available. Its reserved-window angles,
where present, are unfiltered diagnostics and do not count as
eligible comparisons.
