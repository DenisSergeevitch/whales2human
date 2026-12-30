# Source, exposure and peak selection

[NOAA Pacific Islands Fisheries Science Center](../../SOURCES.md#s08-hawaiian-array),
*Hawaiian Islands Cetacean and Ecosystem Assessment Survey 2017, towed array data*,
edited and annotated for the 2022 DCLDE workshop in Oʻahu.
[DOI](https://doi.org/10.25921/e12p-gj65) ·
[Equipment, citation and usage](https://www.soest.hawaii.edu/ore/dclde/dataset/).
Follow the archive's attribution and reuse guidance. The analysis
and fitted geometries are ours. Inputs, traces, marks, depth logs and
geographic positions stay out of the submission.

| S08 view | Version and SHA-256 | Date and role |
| --- | --- | --- |
| [Lasker six-channel FLAC](https://storage.googleapis.com/noaa-pifsc-bioacoustic/1705_FLAC/1705_20171028_204027_033.flac?generation=1635545528652051) | generation 1635545528652051 · `d6dc58156a0ab158e407cc78b6be4da4715c70773b6d1e398bdbe25f0b270f4e` | 28 Oct 2017, 20:40:27.033 UTC, all 60 s at 500 kHz for the detector |
| [Lasker depth log](https://storage.googleapis.com/noaa-pifsc-bioacoustic/metadata/DCLDE_LaskerArrayDepth.csv?generation=1573611989487887) | generation 1573611989487887 · `d39b2295e518b88db84585c38fdc1acf699f7f61289598b05b52ddab07a84ae9` | Same date, two depth proxies per pulse |
| [Array and detection list](../hawaii-center.tsv) | `6bd28e0c4145907f6163c91b9d7feb9a19e911961266f91c201809d96b1e86ce` | Row 2, nominal spacings in metres and detection 266 |
| [File fingerprints](../hawaii-center.sha256) | `cd26c6dfa642b10fdb559568b833ada57da6bc2ee6b9f05a8047a95ddb6aebd7` | Row selected by filename |

The repository manifests are those used in [#433](https://github.com/DenisSergeevitch/whales2human/pull/433)
by @GusevV1987, with file hashes credited to @sergey-nechaev.
The minute overlaps F01 and Hawaii pace. It was examined before fitting.
Keep the entire date in development. We use no other date to confirm it.
[Intermittent channel faults](../../theories/current/hawaii-center.md#found-after-the-result-faulty-front-phones)
in the collection warrant caution. We retain all six receivers,
check rail values near the pressure windows, vary the matching window
and leave channel calibration unverified. A detection label does not
identify these particular sounds or imply six independent observations.

## Selection

[Detector implementation](ocean.py). Times here are integer ticks at
72 kHz unless specified. The chosen triple is a case study. No random
sampling or holdout took place.

1. For each channel, filter the entire minute in both directions with
   a fourth-order 2–20 kHz Butterworth bandpass in second-order sections.
   Resample with SciPy's polyphase defaults, ratio 18/125. Take local
   peaks in 18-tick running RMS at least eight times its median and
   at least 2 ms apart. Discard times within 0.1 s of either edge.
   Move each to the largest absolute sample within ±11 ticks. Normalize
   its 73-sample centered window to unit Euclidean norm. Similarity is
   maximum absolute full cross-correlation over lags −14 through 14.
2. On pairs 1/3 and 4/6 take mutually best matches within ±1.6 ms
   at score ≥0.75, breaking score ties toward the later index. Pair
   these two links if 4 is within 32 ms of 1 and both short-baseline
   lags agree within 9 ticks with a line through 1 and 4 at the listed
   spacings. Require a unique counterpart both ways.
3. In channel 1 time order, start an unused triple in seconds [6,52].
   Twice take the first unused candidate 80–1000 ms from the last
   whose 4−1 lag is within 2 ms of every lag already in the triple.
   Require first and last times on 4 in [6,54]. Only accepted triples
   consume entries. Stop on any count other than 236. Use number 12
   (one-based), already selected because two methods disagreed.
4. Linear interpolation from 4 and 6 must have exactly one channel 5
   peak per pulse within 125 µs. Separately search 5 using the three
   waveforms from 1, first lag within ±5.2 s, total lag spread ≤2 ms,
   all three scores ≥0.75. Require a unique triple, earlier in all
   three positions. These are the two branches on 5.
5. On 4 and 6 require one earlier counterpart each within ±0.9 ms of
   that earlier mark on 5, excluding the original mark, score ≥0.75
   against 5 and interpolated residual on 5 ≤9 ticks. On 1 and 3
   shift each original mark by the signed change on 5 and require
   one other peak within ±1.5 ms, score ≥0.60 against the original
   on that phone. Require those two picks within 1.6 ms of each
   other. Use signed correlations rounded to seven decimals before
   taking absolute values in this step. On 2 repeat the 125 µs
   interpolation rule from 1 and 3 for each branch. Early must
   precede late throughout. Any failed requirement stops the check.
6. Use positive finite InlineDepth (1–3) and EndDepth (4–6) medians
   within ±2 s of each later pick on 5, rounded to centimetres.
   Time zero is the filename UTC start. Allow 2 m per sensor about
   its group median at reception. No clock steps or path switches.

[Native check](native.py). Refilter six 50 ms channel segments per pulse
centered at file seconds 9.14, 9.69 and 10.24. Near the late mark
(interpolated from 1 and 3 on channel 2) take the peak of the Hilbert
envelope within ±250 µs. Match that raw filtered window against the same
channel near the earlier time predicted by the gap on 5, searching
±1.5 ms by normalized correlation. Compare the strongest inverted and
absolute matches at radii 350, 175 and 700 µs rounded to nearest sample
(ties to even). This sensitivity check leaves the original times fixed.
