# Does the bounded seven-peak search transfer to Remote and S04?

@alitsvin with Codex. The frozen search failed on S07 mono
[#2175](https://github.com/DenisSergeevitch/whales2human/pull/2175),
including a timing-only diagnostic. #2183 and the peakbudget audit
revisited that panel. #1477 searched four-mark interleavings. #2206
changed S07 naming cuts. #2245 moved one supplied time by half a
millisecond. Here transfer the original search without adjustment
to different recordings with familiar grouping outcomes. Test whether
membership losses still dominate timing and grouping losses. Strong
alternative is a site-specific change in where marks fall on the
recorded impulse. No test of a caller, listener, animal identity or
behavior. The targets are two worksheet rows.

## Fixed panel and decisions

Use every unclipped row of the [#2167 table](https://github.com/alitsvin/whales2human/blob/1a4d930401ce3f286de80e993204be590b9bdc6c/experiments/id-partitionrisk-decisions.csv)
exactly once. Channel one, original isolated marks for each stored
file and start. Collapse identical worksheet rows, use numbered
seconds rounded to samples, retain marks more than 10 ms from every
other mark, take seven consecutive from the stored index. File lengths
support all contexts on Remote (391 including 281 doubles at 96 kHz)
and S04 (146 including 83 doubles at 60 kHz). Preserve original labels
and date groups (Remote includes filename proxies, S04 two dates).
Recheck original decisions. Use [#2172 frozen models](https://github.com/alitsvin/whales2human/blob/9fc34e28d83dadafe42cc740570a792a81a4836a/experiments/id_riskmono.py)
at full precision with opposite-panel training features for population
standardization and the original inclusive thresholds .6386461593711293
on Remote and .7195215232941661 on S04. No new training.

At each proposed time use raw [-2,8) ms, demean, Hann window and
unit-normalized 3–20 kHz FFT magnitudes. Minimize within-group squared
residuals over all 63 unordered partitions. Features are variance
explained, centroid separation, the gap between the two smallest costs
and agreement with the unique log RMS grouping on demeaned cuts.
Ties within 1e-10 use zero separation for spectral ties and zero
agreement for either tie, fractional exact credit across minimizers.
Flag clipping at .999, never replace. Missing or constant cuts abstain.

## Frozen detection and controls

On the file clock round the first mark down and last up to 50 ms grid
points, pad by 25 ms, inclusive. Filter with another 20 ms of context
on either side, SciPy fourth-order Butterworth bandpass 3–20 kHz
forward and backward in SOS form. Within the padded grid take local
maxima of absolute filtered pressure (find_peaks defaults), loudest
first with earlier ties, greedily requiring >10 ms from all prior
picks until seven. Known count and approximate endpoints are privileged.
Match within 2 ms inclusive in either direction, unique by separation.
Report 1 and 4 ms coverage only. No tuning.

Separately restore unmatched references while shifting only matched
marks as in #2175. As a second timing diagnostic, use the loudest
local maximum within ±2 ms of each reference independently without
suppression, same tie rule, abstain if any missing. Flag neighboring
cuts that overlap. Both controls have timing hints.

For every original exact issue classify search as incomplete first,
then complete but refused, complete issued wrong, or retained. Report
new correct issues, single-row calls, false proposals, exact recovery,
marks matched and complete windows overall and for doubles by panel,
file, date group and leave-one-group-out. Count incomplete issued
sets as incorrect even if picks could represent other events.
Flag failure on either panel below 80% original exact retention or
above 10% proposal error. Membership dominates only if more than
half of lost exact proposals are incomplete on each panel, including
each date-group omission with losses. Shared recordings and repeated
panel analysis limit inference.
