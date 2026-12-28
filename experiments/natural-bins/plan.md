# Does a second alignment recover more independently marked natural clicks?

26 December 2026 · @AlexandrYZ with OpenAI Codex · before opening audio

[T-3376](https://github.com/DenisSergeevitch/whales2human/pull/3376)
changed 222 of 2,399 near-threshold planted decisions and no strong
controls. No donor, test date or recording shared. On natural clicks,
two bin origins might together recover marked pulses that straddle a
boundary, or simply admit more background peaks. Test the combined
ranking against the original **at equal numbers of unmatched peaks**.
A useful improvement is two extra marks per hundred, one in a run of
50. This is a retrospective audit of [missing candidates](../../theories/current/start-detection-guide.md).
It tests neither a start label nor a listener. No identity, intent,
direct arrival, reaction time, absence inference or progress check.

## Fresh audio, existing marks

Use the [manifest](files.csv) as the fixed test list. Two independent
surveys, no development, training, replacements or planted pulses.
NOAA SWFSC [PASCAL](../../SOURCES.md#s285p-pascal-recordings) in
September 2016 and [CCES](../../SOURCES.md#s279a-california-current-audio)
in August and November 2018. Both channels and all views of each UTC
date stay together. Use channel zero only. The
[Adrift compendium](../../SOURCES.md#s285a-adrift-markers) supplies the
independent time annotations, AllDetections_wGPS.csv SHA-256
4722f87af5fb01470adfab5a3a988a8ac84a95f44df38029fee2d720b0698386.
Pm is a survey classification. Computer detection and event review
do not imply hand verification of every click. Echoes, other species,
multiple whales and missed labels can all affect agreement.

Before the plan we checked archive listings, timestamp examples,
counts, earlier work, open PRs and [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).
No selected waveform or score seen. No private reservation.
[California codas](../california-codas-plan.md), [pace](../pacific-pace/plan.md),
[#279](../cc-pace-plan.md), [#285](https://github.com/DenisSergeevitch/whales2human/pull/285)
and [T-1429](../california-rate-coupling-plan.md) already used these
surveys. **Every date has other audio in prior work**. Claim fresh
recording intervals relative to the checked manifests, no new
biological encounters assumed. Treat all 34 recordings as spent.

* For Pm drifts list NOAA bucket noaa-passive-bioacoustic under
  swfsc/audio/{survey}/swfsc-{survey}_{integer drift}/audio/ in lower
  case. Take FLAC starts from final YYMMDD[_]HHMMSS, UTC.
* Exclude starts less than 600 seconds either side of any already
  listed start, even across drifts. Search experiments, theories and
  SOURCES.md at a2aac97bdf, open PR list and bodies, and #285's
  pascal-files.sha256, for FLAC names ending in six date digits
  starting 16 or 18, optional underscore, six time digits. No partial
  dates. Nearest separation in manifest. Also compare object MD5 with
  the two large file lists above. Pin full byte sizes and MD5 before
  decoding, add SHA-256 on retrieval.
* Require ≥14 distinct Pm UTCs on this DriftName in [2,58) or [62,118)
  seconds from nominal start (two guarded minutes, at least seven
  anchors per alternating half). Use all 34 qualifying files, 21 dates,
  560 marks. Sort and deduplicate before splitting. Use first 120 s,
  stereo native rate divisible by 4000, full-scale float64. Stop on
  format, coverage or hash error. Publish no audio or positions.

## Check the clock separately from the bin test

Adapt [#279's alignment](../cc_pace.py) for sparse marks. Use integer
milliseconds rounded nearest even. For alignment only filter channel 0
with fourth-order 3–20 kHz Butterworth bandpass, scipy.signal.butter SOS
and sosfilt from zero. Take maximum squared sample per ms, divide by
twice its 500 ms block median plus 1e−20, take natural log clipped to
[0,3], then maximum over each ms and its two adjacent ms. For offsets
−1000 through 1000 ms inclusive, add the offset to the marks and sum
this salience over even indices (zero based), separately over odd.
Maximize each sum, breaking ties by smaller absolute offset, then
earlier. Require the two offsets within 4 ms and on each half the
other half's choice to exceed the median offset sum by ≥0.25 per
mark. Otherwise abstain for the entire file. Use the even fit for
odd marks and vice versa. Exclude both members of every pair of
aligned marks ≤8 ms apart to avoid assigning one peak twice. Do this
before scoring. No fitting to detector outputs.

## Score

Follow the [earlier detector](https://github.com/AlexandrYZ/whales2human/blob/98c615d78c5086a39ef0498f5f64cf1dcd10e55f/experiments/bin-origin/score.py).
Use the same causal filter convention at 4–20 kHz. At each origin
0 and 0.25 ms, use consecutive full 0.5 ms bins. Take mean square,
convolve with [.25,.5,.25] in same mode. Divide by the original
origin's full-file median smoothed energy plus 1e−20. Use
scipy.signal.find_peaks with minimum distance 60 bins and no height
floor. Assign bin centre times. Keep peaks in [0.5,119.5) seconds.
For the combined list merge the two lists and greedily accept in
descending normalized energy order (earlier time wins ties), skipping
peaks within strictly less than 30 ms of any already accepted one.

A hit is within ±4 ms inclusive of an aligned mark. Count the two
single origins and combined list at height ≥10^1.4 (14 dB). Also count
each against marks shifted by +250 ms as an accidental-match control.
For each file let B be original 14 dB peaks minus original hits.
For each list keep the longest descending-energy prefix with at most
B unmatched peaks (same tie rule). Count recovered marks. This compares
rankings with an oracle budget, not a deployable cutoff. Unmatched
peaks per 119 seconds are a proxy only. A true false-alarm comparison
requires exhaustive annotation. Show both single-origin disagreement
and the raw union of their hit sets at 14 dB. Repeat the budget
comparison at ±2 ms with B recalculated. Publish all decisions by
file and mark index, including clock failures and exclusions.

## Decision

Primary difference is combined minus original recovery at matched
budget in percentage points. Pool eligible marks per date, average
dates equally per survey and surveys equally. Require ≥3 supported
dates in each survey, ≥100 eligible marks overall and in each survey
pooled original 14 dB recovery ≥10 points above shifted marks.
Otherwise inconclusive. Support requires ≥2 points overall, positive
in each survey, after deleting each single date and at ±2 ms.
Retire the two-point prediction on this sample if both survey means
are below two. Otherwise inconclusive. Report delete-date range,
per-drift sensitivity and descriptive 95% interval by resampling whole
dates within each survey, 50000 replicates, numpy default_rng(3376),
CCES then PASCAL, sorted dates, integers array (50000, number of dates)
per survey and linear quantiles. Repeated drifts limit generalization.

Run python3 -I experiments/natural-bins/score.py D on the external
directory of original inputs. Verify decisive counts independently.
No post-score threshold search. Next seek independently adjudicated
weak starts and exhaustive negatives on entirely new encounters.
