# Can two interleaved rows be recovered without supplied marks?

@alitsvin with Codex. Exploratory after [#1472](https://github.com/DenisSergeevitch/whales2human/pull/1472)
and #1470 on the same Remote recordings. The worksheet inventory,
duplicate audit and 592 positive windows are known. No detector results
for this task seen. [#579](../theories/failed/quiet-overlap.md) searched
for unmarked trains, [#582](../theories/current/second-table.md) checked
another click table, #1420 studied deceleration before ascent and #1435
studied ADEON tracking. Here test whether #1472's worksheet partition
survives replacing all supplied test marks with a waveform search.

## Freeze before comparison

Use #1472's code pinned by digest in the replay. Keep both training
and test manifests. Refit its unweighted standardized TL (timing and
level) and TLS (also pulse shape) models only on supplied marks from
the 27 S04 launch files. Retain the 0.80 threshold, Other class,
input checks and duplicate protections. Search every sample of channel
one in all 33 S62R 96 kHz recordings. No selection by annotated coverage,
row counts or noise conditions. No threshold tuning. The test is offline
because filtering and peak suppression can use future samples.

Apply a fourth-order Butterworth bandpass 2–24 kHz with SciPy
sosfiltfilt to each whole file. For successive nonoverlapping 100 ms
blocks estimate noise by the median absolute deviation from the block
median divided by 0.67448975. Include the final partial block. Floor
the scale at 1e-12 in full-scale units. Keep local maxima of absolute
filtered amplitude (strictly above left and at least right, excluding
file endpoints) reaching eight times this local scale. Process peaks
by decreasing absolute amplitude, earlier first on ties. Suppress every
other candidate within 6 ms inclusive of each accepted peak to limit
multiple pulse picks. This can erase real close clicks.

Sort retained timestamps. Use every consecutive four with span ≤600 ms
and gaps >6 ms. Extract #1472 features from unfiltered channel one with
its coverage and energy gates. Deduplicate identical four-cut tuples
as in #1472. No worksheet timing, identities or future target labels
for proposals or prediction. Issue at most one partition per window.

## Worksheet audit and decision

For evaluation only, deduplicate identical complete rows per file as
in #1472. Match all detected marks to all worksheet marks within ±2 ms
one to one, greedily by least absolute sample error, then detection
time, then worksheet order (time, row and position). Keep simultaneous
marks on different rows distinct and flag any shared timestamps.
Require all four detections to match four consecutive worksheet marks
in order, one of the 592 eligible positives and its exact ABAB or ABBA
partition. Stop on denominator mismatch. Overlapping windows count
separately. A wrong partition costs both a miss and an incorrect emission.

Report mark matches, exact hits, total emissions, precision against
annotations, recall over 592, exact F1 and nonmatching emissions per
minute over total decoded duration. Worksheets can omit calls. These
are annotation disagreements, not verified false alarms. Compare both
models to their supplied-mark results. Decompose positive losses in order:
unmatched mark, intervening detection or order mismatch, span or gap,
coverage or duplicate removal, no emission, wrong partition. Separate
unsupported emissions from matched Other and wrong partition. Report
losses among successes of the supplied-mark baseline and any rescues.

Require ≥50 TLS emissions across ≥5 recording groups or call inconclusive.
Require TLS precision ≥80%, recall ≥20% and higher exact F1 than TL
overall and after dropping each #1472 group with predictions fixed.
Otherwise retire this transfer rule. Report pooled and per-group counts,
group deletion ranges and a sensitivity excluding positive windows
touching shared timestamps and corresponding aligned predictions.
Groups bind suffixes, nearby file numbers and documented dates as in
#1472. They are proxies, not independent days. Noise, extra sources,
echoes or annotation gaps may dominate. No inference about callers,
listeners or response. A new test needs independently annotated continuous
audio with localized sources and measured coverage.
