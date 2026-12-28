# Could a surface return make the third Hawaiian path?

[T02](../../theories/current/shared-rhythm.md) · @dKosarevsky with Codex ·
27 December 2026 · exploratory audit of a known minute

[#3908](https://github.com/DenisSergeevitch/whales2human/pull/3908)
found three arrivals within 45.374 ms on 19 July 2017, but its
peak picker enforces a 15 ms gap. [#4039](https://github.com/DenisSergeevitch/whales2human/pull/4039)
could not tell two of them apart by internal spacing. In that same
minute [#1758](../prefix-geometry.md) checked another set of
arrivals, [#2686](../who-clicks/codas_echo.py) used measured depth
to study internal pulses, and [#3800](https://github.com/DenisSergeevitch/whales2human/pull/3800)
tests timing copies in selected lists. Here test whether any critical
pair fits one emission at the logged depths and whether a masked
direct arrival on a rival path is visible *before* peak picking.
This can narrow one physical alternative. No listener test, species
or individual identification, independent encounter or progress check.

## Inputs already seen

One reused [S08](../../SOURCES.md#s08-hawaiian-array) block, NOAA PIFSC
HICEAS 1706 Sette, DCLDE 2022 release. Detections 59 and 60 overlap,
including rough-toothed dolphins. All views share the same emissions.
[Archive metadata](https://www.soest.hawaii.edu/ore/dclde/dataset/).
Times, spectra, catalogue matches, pulse spacings, broad depth range,
depths near the triple and the simple depth bound are known. No
reserved sample. This plan fixes tolerances and the raw search.

| View | Time UTC and use | SHA-256 |
| --- | --- | --- |
| 1706_20170719_004046_861.flac | 00:40:46.861, 60 s, all six 500 kHz channels, PCM16 | d6aa4d1a59d6a85b56dd614fe906b9cfc8798fae9b5cea145563c48f79a0dbda |
| DCLDE_SetteArrayDepth.csv | Same minute, UTC second, InlineDepth (phones 0–2) and EndDepth (3–5) as cluster proxies | da68f6be018922bca7fb89643a2c19aff61c371fd1436429f4fbcc15d33f44df |

Use [#3908](https://github.com/dKosarevsky/whales2human/tree/455637ea02ac822515ec08ae82dd8256a151d32c/experiments/array-phantoms)
unchanged at 2.5–15 kHz. Recheck each phone's level and rails before
scoring given the [July faults](../../theories/current/hawaii-center.md).
Use the same zero-shift links and the same two 2 s windows starting
at 43.25 and 57 s (5/4/3 and 6/5/6 marks). Use each channel's own
matched center, based on the near peak plus its integer lag. No
clock joining for audio. No inference from clipping or missing marks.

## Same emission, direct and once reflected

Lock the three peaks at 58.241314, 58.271170 and 58.286688 s on phone
5. Test all three pairs on all six phones. Under a flat stationary
surface, straight paths, constant speed c ≥1450 m/s, receiver speed
U ≤10 m/s and depth h at direct reception, the extra path cannot
exceed twice h plus receiver motion during the delay. Mirror the
receiver at the direct time, then use the triangle inequality.
Thus the measured gap must be ≤ 2h/(c−U) + 2e, with e the error
per center. No range, emission depth or synchronization across
receivers needed for this necessary condition. See [#1758](../prefix-geometry.md)
for speed and timing assumptions.

Use the maximum depth of each cluster in the nearest UTC second
to the earlier phone-5 mark and one second either side. Require all
three readings. Add 1 m and use e = 0.25 ms. Reject an assignment
if even one phone contradicts it. Report separately how many phones
do, the minimum additional depth needed and the largest e allowing
a contradiction. Show e = 0, 0.25, 0.5, 1, 2 ms and depth allowances
0, 1, 2 and 3 m, also replacing the local maxima by maxima over
the minute. Test all cross-group pairs within both windows as context.
Increasing error or depth can make a pair undecided, never confirm it.

## A direct arrival the peak picker could have lost

Use each of the 29 marks as a possible echo. For each rival group
in its window take the closest mark in phone-5 time (earliest tie).
It supplies a candidate set of relative direct delays to phone 5.
For a trial earlier direct time, each echo gap is the common phone-5
gap plus the echo's relative lag minus that rival's relative lag.
Allow the front triplet a common ±0.15 ms adjustment. Keep every
channel gap between 1.6 ms (no overlapping cuts) and the primary
bound above, using the echo's local depth window. Search every
integer sample. Count empty searches explicitly. This is a template
for a rival direction, not a reconstruction of a moving source.

Filter seconds 42–60 forward and back with #3908's Butterworth
filter. Compare each 1.6 ms cut with the earlier cut on the same
channel using negative signed cosine (an ideal pressure inversion).
Require earlier RMS at least half the target's or score −1 on that
phone. Take median per triplet, then the smaller end score. Maximize
over legal offsets, earliest gap ties. Require ≥0.50, matching the
parent similarity cutoff. Report each critical trial and results by
group and direction. Include same-sign scores. For controls displace
only the predicted earlier front times by −100, −80, −60, −40,
+40, +60, +80, +100 ms, leaving the search grid unchanged. Count
a mark once if either rival passes. Compare with all eight controls.
Require at least three marks in the same ordered pair of groups
and more than every shift for a repeated candidate. Repeated pulse
structure and nearby calls can also produce matches.

To measure sensitivity plant a negative copy of each filtered cut
in the real preceding waveform at the midpoint (round down) of the
legal common-gap interval with zero adjustment. Skip infeasible cases.
Use gains 1, 0.5, and 1 with alternating −24/+24 microseconds of
channel timing error starting negative on channel 0. Require disjoint
cuts and legal physical gaps after jitter. Rerun the same search,
count recovery within 0.10 ms of the planted phone-5 gap on both
ends (including the fitted front adjustment, relative to nominal).
These are ideal digital copies including noise. Report failures
rather than fitting a new cutoff. A miss cannot exclude weak, rough,
distorted, out-of-grid or unobserved paths. Independently recount
the decisive timing and matched-filter comparisons.

## After seeing the first results

Read the neighboring second outside the FLAC for local windows near
its end. The first run stopped at the minute edge without that
neighbor. Use exactly the 60 in-minute depth rows for the separate
whole-minute sensitivity check.

All 41 nonempty rival searches failed the RMS requirement. To show
how close they came, report the maximum over the same grid of the
weaker end median RMS ratio and repeat without that requirement,
including shifts and both signs. These are post-score diagnostics.

The primary time bound excludes all three pairs. It excludes the
closest one by under 1.1 ms per receiver. Adding 2 m instead of
1 m allows this pair, so the primary search could never test the
observed predecessor itself. Compare the earlier and later picks
directly on each phone. In the 57 s window take every pairing of
the five group 2 and six group 3 marks, keeping group 2 as template
predecessor even in decoys out of time order. Test offsets within
±0.50 ms at each end, retaining the ±0.15 ms difference between
ends. Use the same signed cosines, with and without the RMS gate.
Report both polarities at zero and at their optima. Rank the
critical pair against the other 29, counting equal or higher
scores. Report ≥0.50 hits. As a sensitivity check, allow a separate
±0.50 ms optimum on each phone before taking end medians. These
are similarity checks, not physically feasible assignments for all
30 pairings. No new threshold, species or count claim.

## 27 December 2026 · replication note after scoring

These are the unchanged detection and grouping rules in the
[pinned #3908 implementation](https://github.com/dKosarevsky/whales2human/tree/455637ea02ac822515ec08ae82dd8256a151d32c/experiments/array-phantoms).
This note makes the inherited constants explicit. No picks or
results changed. The [initial plan](https://github.com/dKosarevsky/whales2human/blob/cf0ba534c45569834b38c47b41dbde147ccc12fb/experiments/phantom-echo/plan.md)
predates this note and the additional diagnostics.

- In 5 s blocks with up to 100 ms padding on each side, run a
  fourth-order Butterworth bandpass (2.5–15 kHz, second-order
  sections) forward and back. On phone 5 for A or 3 for B, find
  peaks of 150-sample sliding energy, at least ten times the
  block median and ≥15 ms apart. Keep centers inside the block
  excluding 100 ms at both file edges. Enforce the spacing again
  across blocks in descending energy order, before rejecting weak
  matches. Earlier times win ties here.
- Use an 800-sample cut centered at each peak. For A match it on
  0 and 1, for B on 2 and 4. Maximize signed cosine within ±31 ms
  (±1.2 ms for phone 4), earliest tie. Require both scores ≥0.50
  and all three cut energies ≥6 dB above their respective medians
  over centers within ±31 ms of the near peak. Exclude cuts reaching
  absolute PCM 32767 or above.
- Write the two lags per set in ms, other phone minus near phone.
  Use R = −37.96. For A divide each lag to phone j by
  1 + (j − 4)/R. Require each absolute result ≤24.271 ms and a
  difference ≤0.15 ms. The A delay is their mean. The B delay
  is the lag to 2, absolute value ≤24.271 ms. Require the lag to
  4 within 0.10 ms of the B delay divided by R.
- Keep mutually unique A,B pairs whose delays agree within
  0.20 ms and whose near times agree within 1 ms after subtracting
  twice the A delay divided by R from the A time. Use A times in
  the two fixed half-open windows. Group A delays by complete
  linkage at 0.25 ms. Keep groups of ≥3 with medians separated by
  ≥1 ms and a strictly positive common first-to-last time span.
  In each window one such triple remains, indexed by increasing
  median delay. Shift controls in the raw search use the inverted
  polarity only. The upright check uses the unshifted recording.
