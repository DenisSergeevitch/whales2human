# Do click spectra veto the three persistent outsider offers more selectively than earlier sound?

Exploratory T-2540 sensitivity analysis for @alitsvin with Codex. [Five-rule
agreement](id-fineconsent.md) and [all alignment choices](id-fineadversary.md)
already reveal the three errors on February 3. [#1395](id-waveform.md) tested
spectral bands with timing, [#1412](id-negative.md) pre-coda sound, and
[#2119](id-spectralpath.md) spectral motion on two known labels. This
reuses their 2005 S01/S07 recordings. The new comparison is agreement
with a historically calibrated spectral decision against an equally
calibrated earlier-window control on identical open-pair proposals.
No independent encounters, known emitters, recipient or behavior.

Freeze every row of [peakcut](id-audiopeakcut-slots.csv) in both panels,
including unsupported slots. Preserve the [paired support](id-audioabsent-plan.md)
with archive-wide 2 ms screening, matched rhythm and counts, four distinct
components, at least four detections spaced at least 486 samples apart,
duration ratio at most 1.10, and separate unmixed restrictions. Use
[original high/high anchors](id-sharedmarks-anchors.csv) after the clip
ends. For every detection k on mono 44.1 kHz PCM use samples k−44 through
k+43 and separately shift the same cut 1323 samples earlier as in #2119.
Use #1395 Hann taper, 88-point real FFT, squared modulus summed within
six 3 kHz bands from 2 through 20 kHz (left inclusive, right exclusive
except final edge), normalize by summed band energy, add 1e-12 and
take natural log. Take coordinate medians over all detections. If either
view has an incomplete or zero-energy window, drop that clip from both
training pools and refuse its comparisons in both views. Earlier sound
may contain other pulses and does not capture every propagation effect.

For each view independently use Euclidean distance to each of the two
references. Rebuild [finepolicy](id_finepolicy.py) calibration with the
2,656 screened historical member triples or 109 unmixed. Use strictly
earlier query dates only and exclude triples sharing any component with
the evaluation slot. Include all nearest distances, even mistakes and
ties. Take median per date then median across dates. Require two dates.
Refuse exact winner ties or a distance above the inclusive cutoff.
Compare each view alone and as a veto retaining only identical nonempty
offers from five-rule agreement (high/high, high/low, low/high, low/low
and residual must already issue the same label). No threshold search.
Count hits, mistaken members, false outsider offers and refusals by
date and panel, separate unsupported slots, tabulate query reuse and
the three retained errors. For comparison report expected hits and
errors under uniform thinning of agreement to each veto's issue count
per date and panel. On February 3 unmixed require removal of all three
errors with at least one hit, and strictly more hits with no more errors
or strictly fewer errors with no fewer hits than earlier sound. Otherwise
the proposed selective advantage fails. Other dates and broad support
quantify the cost. No generalization claim from one error-bearing pair.
