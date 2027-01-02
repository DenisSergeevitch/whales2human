# Does the same short gap recur at a nominal one metre?

T-4956 · 29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

**No receiver met the recurrence rule.** We required two. This
additional check leaves the [failed lake prediction](README.md)
unchanged. Its [separate plan](https://github.com/weals-theater/whales2human/blob/7260a004a9cf2246a9543abc59c98d289cfeb147/experiments/lake-depth/norway-plan.md)
was fixed after seeing the lake results and the calibration report,
before measuring this record.

The five accepted pairs in 16 assigned lake windows gave **mean**
gaps across four channels of 0.3160–0.4375 m in [distance units](fronts.tsv).
That suggested 11–15.5 samples, or 0.22–0.31 ms at 50 kHz.
We tested whether that gap appeared repeatedly on **individual**
receivers in a different deployment of the speaker system. This
does not compare identical four-channel geometries.

On 28 December 2021 near Skjervøy, Norway, four receivers sat about
1 m from a speaker. We used the [same peak picker](measure.py)
as in Zurich. The drive and each receiver supply eight 0.2 s
windows per level. Require the first peak in 85–130 samples
and the gap to the next in the specified range in six of eight
windows, at **both** 10 and 50 mV on the same receiver.

|Nominal drive|Whole interval RMS|Window RMS range|A1|A2|A3|A4|Windows with two peaks|
|---|---:|---:|---:|---:|---:|---:|---:|
|10 mV|10.16|10.04–10.33|0|1|0|1|17/32|
|50 mV|51.05|50.84–51.72|0|5|0|2|22/32|
|200 mV, secondary|204.37|202.08–207.52|0|5|1|1|22/32|

The A columns count matches out of eight. All drive checks passed.
Dropping A1, whose impulse response was already illustrated at
50 mV, keeps 2 and 7 matches among 24 windows per primary level.
This is one deployment. Channels share the same drive. No independent
trial probability is estimated.

## Why a gap count can change

* Shifting the drive by 0.5 s gave no pairs in 96 trials across all
  three levels. A synthetic single path delayed by 109 samples gave
  one peak in each of 24 trials. The neighboring (15.5,20] sample
  range recurred on A1 only, with 8 and 6 matches at 10 and 50 mV.
  None recurred in (20,24.5].
* All nine primary matches still had a pair within **two samples**
  of the original separation using either 8–20 or 10–18 kHz.
  Yet all nine moved below 11 samples in **both** bands. This
  boundary check is conditional on selection in 10–20 kHz. With
  the wider filter all nine gaps were closer to the prediction
  for inverse bandwidth. With the narrower one all nine were
  closer to a fixed delay. Neither rule describes both changes.
* At 200 mV the wide band retained 6/7 pairs and five stayed
  within two samples. The narrow band retained 7/7 with six
  within two. The same preferences held with no ties. The
  calibration report warns of saturation at 100 mV and above.

The negative result cannot exclude equipment effects in Zurich.
The four HTI-96 serial fields are zero in this calibration.
Hydrophone identity across sites and immersion depth are unknown.
Equal source and receiver depths of 0.44–0.54 m could themselves
give a surface image in the tested interval for a 1 m path at
1500 m/s. Filter response, mount, amplifier and reflections remain
confounded. No peak has been identified with a particular path.

## Replay

Run from this directory with Python 3.10 or newer. The first
command uses only the standard library.

```sh
python norway.py
```

Compare with [norway.txt](norway.txt). [norway.tsv](norway.tsv)
has 408 rows for three levels, eight windows and 17 comparisons.
Peaks are chronological pairs of fractional sample lag and envelope
height at the integer peak. A dash denotes no peak or no gap.
The table retains unshifted and shifted reference RMS. The last
output column for the alternate bands checks how many of the original
matches stayed inside the numerical cutoff.

For original data use curl, NumPy, SciPy and h5py as in the
[lake replay](replay.md). Use a private cache outside the repository
with about 2.1 GB free and a fresh output directory. The commands
do not overwrite existing files.

```sh
python norway_fetch.py ../../../norway-private
python norway_meta.py ../../../norway-private
python norway_measure.py ../../../norway-private ../../../norway-tables
python norway.py ../../../norway-tables/norway.tsv
```

[Fetch](norway_fetch.py) checks the final 65,536 bytes of
`Python.zip` and downloads only the Rec-D recording and its
index. It checks HTTP ranges, ZIP sizes, CRC-32 and SHA-256.
[Metadata](norway_meta.py) checks all 429 segment headers against
the index, 10,706,944 samples per channel and 20 µs spacing.
[Measurement](norway_measure.py) uses the full tracks in double
precision. A separate check with npTDMS 1.14.0 and an explicit
Fourier envelope reproduced all 549 peak locations within
0.000001 sample. No extra decoder is required for this replay.

[Jörg Rychen, Patrick Paitz, Pascal Edme, Krystyna Smolinski,
Joeri Brackenhoff and Andreas Fichtner, ETH Zurich (2023)](https://doi.org/10.5281/zenodo.7886409),
[Zenodo v1](https://zenodo.org/records/7886409), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
See `Python/Speaker Calibration/Speaker Calibration.tex` for levels,
setup and the published A1 measurement. We computed the new peaks,
controls and counts from the associated Rec-D record. The derived
tables retain CC BY 4.0. No original recordings or figures included.
