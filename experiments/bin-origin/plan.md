# Can the bin boundary decide whether a weak click is counted?

26 December 2026 · @AlexandrYZ with OpenAI Codex · before scoring

[T-2873](../../theories/failed/peak-spacing.md) varied peak spacing and
found many losses below threshold. We share no donor or test date with
it. If dividing a transient across energy bins matters, moving just the
bin origin on identical samples should flip many more detections at the
threshold than six dB above it. Simple masking that keeps a pulse below
both thresholds predicts stable misses. Hold background estimates fixed
to isolate binning. This offline audit addresses an ambiguity in
[missing starts](../../theories/current/start-detection-guide.md).
No caller, recipient, behavioral horizon or progress check. The new
recordings give backgrounds, with no assumption about species present.
No independent listener with prior behavior identified in this sample.

## Split

[Manifest](files.csv) fixes the entire sample. Public NOAA archive, no
private batch, no training. Before scoring we saw filenames, archive
metadata, prior results and the existing donor windows in
[T-2107](../click-bandwidth/inputs.tsv), no recovery outcomes. Checked
main, open PRs and [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).
[T-2829](../../theories/failed/stored-twice.md) used archive metadata.
[S1425D](../../SOURCES.md#s1425d-open-data-scout-screen-2026-12-22)
checked labels. Earlier work may cover neighboring days and the same
equipment. No guarantee of independent animals or noise between days.

* A uses SOCAL-E 2009-04-23 on HAT-A and JAX-D (17 dates).
* B uses DCPP-C 2013-02-05 on WAT-NC and WAT-HZ (7 dates).

Both California templates come from previously used sperm whale
intervals [S2107C](../../SOURCES.md#s2107c-california-click-bandwidth).
Both test panels use [S2873D](../../SOURCES.md#s2873d-dclde-2018-recordings).
From dclde/2018/audio/ take HF .x.flac objects ≥30,000,000 bytes.
Drop Gulf DT for possible catalogue overlap and all UTC dates in
[T-2873](../peak-spacing/files.csv). On each remaining day take the
start nearest noon UTC (filename YYMMDD_HHMMSS, ties lexicographically
first key). No partial dates or midnight crossings. Treat all views of
each date together and all tests as spent afterwards. Distinct dates,
sites and donors between panels. No substitutes. Pin SHA-256 of first
64 MiB per donor and 16 MiB per test at download, check archive sizes
and MD5 metadata. Require complete decoding, mono 200 kHz, float64
full scale, zero offset from sample zero.

## Paired test

Adapt [the earlier detector](../peak-spacing/measure.py) as follows.
All indexing starts at zero.

1. Filter the whole excerpt once with scipy.signal.sosfilt, zero initial
   state, order 4 Butterworth bandpass 4–20 kHz (butter, output sos).
   E is mean square per consecutive 100 samples, smoothed by convolution
   with [.25, .5, .25] in same mode. For each donor take the largest E
   in bins 2000 through 237999 of its first 120 s, earliest tie. Centre
   c = 100 × bin + 50. Take original samples [c−1000,c+1000), multiply
   by symmetric Hann of length 2000. For calibration append 2000 zeros.
   P is maximum E of this isolated pulse, j its earliest maximizing bin.
   The shape can include noise or echoes. Only placement is known.
2. Take 6,000,050 samples per test. Compute unmodified E at origin 0
   for 60000 bins. Freeze the background to its median plus 1e−20
   **for both origins and levels**. In separate copies for L = 14, 20
   dB add the pulse scaled by sqrt(background × 10^(L/10) / P) at
   sample s = 200000 + 56000i + (37i mod 100), i = 0..99, without
   clipping. This visits every sample phase once at roughly 280 ms
   intervals. Flag any original or mixed absolute amplitude ≥ .98.
3. On each original and mixture, compute 60000 E bins starting at
   sample o = 0 or 50 **after filtering**, keeping all else fixed.
   Use scipy.signal.find_peaks on E/background with height ≥10^1.4,
   distance 60 bins. A hit means a peak k with centre o+100k+50
   within 250 samples inclusive of s+100j+50. Exclude a slot from both
   levels if either origin hits the unmodified sound there. Publish
   all hits, misses and exclusions. For a mechanism check also score
   the same windows by maximum E/background reaching threshold alone,
   without peak selection, on the same retained slots.

## Decision

Per date compute the fraction where exactly one origin hits at 14 dB,
minus the corresponding fraction at 20 dB. Average dates equally per
site and sites equally overall and per panel. Five percentage points
means one extra unstable mark per twenty placements. Require all 24
dates, ≥80 retained slots each, and ≥80% pooled recovery at 20 dB for
each origin in each panel. Otherwise inconclusive. Support needs ≥5
points overall, both panels and every leave-one-site-out mean, and
positive overall excess without peak selection. Retire the five-point
rule if overall and both panels fall below five. Otherwise inconclusive.
Show site range, delete-site range and all 256 ordered bootstrap draws
of four sites with replacement (linear 2.5% and 97.5% quantiles).
These describe sensitivity only, especially with two templates.
Report all-slot sensitivity. No threshold search.

Run python3 -I experiments/bin-origin/score.py D on external directory D
of pinned prefixes, then independently recount from samples. Keep all
misses. A positive result would motivate a test on independently marked
natural starts, with false detections measured too.
